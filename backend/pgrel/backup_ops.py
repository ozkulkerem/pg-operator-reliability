"""Backup and restore operations (Example 5), measured with the same writer and verifier.

Every run starts from the same state (reset): the cluster is rebuilt so that it archives WAL to an
empty, run-specific path in the RustFS object store (deploy/backup/), a dataset of `dataset_mb`
random data is loaded and, for the restore operations, a full base backup is taken. The writer's
own table (write_probe) is created after that, so its rows can only come back from archived WAL.

  backup-under-load  T0 = an on-demand full backup is requested while the writer runs;
                     over (T2) when the backup has completed. Measures the backup duration and its
                     effect on the writer (latency before vs. during the backup, failed writes).
  restore-latest     Disaster: T0 = the whole cluster is deleted, its pods forced (grace period 0),
                     then its volumes; a new cluster
                     is then created from the backup and all archived WAL. Over when it is healthy.
                     Confirmed writes missing afterwards = data lost with the cluster (WAL that had
                     not been archived yet). A forced delete still gives the pods a short grace
                     period, in which an operator may archive its last WAL.
  restore-latest-crash  The same, but every PostgreSQL container is frozen (SIGSTOP) first: a
                     sudden crash in which nothing can archive anything more (both scenarios are
                     measured, decision 2026-12-09).
  restore-pitr      Point in time: a target time is taken from the server clock, the writer goes
                     on for `pitr_after_s`, the WAL is switched and archived, then the cluster is
                     deleted and recovered to the target time. Every write confirmed before the
                     target must be back; no write that started after it may be.

CNPG recovers only into a new cluster ("recovery is not performed in-place", release-1.30
docs/src/recovery.md); Percona is restored the same way (dataSource.pgbackrest, 3.1.1
backups-clone.md) so both are measured on the same path (decision 2026-12-09).
"""
import threading
import time
from datetime import datetime, timezone

import psycopg

from .faults import Fault, OperationFailed
from .kube import kubectl
from .lifecycle import create_cluster, delete_cluster, instance_pods, primary_sql, recreate

DATASET_TABLE = "dataset"


def load_dataset(conninfo: dict, megabytes: int) -> None:
    """Creates `dataset` with about `megabytes` of row data (~1 kB per row of random hex, so the
    backup cannot compress it away completely)."""
    rows = int(megabytes * 1024 * 1024 / 1000)
    with psycopg.connect(**conninfo, autocommit=True, connect_timeout=10) as c:
        c.execute(f"DROP TABLE IF EXISTS {DATASET_TABLE}")
        if rows <= 0:
            return
        c.execute(f"""CREATE TABLE {DATASET_TABLE} AS
            SELECT g AS id, p.pad FROM generate_series(1, {rows}) g,
            LATERAL (SELECT string_agg(md5(random()::text || g || '-' || s), '') AS pad
                     FROM generate_series(1, 30) s) p""")


def latency_stats(attempts, start: float, end: float) -> dict:
    """p50 / p99 / max latency (ms) of successful writes that started in [start, end)."""
    lat = sorted((a.end - a.start) * 1000 for a in attempts if a.success and start <= a.start < end)
    if not lat:
        return {"n": 0, "p50_ms": None, "p99_ms": None, "max_ms": None}

    def q(p):
        return round(lat[min(len(lat) - 1, int(p * len(lat)))], 2)
    return {"n": len(lat), "p50_ms": q(0.50), "p99_ms": q(0.99), "max_ms": round(lat[-1], 2)}


