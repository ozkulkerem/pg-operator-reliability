"""Manual target: what people do when there is no operator, as scripts.

Failover model (decisions 2026-10-29 and 2026-12-19):
    outage = detection time + reaction time + script time
Both human times are parameters and real waits, not numbers added afterwards, because the cluster
changes meanwhile: the StatefulSet may already have brought the old primary back.

  Detection: a watchdog tries a small write every second, like an external monitor. The alarm is
             raised only when writes have failed without interruption for `detection_s`; a database
             that comes back earlier is never noticed. A write that hangs counts as a failure
             (synchronous replication without a reachable standby still accepts connections).
  Reaction:  the person starts `reaction_s` after the alarm and first tries a write again.
  Script:    1. pick the reachable standby with the most WAL received;
             2. move the Service (and the topology record) to it, before the promotion, so that no
                new client connection can reach the old primary;
             3. promote it and make the other standby reconnect;
             4. when the old primary runs again, re-clone it as a standby (its data may have
                diverged; "a standby server must be recreated",
                postgresql.org/docs/18/warm-standby-failover.html).

UpgradeRunbook is planned work, so it has no detection or reaction time.
"""
import threading
import time

import psycopg

from .kube import kubectl

PROBE_INTERVAL_S = 1.0
PROBE_TIMEOUT_S = 2.0
STABLE_S = 5.0            # without an alarm the run ends after this long of uninterrupted writes
REJOIN_TIMEOUT_S = 600
PROBE_TABLE = "runbook_probe"


class _Script:
    """A runbook running in the background; the watch loop reads error / finished / marks."""

    def __init__(self, target):
        self.target = target
        self.marks: list[tuple[float, str, str]] = []
        self.finished = False
        self.error: Exception | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self, t0: float, primary: str) -> None:
        self.t0 = t0

        def work():
            try:
                self._run(primary)
            except Exception as e:  # noqa: BLE001 - reported through the watch loop
                self.error = e
        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()

    def _run(self, primary: str) -> None:
        raise NotImplementedError

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=60)

    def _mark(self, event: str, detail: str = "", at: float | None = None) -> None:
        self.marks.append((time.perf_counter() if at is None else at, event, detail))

    def timeline(self) -> list[dict]:
        return [{"t_s": round(p - self.t0, 3), "event": e, "detail": d} for p, e, d in self.marks]

    def _exec(self, pod: str, script: str, timeout: float = 15) -> str:
        t = self.target
        return kubectl("-n", t.namespace, "exec", pod, "-c", t.container, "--", "bash", "-c", script, timeout=timeout)

    def _received(self, pods: list[str]) -> dict[str, int]:
        """WAL position (bytes) received by each reachable standby."""
        lsn: dict[str, int] = {}
        for pod in pods:
            try:
                lsn[pod] = int(self.target.pod_sql(
                    pod, "SELECT pg_wal_lsn_diff(greatest(pg_last_wal_receive_lsn(), "
                         "pg_last_wal_replay_lsn()), '0/0')::bigint", timeout=10))
            except Exception as e:  # noqa: BLE001 - an unreachable standby is not a candidate
                self._mark("runbook_standby_unreachable", f"{pod}: {str(e)[:100]}")
        if not lsn:
            raise RuntimeError("no standby is reachable")
        return lsn

    def _promote(self, pod: str) -> None:
        if self.target.pod_sql(pod, "SELECT pg_promote(true, 60)", timeout=70) != "t":
            raise RuntimeError(f"pg_promote failed on {pod}")
        self._mark("runbook_promoted", pod)

    def _others(self, pod: str) -> list[str]:
        c = self.target.cluster
        return [f"{c}-{i}" for i in range(3) if f"{c}-{i}" != pod]


