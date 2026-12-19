"""Failover runbook for the manual target: what the person on call does, as a script.

Measurement model (decision 2026-10-29): manual RTO = human reaction time + script time.
The reaction time is a real wait, not a number added afterwards, because the cluster changes
meanwhile: the StatefulSet may already have brought the old primary back.

  0. T0 + reaction_s: the person starts looking.
  1. Does the primary accept writes through the Service? Yes -> nothing to do.
  2. No -> pick the reachable standby with the most WAL received.
  3. Move the Service (and the topology record) to it. Done before the promotion, so that no new
     client connection can reach the old primary any more.
  4. Promote it (pg_promote) and make the other standby reconnect.
  5. When the old primary runs again, re-clone it as a standby (its data may have diverged;
     "a standby server must be recreated", postgresql.org/docs/18/warm-standby-failover.html).
"""
import threading
import time

import psycopg

from .kube import kubectl

REJOIN_TIMEOUT_S = 600


class Runbook:
    def __init__(self, target, reaction_s: float):
        self.target = target
        self.reaction_s = reaction_s
        self.marks: list[tuple[float, str, str]] = []
        self.action: str | None = None      # "none" | "failover"
        self.finished = False
        self.error: Exception | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self, t0: float, old_primary: str) -> None:
        self.t0 = t0
        self._thread = threading.Thread(target=self._run, args=(old_primary,), daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=60)

    def _mark(self, event: str, detail: str = "") -> None:
        self.marks.append((time.perf_counter(), event, detail))

    def _run(self, old: str) -> None:
        try:
            if self._stop.wait(max(0.0, self.t0 + self.reaction_s - time.perf_counter())):
                return
            self._mark("runbook_started", f"reaction time {self.reaction_s:g} s")
            if self._primary_ok():
                self.action = "none"
                self._mark("runbook_no_failover", "the primary answers through the Service")
            else:
                self.action = "failover"
                self._failover(old)
                self._rejoin(old)
            self.finished = True
            self._mark("runbook_finished", self.action)
        except Exception as e:  # noqa: BLE001 - reported through the watch loop
            self.error = e

    def _primary_ok(self) -> bool:
        """Two tries, like a person who repeats a failed command before acting on it."""
        for _ in range(2):
            try:
                with psycopg.connect(**self.target.admin_conninfo(), autocommit=True) as c:
                    if not c.execute("SELECT pg_is_in_recovery()").fetchone()[0]:
                        return True
            except psycopg.Error as e:
                self._mark("runbook_check_failed", str(e).strip().splitlines()[0][:150])
        return False

    def _failover(self, old: str) -> None:
        t = self.target
        standbys = [f"{t.cluster}-{i}" for i in range(3) if f"{t.cluster}-{i}" != old]
        lsn: dict[str, int] = {}
        for pod in standbys:
            try:
                lsn[pod] = int(t.pod_sql(pod, "SELECT pg_wal_lsn_diff(greatest(pg_last_wal_receive_lsn(), "
                                              "pg_last_wal_replay_lsn()), '0/0')::bigint", timeout=10))
            except Exception as e:  # noqa: BLE001 - an unreachable standby is not a candidate
                self._mark("runbook_standby_unreachable", f"{pod}: {str(e)[:100]}")
        if not lsn:
            raise RuntimeError("no standby is reachable")
        new = max(lsn, key=lsn.get)
        self._mark("runbook_candidate", f"{new} ({', '.join(f'{p}={v}' for p, v in lsn.items())})")
        t.point_service(new)
        self._mark("runbook_service_moved", new)
        if t.pod_sql(new, "SELECT pg_promote(true, 60)", timeout=70) != "t":
            raise RuntimeError(f"pg_promote failed on {new}")
        self._mark("runbook_promoted", new)
        for pod in lsn:
            if pod != new:
                # Do not wait for wal_receiver_timeout (60 s by default). pg_terminate_backend had
                # no effect on the walreceiver (trial 20261219-164605), so it gets a SIGTERM; the
                # standby starts a new one, which connects through the Service.
                kubectl("-n", t.namespace, "exec", pod, "-c", t.container, "--", "sh", "-c",
                        "pid=$(psql -U postgres -AtXc 'SELECT pid FROM pg_stat_wal_receiver'); "
                        "[ -z \"$pid\" ] || kill $pid", timeout=15)
                self._mark("runbook_standby_reconnected", pod)

    def _rejoin(self, old: str) -> None:
        t = self.target
        deadline = time.perf_counter() + REJOIN_TIMEOUT_S
        while True:
            try:
                kubectl("-n", t.namespace, "exec", old, "-c", t.container, "--",
                        "touch", "/var/lib/postgresql/RECLONE", timeout=10)
                break
            except Exception:  # noqa: BLE001 - the pod is not running yet (or its node is frozen)
                if time.perf_counter() > deadline:
                    raise TimeoutError(f"{old} did not come back within {REJOIN_TIMEOUT_S} s")
                if self._stop.wait(1):
                    return
        self._mark("runbook_old_primary_back", old)
        kubectl("-n", t.namespace, "delete", "pod", old, "--wait=false")
        self._mark("runbook_reclone_started", old)

    def timeline(self) -> list[dict]:
        return [{"t_s": round(p - self.t0, 3), "event": e, "detail": d} for p, e, d in self.marks]

    def metrics(self) -> dict:
        at = {e: p - self.t0 for p, e, _ in self.marks}
        promoted = at.get("runbook_promoted")
        return {"human_reaction_s": self.reaction_s, "runbook_action": self.action,
                "runbook_script_s": round(promoted - at["runbook_started"], 3) if promoted else None}
