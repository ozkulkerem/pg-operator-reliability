"""B5 verification: the CNPG standby left behind after a node freeze (docs/b5-verification-plan.md).

Runs the campaign's cnpg-node-freeze scenario (shorter freeze) through the normal engine and,
next to it, a sampler thread that every second records for each instance that is not the
frozen primary:
  - the TCP sockets to port 5432 from /proc/net/tcp (state, remote address, queues),
  - the WAL receiver process (pg_stat_activity: pid, wait_event, backend_start) and
    pg_stat_wal_receiver (status, received_tli, sender_host),
plus the pod IP behind the -rw Service and the Cluster status.

Arms:
  v1  observation only
  v2  as soon as the operator has moved the primary to another instance and the -rw Service
      points to it, the WAL receiver of every other standby is terminated once
      (SIGTERM to its process), so it reconnects through the updated Service.

Usage (from backend/):  python -m pgrel.b5_verify v1 5   |   python -m pgrel.b5_verify v2 5
"""
import csv
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .campaign import _beat
from .experiment import ExperimentConfig, run_once
from .kube import kubectl, kubectl_json
from .paths import RESULTS_DIR
from .targets.cnpg import CnpgTarget

FREEZE_S = 180
OUT = RESULTS_DIR / "b5-verify"
TCP_STATES = {"01": "ESTABLISHED", "02": "SYN_SENT", "03": "SYN_RECV", "04": "FIN_WAIT1",
              "05": "FIN_WAIT2", "06": "TIME_WAIT", "07": "CLOSE", "08": "CLOSE_WAIT",
              "09": "LAST_ACK", "0A": "LISTEN", "0B": "CLOSING"}
PG_PORT_HEX = "1538"   # 5432

WALRECEIVER_SQL = (
    "SELECT 'act', pid, coalesce(wait_event_type,''), coalesce(wait_event,''), backend_start::text "
    "FROM pg_stat_activity WHERE backend_type = 'walreceiver' "
    "UNION ALL SELECT 'wr', pid, status, received_tli::text, coalesce(sender_host,'') "
    "FROM pg_stat_wal_receiver"
)
# pg_terminate_backend refuses the WAL receiver ("PID n is not a PostgreSQL backend process": it is an
# auxiliary process, tried 2026-12-25), so it is sent SIGTERM from the container; the startup process
# starts a new one.
TERMINATE_SH = ("pid=$(psql -X -U postgres -At -c \"SELECT pid FROM pg_stat_activity "
                "WHERE backend_type = 'walreceiver'\"); [ -n \"$pid\" ] && kill -TERM $pid; "
                "echo \"pid=$pid rc=$?\"")


def _ip(hex_addr: str) -> str:
    """'0100007F:1538' -> '127.0.0.1:5432' (IPv4 in /proc/net/tcp is little-endian)."""
    addr, port = hex_addr.split(":")
    if len(addr) == 8:
        ip = ".".join(str(int(addr[i:i + 2], 16)) for i in (6, 4, 2, 0))
    else:
        ip = addr   # IPv6: kept raw
    return f"{ip}:{int(port, 16)}"


def parse_tcp(text: str) -> list[dict]:
    """Sockets whose local or remote port is 5432, except the listening ones."""
    out = []
    for line in text.splitlines():
        f = line.split()
        if len(f) < 5 or ":" not in f[1] or f[0] == "sl":
            continue
        local, remote, st, queues = f[1], f[2], f[3], f[4]
        if PG_PORT_HEX not in (local.split(":")[1], remote.split(":")[1]) or st == "0A":
            continue
        tx, rx = queues.split(":")
        out.append({"local": _ip(local), "remote": _ip(remote), "state": TCP_STATES.get(st, st),
                    "tx_queue": int(tx, 16), "rx_queue": int(rx, 16)})
    return out


