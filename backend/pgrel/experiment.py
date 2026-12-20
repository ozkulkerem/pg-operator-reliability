"""Experiment engine: target x fault x repetitions.

Flow of one run:
  preflight (cluster healthy?) -> prepare_table -> warmup (writer running) ->
  inject_fault (T0) -> failover_watch (until the run is over: T2) ->
  post_fault_writes -> verify (RPO, split-brain check) -> save

"Over" means: the cluster is healthy again and
  - for faults that remove the primary (pod kill/delete): a new primary is in charge;
  - for faults with a duration (network partition): the fault has ended;
  - for operations (minor upgrade): every instance runs the new image (Fault.is_over);
  - in all cases: every standby streams from the primary (pgrel.replication). "Healthy" alone is
    recorded as healthy_reported_s; a standby that never follows again is recorded as replica_stuck.
Operations rebuild the cluster before every run ("reset" stage, Fault.before_run).

The engine reports progress through an `emit(kind, **payload)` callback so that the
CLI can print it and the API can stream it to the browser. Measurement itself never
depends on the callback.
"""
import csv
import json
import random
import threading
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

from .faults import FAULT_KEYS, OperationFailed, cleanup_leftovers, make_fault
from .observability import max_primaries
from .replication import STUCK_AFTER_S, ensure_replicating, missing_standbys, save_evidence
from .targets.cnpg import CnpgTarget
from .targets.manual import ManualTarget
from .targets.percona import PerconaTarget
from .verifier import compute_metrics, split_brain_metrics, table_ids
from .writer import Writer

TARGETS = {"cnpg": CnpgTarget, "percona": PerconaTarget, "manual": ManualTarget}
FAULTS = FAULT_KEYS
STAGES = ["reset", "preflight", "prepare_table", "warmup", "inject_fault", "failover_watch",
          "post_fault_writes", "verify", "save"]

Emit = Callable[..., None]


class Cancelled(Exception):
    pass


@dataclass
class ExperimentConfig:
    target: str = "cnpg"
    fault: str = "primary-pod-kill"
    repetitions: int = 3
    interval_s: float = 0.05
    warmup_s: float = 10
    warmup_max_s: float | None = None  # set = every run draws its warm-up from [warmup_s, warmup_max_s]
    warmup_seed: int | None = None     # set = the same run numbers get the same draws on every target
    post_fault_s: float = 5
    rest_s: float = 20
    fault_duration_s: float = 60     # only for faults that heal by themselves (partition)
    smart_shutdown_timeout_s: int | None = None  # None = keep the cluster's value; restored afterwards
    client_timeout_s: float | None = None  # None = naive client (waits as long as the driver does)
    sync_replicas: int | None = None  # None = keep; 0 = asynchronous; N = quorum ("any") of N standbys, required durability
    watch_timeout_s: float = 300     # extra time allowed after the fault (duration is added)
    dataset_mb: int = 200            # backup operations: data loaded before each run
    pitr_after_s: float = 20         # restore-pitr: writes after the target time before the WAL switch
    immediate_checkpoint: bool = False  # backups start with an immediate checkpoint (default: spread)
    detection_s: float = 30          # manual target: writes must fail this long before the alarm
    reaction_s: float = 30           # manual target: from the alarm until the person starts
    group: str = "ui"
    extra: dict = field(default_factory=dict)


def run_warmup(cfg: ExperimentConfig, run_no: int) -> float:
    """Warm-up of one run. With a fixed warm-up after a base backup, a crash always hits the same
    point of the WAL archiving cycle, and no more than warmup_s of writes can ever be lost; a
    random one samples the whole cycle (decision 2026-12-20)."""
    if cfg.warmup_max_s is None:
        return cfg.warmup_s
    if cfg.warmup_max_s < cfg.warmup_s:
        raise ValueError("warmup_max_s must not be smaller than warmup_s")
    rng = random.Random() if cfg.warmup_seed is None else random.Random(f"{cfg.warmup_seed}:{run_no}")
    return round(rng.uniform(cfg.warmup_s, cfg.warmup_max_s), 1)


def _noop(kind, **payload):
    pass