class _BackupOperation(Fault):
    recreates_cluster = True
    refresh_credentials = False
    takes_base_backup = False
    watch_extra_s = 900

    def __init__(self, cfg):
        self.cfg = cfg
        self.tag = None
        self.marks: list[tuple[float, str, str]] = []   # (perf_counter, event, detail)

    def _mark(self, event: str, detail: str = "") -> None:
        self.marks.append((time.perf_counter(), event, detail))

    def _wait_backup(self, target, name: str, cancel, timeout: float = 900, nudge: bool = False) -> dict:
        """nudge: switch the WAL on the primary every 20 s while waiting. Only for the (unmeasured)
        base backup of the reset: CNPG backs up from a standby by default and then "we do not force
        a switch of the WAL on the primary", so with little write activity the backup ends only
        when archive_timeout (300 s) runs out (release-1.30 docs/src/backup.md, 2026-12-09)."""
        deadline = time.perf_counter() + timeout
        next_nudge = time.perf_counter() + 10
        while time.perf_counter() < deadline:
            if nudge and time.perf_counter() >= next_nudge:
                try:
                    primary_sql(target, "SELECT pg_switch_wal()")
                except Exception:  # noqa: BLE001
                    pass
                next_nudge = time.perf_counter() + 20
            state = target.backup_state(name)
            if state["done"] is True:
                return state
            if state["done"] is False:
                raise OperationFailed(f"backup {name} failed: {state.get('error')}")
            if cancel is not None and cancel.wait(2):
                from .experiment import Cancelled
                raise Cancelled()
            elif cancel is None:
                time.sleep(2)
        raise TimeoutError(f"backup {name} did not finish in time")

    def before_run(self, target, emit, cancel) -> None:
        self.tag = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.marks = []
        log = lambda msg: emit("reset", detail=msg)  # noqa: E731
        target.cleanup_backup_objects()
        objects, spec = target.backup_setup(self.tag, self.cfg.immediate_checkpoint)
        recreate(target, None, spec, cancel=cancel, log=log, extra_objects=objects)
        log("waiting until WAL archiving works")
        target.wait_initial_backup(cancel)
        if self.cfg.dataset_mb:
            log(f"loading {self.cfg.dataset_mb} MB of data")
            load_dataset(target.conninfo(), self.cfg.dataset_mb)
        if self.takes_base_backup:
            log("taking the base backup")
            self.base_backup = self._wait_backup(target, self._start(target, "base"), cancel, nudge=True)
        log(f"archive path tag: {self.tag}")

    def _start(self, target, suffix: str) -> str:
        name = f"pgrel-{self.tag}-{suffix}"
        target.start_backup(name, self.tag)
        return name

    def timeline(self, t0: float) -> list[dict]:
        return [{"t_s": round(p - t0, 3), "event": e, "detail": d} for p, e, d in self.marks]

    def after_experiment(self, target) -> None:
        # Leave a fresh cluster built from the deploy file (no archiving, no restore settings).
        target.cleanup_backup_objects()
        recreate(target, None, None, log=lambda m: None)


class BackupUnderLoad(_BackupOperation):
    key = "backup-under-load"

    def inject(self, target, primary: str) -> None:
        self._mark("backup_requested")
        self.backup_name = self._start(target, "load")
        self.done_at = None

    def is_over(self, target, status, old_primary, fault_healed) -> bool:
        state = target.backup_state(self.backup_name)
        if state["done"] is False:
            raise OperationFailed(f"backup failed: {state.get('error')}")
        if state["done"] and self.done_at is None:
            self.done_at = time.perf_counter()
            self.state = state
            self._mark("backup_completed", f"instance={state.get('instance')}")
        return bool(state["done"]) and status.healthy

    def progress(self, target) -> str | None:
        return f"backup:{target.backup_state(self.backup_name)['phase'] or 'pending'}"

    def extra_metrics(self, attempts, ids, t0, full_recovery_s) -> dict:
        end = self.done_at or time.perf_counter()
        before = latency_stats(attempts, t0 - self.cfg.warmup_s, t0)
        during = latency_stats(attempts, t0, end)
        state = getattr(self, "state", {})
        return {
            "backup_duration_s": round(end - t0, 3),
            "backup_started": state.get("started"), "backup_stopped": state.get("stopped"),
            "backup_instance": state.get("instance"), "backup_size_bytes": state.get("size_bytes"),
            "latency_before_p50_ms": before["p50_ms"], "latency_before_p99_ms": before["p99_ms"],
            "latency_during_p50_ms": during["p50_ms"], "latency_during_p99_ms": during["p99_ms"],
            "latency_during_max_ms": during["max_ms"],
        }