class Runbook(_Script):
    def __init__(self, target, detection_s: float, reaction_s: float, fault_duration_s: float | None):
        super().__init__(target)
        self.detection_s = detection_s
        self.reaction_s = reaction_s
        self.fault_duration_s = fault_duration_s or 0.0
        self.action = "no-alarm"    # | "recovered-before-action" | "failover"
        with psycopg.connect(**target.admin_conninfo(), autocommit=True) as c:
            c.execute(f"CREATE TABLE IF NOT EXISTS {PROBE_TABLE} (at timestamptz DEFAULT clock_timestamp())")

    def _write_ok(self) -> bool:
        """One small write through the Service. Runs in a helper thread: a hanging commit cannot be
        interrupted, so it is abandoned after PROBE_TIMEOUT_S and counts as a failure."""
        result: dict = {}

        def work():
            try:
                with psycopg.connect(**self.target.admin_conninfo(), autocommit=True) as c:
                    c.execute(f"INSERT INTO {PROBE_TABLE} DEFAULT VALUES")
                result["ok"] = True
            except Exception as e:  # noqa: BLE001
                result["error"] = e
        t = threading.Thread(target=work, daemon=True)
        t.start()
        t.join(PROBE_TIMEOUT_S)
        return result.get("ok", False)

    def _run(self, old: str) -> None:
        down_since: float | None = None
        up_since: float | None = None
        while not self._stop.is_set():
            began = time.perf_counter()
            if self._write_ok():
                if down_since is not None:
                    self._mark("watchdog_up")
                down_since = None
                up_since = up_since if up_since is not None else began
                now = time.perf_counter()
                if now - up_since >= STABLE_S and now - self.t0 >= self.fault_duration_s:
                    break       # the fault is over and the database works: nobody has to act
            else:
                up_since = None
                if down_since is None:
                    down_since = began
                    self._mark("watchdog_down", at=began)
                if time.perf_counter() - down_since >= self.detection_s:
                    self._mark("outage_detected", f"no write for {self.detection_s:g} s")
                    if self._stop.wait(self.reaction_s):
                        return
                    self._mark("runbook_started", f"{self.reaction_s:g} s after the alarm")
                    if not (self._write_ok() or self._write_ok()):   # tried twice before acting
                        self.action = "failover"
                        self._failover(old)
                        self._rejoin(old)
                        break
                    self.action = "recovered-before-action"
                    self._mark("runbook_no_failover", "writes work again")
                    down_since = None
            self._stop.wait(max(0.0, PROBE_INTERVAL_S - (time.perf_counter() - began)))
        self._mark("runbook_finished", self.action)
        self.finished = True

    def _failover(self, old: str) -> None:
        lsn = self._received(self._others(old))
        new = max(lsn, key=lsn.get)
        self._mark("runbook_candidate", f"{new} ({', '.join(f'{p}={v}' for p, v in lsn.items())})")
        self.target.point_service(new)
        self._mark("runbook_service_moved", new)
        self._promote(new)
        for pod in lsn:
            if pod != new:
                # Do not wait for wal_receiver_timeout (60 s by default). pg_terminate_backend had
                # no effect on the walreceiver (trial 2026-12-19), so it gets a SIGTERM; the
                # standby starts a new one, which connects through the Service.
                self._exec(pod, "pid=$(psql -U postgres -AtXc 'SELECT pid FROM pg_stat_wal_receiver'); "
                                "[ -z \"$pid\" ] || kill $pid")
                self._mark("runbook_standby_reconnected", pod)

    def _rejoin(self, old: str) -> None:
        # A frozen node gives its pod back only when the fault ends.
        deadline = self.t0 + self.fault_duration_s + REJOIN_TIMEOUT_S
        while True:
            try:
                self._exec(old, "touch /var/lib/postgresql/RECLONE", timeout=10)
                break
            except Exception:  # noqa: BLE001 - the pod is not running yet (or its node is frozen)
                if time.perf_counter() > deadline:
                    raise TimeoutError(f"{old} did not come back in time")
                if self._stop.wait(1):
                    return
        self._mark("runbook_old_primary_back", old)
        kubectl("-n", self.target.namespace, "delete", "pod", old, "--wait=false")
        self._mark("runbook_reclone_started", old)

    def metrics(self) -> dict:
        at = {e: p - self.t0 for p, e, _ in self.marks}
        promoted = at.get("runbook_promoted")
        detected = at.get("outage_detected")
        return {"detection_s": self.detection_s, "reaction_s": self.reaction_s,
                "outage_detected_s": None if detected is None else round(detected, 3),
                "runbook_action": self.action,
                "runbook_script_s": round(promoted - at["runbook_started"], 3) if promoted else None}


class UpgradeRunbook(_Script):
    """Minor upgrade by hand: standbys first, one at a time, the primary last.

    method None:         the primary's pod is deleted; the StatefulSet brings it back on the new image.
    method "switchover": the old primary is prepared as a standby, the Service is moved, the old
                         primary shuts down cleanly (its standbys receive all WAL first) and the
                         other instance is promoted. No re-clone is needed.
    """

    def __init__(self, target, image: str, method: str | None):
        super().__init__(target)
        self.image = image
        self.method = method

    def _replace(self, pod: str) -> None:
        """Deletes the pod gracefully and waits until that pod object is gone."""
        kubectl("-n", self.target.namespace, "delete", "pod", pod, "--wait=true", timeout=120)
        self._mark("upgrade_pod_replaced", pod)

    def _wait_healthy(self, pod: str, timeout: float = 300) -> None:
        from .lifecycle import instance_pods
        deadline = time.perf_counter() + timeout
        while time.perf_counter() < deadline:
            try:
                image = {p["name"]: p["image"] for p in instance_pods(self.target)}.get(pod)
                if image == self.image and self.target.status().healthy:
                    self._mark("upgrade_pod_ready", pod)
                    return
            except Exception:  # noqa: BLE001 - e.g. the API server briefly not answering
                pass
            if self._stop.wait(0.5):
                raise RuntimeError("stopped")
        raise TimeoutError(f"{pod} did not come back healthy on {self.image}")

    def _run(self, primary: str) -> None:
        t = self.target
        t.set_image(self.image)     # updateStrategy OnDelete: no pod changes by itself
        for pod in sorted(self._others(primary), reverse=True):
            self._replace(pod)
            self._wait_healthy(pod)
        if self.method == "switchover":
            lsn = self._received(self._others(primary))
            new = max(lsn, key=lsn.get)
            self._mark("runbook_candidate", new)
            self._exec(primary, "set -e; psql -U postgres -v ON_ERROR_STOP=1 -qX -c \"ALTER SYSTEM SET "
                                "primary_conninfo = 'host=pg-exp-primary user=replicator "
                                "password=$REPLICATION_PASSWORD application_name=$HOSTNAME'\"; "
                                "touch \"$PGDATA/standby.signal\"")
            t.point_service(new)
            self._mark("runbook_service_moved", new)
            self._replace(primary)
            self._promote(new)
        else:
            self._replace(primary)
        self._wait_healthy(primary)
        self.finished = True