def _wait(cancel: threading.Event | None, seconds: float) -> None:
    if cancel is None:
        time.sleep(seconds)
    elif cancel.wait(seconds):
        raise Cancelled()


def _check(cancel: threading.Event | None) -> None:
    if cancel is not None and cancel.is_set():
        raise Cancelled()


def wait_healthy(target, timeout: float = 600, cancel=None) -> None:
    deadline = time.perf_counter() + timeout
    while time.perf_counter() < deadline:
        try:
            if target.status().healthy:
                return
        except Exception:  # noqa: BLE001 - the API server may briefly not answer
            pass
        _wait(cancel, 2)
    raise TimeoutError("Cluster did not become healthy in time")


def wait_setting(target, key: str, ok, timeout: float = 120, cancel=None) -> None:
    """Waits until the live setting (as the HA layer sees it) satisfies `ok`.

    Changing the CR is not enough: e.g. Percona's operator copies Patroni settings into the
    DCS a few seconds later. Experiments must not start before the setting is in effect.
    """
    deadline = time.perf_counter() + timeout
    while time.perf_counter() < deadline:
        try:
            if ok(target.settings().get(key)):
                return
        except Exception:  # noqa: BLE001
            pass
        _wait(cancel, 2)
    raise TimeoutError(f"setting {key} did not take effect in time")


def apply_settings(target, cfg: ExperimentConfig, cancel=None) -> list[tuple]:
    """Puts the cluster settings of this experiment in place.
    Returns (name, undo function, previous value, new value) for each one that was changed."""
    changed: list[tuple] = []
    if cfg.smart_shutdown_timeout_s is not None:
        before = target.settings().get("smart_shutdown_timeout_s")
        if before != cfg.smart_shutdown_timeout_s:
            target.set_smart_shutdown_timeout(cfg.smart_shutdown_timeout_s)
            changed.append(("smartShutdownTimeout", lambda v=before: target.set_smart_shutdown_timeout(v),
                            before, cfg.smart_shutdown_timeout_s))
    if cfg.sync_replicas is not None:
        before_sync = target.synchronous()
        wanted = None if cfg.sync_replicas == 0 else {"method": "any", "number": cfg.sync_replicas}
        if before_sync != wanted:
            target.set_synchronous(wanted)
            changed.append(("synchronous", lambda v=before_sync: target.set_synchronous(v), before_sync, wanted))
            wait_setting(target, "synchronous", lambda v: bool(v) == bool(wanted), cancel=cancel)
            wait_healthy(target, cancel=cancel)
    return changed