class Sampler(threading.Thread):
    def __init__(self, target: CnpgTarget, out: Path, arm: str):
        super().__init__(daemon=True)
        self.target, self.out, self.arm = target, out, arm
        self.stop = threading.Event()
        self.old_primary: str | None = None   # until the fault: the primary seen at the start
        self.fault_unix: float | None = None    # set by fault_injected; the intervention waits for it
        self.done = False
        self.intervened: list[dict] = []
        self.rows: list[dict] = []

    def pods(self) -> dict[str, str]:
        items = kubectl_json("-n", self.target.namespace, "get", "pods", "-l", self.target.pod_selector)["items"]
        return {p["metadata"]["name"]: p.get("status", {}).get("podIP", "") for p in items}

    def rw_ips(self) -> list[str]:
        slices = kubectl_json("-n", self.target.namespace, "get", "endpointslices",
                              "-l", f"kubernetes.io/service-name={self.target.cluster}-rw")["items"]
        return sorted(a for s in slices for e in s.get("endpoints") or [] for a in e.get("addresses", []))

    def probe(self, pod: str) -> dict:
        script = ("cat /proc/net/tcp /proc/net/tcp6; echo '@@@'; "
                  f"psql -X -U postgres -At -F '|' -c \"{WALRECEIVER_SQL}\"")
        try:
            text = kubectl("-n", self.target.namespace, "exec", pod, "-c", "postgres", "--",
                           "sh", "-c", script, timeout=8)
        except Exception as e:  # noqa: BLE001
            return {"error": str(e)[:160]}
        tcp, _, sql = text.partition("@@@")
        rec = {"tcp": parse_tcp(tcp), "walreceiver": [], "wal_receiver": []}
        for line in sql.strip().splitlines():
            f = line.split("|")
            if f[0] == "act":
                rec["walreceiver"].append({"pid": f[1], "wait_event_type": f[2], "wait_event": f[3],
                                           "backend_start": f[4]})
            elif f[0] == "wr":
                rec["wal_receiver"].append({"pid": f[1], "status": f[2], "received_tli": f[3],
                                            "sender_host": f[4]})
        return rec

    def intervene(self, status, pods: dict, rw: list[str]) -> None:
        """v2: once the primary moved and -rw points to it, restart the other standbys' WAL receivers."""
        # Only after the fault: the preflight may repair a standby left from the previous run and
        # move the primary, which must not count as the failover (bug in the first v2 attempt).
        if (self.arm != "v2" or self.done or self.fault_unix is None
                or not status.primary or status.primary == self.old_primary):
            return
        if pods.get(status.primary) not in rw:
            return
        for pod in pods:
            if pod in (status.primary, self.old_primary):
                continue
            t = time.time()
            try:
                r = kubectl("-n", self.target.namespace, "exec", pod, "-c", "postgres", "--",
                            "sh", "-c", TERMINATE_SH, timeout=10).strip()
            except Exception as e:  # noqa: BLE001
                r = f"error: {str(e)[:160]}"
            self.intervened.append({"unix": round(t, 3), "pod": pod, "result": r,
                                    "new_primary": status.primary})
            if r.endswith("rc=0") and not r.startswith("pid= "):
                self.done = True   # a failed attempt is retried on the next sample

    def run(self) -> None:
        pool = ThreadPoolExecutor(max_workers=4)
        while not self.stop.is_set():
            t = time.time()
            row = {"unix": round(t, 3)}
            try:
                pods = self.pods()
                status = self.target.status()
                rw = self.rw_ips()
                row.update(primary=status.primary, target_primary=status.target_primary,
                           ready=status.ready, phase=status.phase, rw_ips=rw, pod_ips=pods)
                watched = [p for p in pods if p != self.old_primary]
                row["pods"] = dict(zip(watched, pool.map(self.probe, watched)))
                self.intervene(status, pods, rw)
            except Exception as e:  # noqa: BLE001 - the API server may briefly not answer
                row["error"] = str(e)[:160]
            self.rows.append(row)
            self.stop.wait(max(0.0, 1.0 - (time.time() - t)))
        pool.shutdown(wait=False)

    def save(self) -> None:
        with open(self.out / "samples.jsonl", "w", encoding="utf-8") as f:
            for r in self.rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        (self.out / "intervention.json").write_text(json.dumps(self.intervened, indent=2), encoding="utf-8")