class RestoreLatest(_BackupOperation):
    key = "restore-latest"
    refresh_credentials = True
    takes_base_backup = True
    target_time: str | None = None
    crash = False   # True: restore-latest-crash (instances frozen before the forced delete)

    def inject(self, target, primary: str) -> None:
        self._conninfo = target.conninfo
        self._inject(target)

    def _inject(self, target) -> None:
        """Deletes the cluster and, in the background, creates the recovered one as soon as the
        old one is gone. Returns immediately so the watch loop records everything from T0."""
        self.error = None
        self.created = False
        self._mark("cluster_delete_requested")

        def work():
            try:
                if self.crash:
                    self._freeze_instances(target)
                # Disaster (Kerem, 2026-12-09): pods forced, nothing shuts down cleanly.
                delete_cluster(target, log=lambda m: self._mark("delete_step", m), force=True)
                self._mark("cluster_deleted")
                objects, spec = target.restore_setup(self.tag, self.target_time)
                create_cluster(target, None, spec, objects, log=lambda m: None)
                self._mark("restore_cluster_created", self.target_time or "latest")
                self.created = True
            except Exception as e:  # noqa: BLE001 - reported through is_over
                self.error = e
        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()

    def _freeze_instances(self, target) -> None:
        """Sudden crash: stops (SIGSTOP) every process in the PostgreSQL container of every
        instance at the same time, before the forced delete. A forced delete still gives pods "a
        small grace period before being force killed" (kubernetes.io pod-termination.md,
        2026-12-09), in which Percona archived its last WAL (trial 20261209-150249). Frozen
        processes cannot use that time; SIGKILL at the end still ends them. SIGSTOP rather than
        kill -9: the instance manager / Patroni (PID 1, which kill -1 skips) would restart a killed
        postmaster at once."""
        pods = [p["name"] for p in instance_pods(target)]
        results: dict[str, str] = {}

        def freeze(pod):
            try:
                kubectl("-n", target.namespace, "exec", pod, "-c", target.container, "--",
                        "sh", "-c", "kill -STOP -1", timeout=15)
                results[pod] = "frozen"
            except Exception as e:  # noqa: BLE001 - reported below
                results[pod] = f"error: {str(e)[:100]}"

        threads = [threading.Thread(target=freeze, args=(p,)) for p in pods]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self._mark("instances_frozen", ", ".join(f"{p}={r}" for p, r in sorted(results.items())))
        failed = [p for p, r in results.items() if r != "frozen"]
        if failed or not pods:
            raise OperationFailed(f"could not freeze instances: {results or 'no instance pods'}")

    def failure(self) -> Exception | None:
        return self.error

    def is_over(self, target, status, old_primary, fault_healed) -> bool:
        return self.created and status.healthy

    def progress(self, target) -> str | None:
        return "restore:" + ("created" if self.created else "deleting")

    def extra_metrics(self, attempts, ids, t0, full_recovery_s) -> dict:
        times = {e: p for p, e, _ in self.marks}
        created = times.get("restore_cluster_created")
        from .verifier import table_exists
        try:
            probe_table = table_exists(self._conninfo())
        except Exception:  # noqa: BLE001
            probe_table = None
        lost = [a.end for a in attempts if a.success and a.end <= t0 and a.id not in ids]
        return {
            # from the first lost write to the disaster (how far back the archive ended)
            "lost_before_crash_s": round(t0 - min(lost), 3) if lost else 0.0,
            # False: the probe table itself did not come back (its WAL was never archived)
            "probe_table_restored": probe_table,
            "delete_duration_s": round(times["cluster_deleted"] - t0, 3) if "cluster_deleted" in times else None,
            # from creating the recovered cluster until it is healthy
            "restore_duration_s": (round(full_recovery_s - (created - t0), 3)
                                   if created is not None and full_recovery_s is not None else None),
            "base_backup_stopped": getattr(self, "base_backup", {}).get("stopped"),
        }


class RestoreLatestCrash(RestoreLatest):
    """Same as restore-latest, but every instance is frozen first: models a sudden crash (power
    loss) in which nothing gets the chance to archive its last WAL (decision 2026-12-09)."""
    key = "restore-latest-crash"
    crash = True


class RestorePitr(RestoreLatest):
    key = "restore-pitr"

    def before_inject(self, target, conninfo_provider, emit, cancel) -> None:
        """Takes the target time from the server clock, lets the writer go on, then makes sure the
        WAL after the target is archived (PITR needs it; this models an operator error noticed
        later on a running cluster, not a disaster)."""
        self.p_before = time.perf_counter()
        with psycopg.connect(**conninfo_provider(), autocommit=True, connect_timeout=5) as c:
            server_now = c.execute("SELECT clock_timestamp()").fetchone()[0]
        self.p_after = time.perf_counter()
        self.target_time = server_now.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f+00")
        self._mark("pitr_target_taken", self.target_time)
        emit("milestone", name="pitr_target", t_s=None, detail=self.target_time)
        if cancel is not None and cancel.wait(self.cfg.pitr_after_s):
            from .experiment import Cancelled
            raise Cancelled()
        elif cancel is None:
            time.sleep(self.cfg.pitr_after_s)
        wal = primary_sql(target, "SELECT pg_walfile_name(pg_current_wal_lsn())")
        primary_sql(target, "SELECT pg_switch_wal()")
        self._mark("wal_switched", wal)
        deadline = time.perf_counter() + 300
        while time.perf_counter() < deadline:
            last = primary_sql(target, "SELECT coalesce(last_archived_wal, '') FROM pg_stat_archiver")
            if last[:24] >= wal:
                self._mark("wal_archived", last)
                return
            time.sleep(1)
        raise OperationFailed(f"WAL {wal} was not archived in time")

    def extra_metrics(self, attempts, ids, t0, full_recovery_s) -> dict:
        out = super().extra_metrics(attempts, ids, t0, full_recovery_s)
        before = [a for a in attempts if a.success and a.end < self.p_before]
        after = [a for a in attempts if self.p_after < a.start and a.end < t0]
        out.update({
            "pitr_target_time": self.target_time,
            "pitr_target_s": round(self.p_before - t0, 3),
            "pitr_missing_before_target": sum(1 for a in before if a.id not in ids),
            "pitr_present_after_target": sum(1 for a in after if a.id in ids),
            "pitr_discarded_expected": sum(1 for a in after if a.success),
        })
        return out