def run_once(target, cfg: ExperimentConfig, run_no: int, run_dir: Path,
             emit: Emit = _noop, cancel: threading.Event | None = None,
             on_attempt=None) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    fault = make_fault(cfg.fault, cfg.fault_duration_s, cfg)

    def stage(name):
        _check(cancel)
        emit("stage", run=run_no, stage=name)

    if fault.recreates_cluster:
        stage("reset")
        # events carry the run number, so the panel can show the reset steps of this run
        fault.before_run(target, lambda kind, **kw: emit(kind, **{"run": run_no, **kw}), cancel)

    stage("preflight")
    if fault.uses_chaos_mesh:
        cleanup_leftovers(target.namespace)
    # A standby left behind by the previous run would change this one (fewer failover candidates).
    if ensure_replicating(target, cancel, evidence=run_dir / "before-repair",
                          log=lambda m: emit("repair", run=run_no, detail=m)):
        if fault.recreates_cluster:
            raise OperationFailed("the cluster prepared for this run was not replicating")
        apply_settings(target, cfg, cancel)
        _wait(cancel, cfg.rest_s)
    before = target.status()
    old_primary = before.primary
    emit("cluster", run=run_no, t_s=None, status=before.to_dict())

    stage("prepare_table")
    conninfo = target.conninfo()
    Writer.prepare_table(conninfo)

    warmup = run_warmup(cfg, run_no)
    stage("warmup")
    writer = Writer(conninfo, interval=cfg.interval_s, on_attempt=on_attempt,
                    client_timeout=cfg.client_timeout_s,
                    conninfo_provider=target.conninfo if fault.refresh_credentials else None)
    run_start = time.perf_counter()
    run_start_unix = time.time()
    writer.start()
    emit("writer_started", run=run_no, perf=run_start, warmup_s=warmup)
    events: list[dict] = []
    runbook = None
    try:
        _wait(cancel, warmup)
        fault.before_inject(target, target.conninfo, emit, cancel)

        if hasattr(target, "runbook") and not fault.recreates_cluster:
            # no operator: a watchdog and the person on call
            runbook = target.runbook(cfg.detection_s, cfg.reaction_s, fault.duration_s)

        stage("inject_fault")
        wall_clock = datetime.now().astimezone().isoformat(timespec="milliseconds")
        t0 = time.perf_counter()
        fault.inject(target, old_primary)
        if runbook is not None:
            runbook.start(t0, old_primary)
        returned = time.perf_counter() - t0
        events.append({"t_s": 0.0, "event": "fault_injected", "detail": f"{cfg.fault} {old_primary}"})
        events.append({"t_s": round(returned, 3), "event": "fault_command_returned", "detail": ""})
        emit("fault_injected", run=run_no, perf=t0, t_run_s=round(t0 - run_start, 3),
             pod=old_primary, fault=cfg.fault)

        stage("failover_watch")
        full_recovery = None
        primary_switched = None
        target_selected = None
        fault_healed = None
        previous = None
        last_progress = None
        last_unavailable = None
        shown_marks = 0
        healthy_reported = None   # healthy as the operator reports it
        waited_for_standby = False
        stuck: list[str] = []     # standbys that never followed the primary again
        healthy_since = None   # start of the current healthy stretch (manual target)
        limit = (cfg.watch_timeout_s + (fault.duration_s or 0) + fault.watch_extra_s
                 + (cfg.detection_s + cfg.reaction_s if runbook else 0))
        while time.perf_counter() - t0 < limit:
            _check(cancel)
            if fault.failure() is not None:
                raise OperationFailed(f"{cfg.fault}: {fault.failure()}")
            if runbook is not None and runbook.error is not None:
                raise OperationFailed(f"runbook: {runbook.error}")
            if runbook is not None:
                for p, name, detail in runbook.marks[shown_marks:]:
                    shown_marks += 1
                    if name in ("outage_detected", "runbook_started", "runbook_promoted"):
                        emit("milestone", run=run_no, name=name, t_s=round(p - t0, 3), detail=detail)
            # progress first: it must show even while the cluster status cannot be read
            try:
                prog = fault.progress(target)
            except Exception:  # noqa: BLE001 - progress is informative only
                prog = None
            if prog is not None and prog != last_progress:
                now = round(time.perf_counter() - t0, 3)
                events.append({"t_s": now, "event": "progress", "detail": prog})
                emit("milestone", run=run_no, name="progress", t_s=now, detail=prog)
                last_progress = prog
            try:
                s = target.status()
            except Exception as e:  # noqa: BLE001
                detail = str(e)[:120]
                if detail != last_unavailable:   # log each different reason once, not every poll
                    events.append({"t_s": round(time.perf_counter() - t0, 3),
                                   "event": "status_unavailable", "detail": detail})
                    last_unavailable = detail
                time.sleep(0.3)
                continue
            last_unavailable = None
            now = round(time.perf_counter() - t0, 3)
            key = (s.primary, s.target_primary, s.ready, s.phase)
            healthy_since = (healthy_since if healthy_since is not None else now) if s.healthy else None
            if key != previous:
                events.append({"t_s": now, "event": "status",
                               "detail": f"primary={s.primary} target={s.target_primary} "
                                         f"ready={s.ready}/{s.desired} phase={s.phase}"})
                emit("cluster", run=run_no, t_s=now, status=s.to_dict())
                previous = key
            if (target_selected is None and s.target_primary
                    and s.target_primary not in (old_primary, "pending", "multiple")):
                target_selected = now
                emit("milestone", run=run_no, name="target_primary_selected", t_s=now,
                     detail=s.target_primary)
            if primary_switched is None and s.primary and s.primary != old_primary:
                primary_switched = now
                emit("milestone", run=run_no, name="primary_switched", t_s=now, detail=s.primary)
            if fault.duration_s and fault_healed is None and now >= fault.duration_s:
                fault_healed = now
                events.append({"t_s": now, "event": "fault_healed", "detail": cfg.fault})
                emit("milestone", run=run_no, name="fault_healed", t_s=now, detail=cfg.fault)
            try:
                if runbook is not None:
                    # The primary may stay the same pod (restarted by the StatefulSet), so the run is
                    # over when the person is done and all instances are back.
                    over = runbook.finished and s.healthy and (fault_healed is not None or not fault.duration_s)
                else:
                    over = fault.is_over(target, s, old_primary, fault_healed)
            except OperationFailed:
                raise
            except Exception:  # noqa: BLE001 - e.g. the API server briefly not answering
                over = False
            if over:
                # With a runbook the run goes on until the person is done; the cluster may have been
                # healthy long before that (pod restarted by the StatefulSet).
                moment = max(healthy_since, fault_healed or 0) if runbook is not None else now
                if healthy_reported is None:
                    healthy_reported = moment
                    events.append({"t_s": moment, "event": "healthy_reported", "detail": s.primary})
                try:
                    missing = missing_standbys(target)
                except Exception as e:  # noqa: BLE001 - asked again on the next poll
                    missing = [f"check failed: {str(e)[:80]}"]
                if missing:
                    waited_for_standby = True
                    if now - healthy_reported < STUCK_AFTER_S:
                        time.sleep(0.3)
                        continue
                    stuck = missing
                    events.append({"t_s": now, "event": "standby_stuck", "detail": ", ".join(missing)})
                    emit("milestone", run=run_no, name="standby_stuck", t_s=now, detail=", ".join(missing))
                    save_evidence(target, run_dir / "after")
                    break
                full_recovery = now if waited_for_standby else moment
                emit("milestone", run=run_no, name="cluster_healthy", t_s=full_recovery, detail=s.primary)
                break
            time.sleep(0.3)

        stage("post_fault_writes")
        _wait(cancel, cfg.post_fault_s)
    finally:
        writer.stop()
        writer.join(timeout=30)
        if runbook is not None:
            runbook.stop()
        try:
            fault.cleanup(target)
        except Exception as e:  # noqa: BLE001 - never hide the original error
            events.append({"t_s": None, "event": "cleanup_failed", "detail": str(e)[:200]})

    stage("verify")
    if fault.refresh_credentials:
        conninfo = target.conninfo()   # the recovered cluster has new credentials
    ids = table_ids(conninfo)
    metrics = compute_metrics(writer.attempts, ids, t0)
    metrics.update(fault.extra_metrics(writer.attempts, ids, t0, full_recovery))
    events.extend(fault.timeline(t0))
    if runbook is not None:
        metrics.update(runbook.metrics())
        events.extend(runbook.timeline())
    events.sort(key=lambda e: (e["t_s"] is None, e["t_s"] or 0))
    metrics.update(split_brain_metrics(writer.attempts, ids, t0, primary_switched))
    after = target.status()
    # Seen by Prometheus only; it is blind while an instance refuses new connections
    # (smart shutdown), so the writer-based split_brain_writes is the reliable measure.
    primaries = max_primaries(target.cluster, run_start_unix, time.time())

    stage("save")
    result = {
        "run": run_no,
        "timestamp": wall_clock,
        "target": target.name,
        "fault": cfg.fault,
        "fault_duration_s": fault.duration_s,
        "warmup_s": warmup,
        "old_primary": old_primary,
        "new_primary": after.primary,
        "target_selected_s": target_selected,
        "primary_switched_s": primary_switched,
        "fault_healed_s": fault_healed,
        "full_recovery_s": full_recovery,
        "healthy_reported_s": healthy_reported,
        "replica_stuck": bool(stuck),
        "stuck_replicas": stuck,
        "metrics_max_primaries": primaries,
        **metrics,
    }
    with open(run_dir / "attempts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "start_s", "end_s", "success", "in_table", "error"])
        for a in writer.attempts:
            w.writerow([a.id, round(a.start - t0, 4), round(a.end - t0, 4), int(a.success),
                        int(a.id in ids), a.error])
    with open(run_dir / "events.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["t_s", "event", "detail"])
        w.writeheader()
        w.writerows(events)
    (run_dir / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
    try:
        since = int(time.perf_counter() - t0 + warmup + 30)
        (run_dir / "operator.log").write_text(target.operator_log(since), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        (run_dir / "operator.log").write_text(f"unavailable: {e}", encoding="utf-8")
    emit("run_result", run=run_no, result=result)
    return result


def run_experiment(cfg: ExperimentConfig, exp_dir: Path, emit: Emit = _noop,
                   cancel: threading.Event | None = None, on_attempt=None) -> list[dict]:

    run_warmup(cfg, 1)   # refuses a wrong range before anything is touched
    target = TARGETS[cfg.target]()
    fault = make_fault(cfg.fault, cfg.fault_duration_s, cfg)
    if fault.recreates_cluster and (cfg.smart_shutdown_timeout_s is not None or cfg.sync_replicas is not None):
        # The cluster is rebuilt from the deploy file before every run, which would undo them.
        raise ValueError(f"{cfg.fault} rebuilds the cluster: smartShutdownTimeout / synchronous are not supported")
    exp_dir.mkdir(parents=True, exist_ok=True)
    # Cluster settings changed for this experiment only; each is restored afterwards.
    restore = apply_settings(target, cfg, cancel)
    for name, _undo, old_value, new_value in restore:
        emit("cluster_setting", name=name, value=new_value, previous=old_value)
    try:
        return _run_all(target, cfg, exp_dir, emit, cancel, on_attempt)
    finally:
        if fault.recreates_cluster:
            try:
                fault.after_experiment(target)
                emit("cluster_setting", name="deploy_file", value="re-applied", restored=True)
            except Exception as e:  # noqa: BLE001 - never hide the original error
                emit("cluster_setting", name="deploy_file", value=f"re-apply failed: {e}", restored=False)
        for name, undo, value, _new in reversed(restore):
            undo()
            emit("cluster_setting", name=name, value=value, restored=True)


def _run_all(target, cfg, exp_dir, emit, cancel, on_attempt) -> list[dict]:
    from .summary import write_summary

    recreates = make_fault(cfg.fault, cfg.fault_duration_s, cfg).recreates_cluster
    try:
        versions, settings = target.versions(), target.settings()
    except Exception as e:  # noqa: BLE001
        if not recreates:
            raise
        # The cluster may be missing (an earlier run was interrupted); the reset rebuilds it.
        versions, settings = {"unavailable": str(e)[:200]}, {}
    meta = {
        "config": asdict(cfg),
        "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "versions": versions,
        "settings": settings,
    }
    if recreates:
        # versions.postgres_image is whatever ran before the experiment; every run starts
        # on from_image and ends on to_image.
        meta["upgrade"] = {"from_image": target.upgrade_images[0], "to_image": target.upgrade_images[1]}
    earlier = exp_dir / "config.json"
    if earlier.exists():   # resumed: keep the original start, note when it went on
        old = json.loads(earlier.read_text(encoding="utf-8"))
        meta["resumed_at"] = old.get("resumed_at", []) + [meta["started_at"]]
        meta["started_at"] = old.get("started_at", meta["started_at"])
    (exp_dir / "config.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    emit("experiment_started", config=asdict(cfg), versions=meta["versions"],
         settings=meta["settings"])
    results: list[dict] = []
    for i in range(1, cfg.repetitions + 1):
        saved = exp_dir / f"run-{i:02d}" / "summary.json"
        if saved.exists():   # resumed experiment: this run was finished earlier
            results.append(json.loads(saved.read_text(encoding="utf-8")))
            continue
        # Rest before every run, the first one included: each fault then hits a cluster that has
        # been healthy for the same time (campaign-01 had no rest before run 1 and its first CNPG
        # runs behaved differently). wait_healthy in run_once still runs after the rest.
        emit("stage", run=i, stage="rest")
        _wait(cancel, cfg.rest_s)
        results.append(run_once(target, cfg, i, exp_dir / f"run-{i:02d}", emit, cancel, on_attempt))
        write_summary(exp_dir, results, meta)
    if not recreates:   # leave a sound cluster to whoever comes next
        ensure_replicating(target, cancel, evidence=exp_dir / "after-repair",
                           log=lambda m: emit("repair", detail=m))
    return results