def tcp_timeline(rows: list[dict], pod: str) -> list[dict]:
    """Changes of (TCP sockets, WAL receiver wait event, wal receiver status) of one pod."""
    out, last = [], None
    for r in rows:
        rec = r.get("pods", {}).get(pod)
        if not rec or "error" in rec:
            continue
        key = (tuple(sorted((s["remote"], s["state"]) for s in rec["tcp"] if s["remote"].endswith(":5432"))),
               tuple(w["wait_event"] for w in rec["walreceiver"]),
               tuple((w["status"], w["received_tli"], w["sender_host"]) for w in rec["wal_receiver"]))
        if key != last:
            out.append({"unix": r["unix"], "tcp": key[0], "wait_event": key[1], "wal_receiver": key[2]})
            last = key
    return out


def main(arm: str, runs: int) -> None:
    if arm not in ("v1", "v2"):
        raise SystemExit("arm must be v1 or v2")
    target = CnpgTarget()
    root = OUT / f"{datetime.now():%Y%m%d-%H%M%S}-{arm}"
    root.mkdir(parents=True, exist_ok=True)
    cfg = ExperimentConfig(target="cnpg", fault="node-freeze", repetitions=runs, fault_duration_s=FREEZE_S,
                           client_timeout_s=2, group="b5-verify", extra={"arm": arm})
    # "config" and "started_at" keep the panel's experiment list (api/main.py) able to read this folder
    (root / "config.json").write_text(json.dumps({"config": asdict(cfg),
                                                  "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                                                  "arm": arm, "runs": runs, "freeze_s": FREEZE_S,
                                                  "versions": target.versions(),
                                                  "rw_cluster_ip": kubectl("-n", target.namespace, "get", "svc",
                                                                           f"{target.cluster}-rw", "-o",
                                                                           "jsonpath={.spec.clusterIP}")},
                                                 indent=2), encoding="utf-8")
    stop_beat = threading.Event()
    threading.Thread(target=_beat, args=(f"b5-verify-{arm}", stop_beat), daemon=True).start()
    try:
        for n in range(1, runs + 1):
            run_dir = root / f"run-{n:02d}"
            run_dir.mkdir(parents=True, exist_ok=True)
            sampler = Sampler(target, run_dir, arm)
            sampler.old_primary = target.status().primary
            sampler.start()

            def emit(kind, **p):
                if kind == "fault_injected":
                    sampler.old_primary = p["pod"]
                    sampler.fault_unix = time.time()
                if kind in ("stage", "milestone"):
                    print(f"[{datetime.now():%H:%M:%S}] {arm} run {n}: {kind} {p.get('stage') or p.get('name')} "
                          f"{p.get('t_s', '')} {p.get('detail', '')}", flush=True)
            try:
                result = run_once(target, cfg, n, run_dir, emit=emit)
            finally:
                sampler.stop.set()
                sampler.join(timeout=15)
                sampler.save()
            others = [p for p in sampler.rows[-1].get("pod_ips", {}) if p != sampler.old_primary] \
                if sampler.rows else []
            (run_dir / "tcp-timeline.json").write_text(
                json.dumps({p: tcp_timeline(sampler.rows, p) for p in others}, indent=2), encoding="utf-8")
            print(f"[{datetime.now():%H:%M:%S}] {arm} run {n}: stuck={result.get('replica_stuck')} "
                  f"T2={result.get('full_recovery_s')} intervened={len(sampler.intervened)}", flush=True)
    finally:
        stop_beat.set()


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5)
