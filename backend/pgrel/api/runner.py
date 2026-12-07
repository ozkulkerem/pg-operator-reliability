"""Runs one experiment at a time in a background thread and keeps its event log.

Events are numbered (seq) so a browser can (re)connect to the stream at any time and
receive everything it missed. At the end the log is saved as events.jsonl next to the
result files, so finished experiments can be replayed.
"""
import json
import threading
import time
import traceback
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from ..experiment import Cancelled, ExperimentConfig, run_experiment
from ..paths import RESULTS_DIR
from . import metrics

TICK_S = 0.25  # width of a write_tick bucket


def experiment_id(group: str, stamp: str) -> str:
    return f"{group}--{stamp}"


def experiment_dir(exp_id: str) -> Path:
    group, _, stamp = exp_id.partition("--")
    return RESULTS_DIR / group / stamp


class Session:
    def __init__(self, cfg: ExperimentConfig):
        self.cfg = cfg
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.id = experiment_id(cfg.group, stamp)
        self.dir = experiment_dir(self.id)
        self.status = "running"
        self.error: str | None = None
        self.events: list[dict] = []
        self.cancel = threading.Event()
        self._cond = threading.Condition()
        self._run_start: float | None = None
        self._run_no = 0
        self._bucket: dict | None = None
        self._bucket_lock = threading.Lock()
        self.thread = threading.Thread(target=self._main, daemon=True)

    # ---- event log -------------------------------------------------------
    def emit(self, kind: str, **payload) -> None:
        perf = payload.pop("perf", None)  # process-local clock value: not useful to the browser
        if kind == "writer_started":
            self._flush_bucket()
            with self._bucket_lock:
                self._run_start = perf
                self._run_no = payload.get("run", 0)
        if kind == "fault_injected":
            metrics.FAULT_INJECTED.set(time.time())
        if kind == "stage":
            metrics.set_stage(payload["stage"])
            metrics.EXPERIMENT_RUN.set(payload["run"])
            if payload["stage"] in ("verify", "rest"):
                self._flush_bucket()
        self._append(kind, payload)

    def _append(self, kind: str, payload: dict) -> None:
        with self._cond:
            event = {"seq": len(self.events) + 1, "ts": time.time(), "kind": kind, **payload}
            self.events.append(event)
            self._cond.notify_all()

    def wait_events(self, after: int, timeout: float) -> list[dict]:
        with self._cond:
            if len(self.events) <= after and self.status == "running":
                self._cond.wait(timeout)
            return self.events[after:]

    # ---- live writer statistics -------------------------------------------
    def on_attempt(self, a) -> None:
        latency = a.end - a.start
        metrics.WRITE_LATENCY.observe(latency)
        metrics.LAST_LATENCY.set(latency)
        (metrics.WRITE_SUCCESS if a.success else metrics.WRITE_FAILURE).inc()
        with self._bucket_lock:
            if self._run_start is None:
                return
            index = int((a.end - self._run_start) / TICK_S)
            if self._bucket is not None and self._bucket["index"] != index:
                self._flush_bucket_locked()
            if self._bucket is None:
                self._bucket = {"index": index, "ok": 0, "fail": 0, "max_latency_ms": 0.0}
            self._bucket["ok" if a.success else "fail"] += 1
            self._bucket["max_latency_ms"] = max(self._bucket["max_latency_ms"], latency * 1000)

    def _flush_bucket(self) -> None:
        with self._bucket_lock:
            self._flush_bucket_locked()

    def _flush_bucket_locked(self) -> None:
        b, self._bucket = self._bucket, None
        if b is not None:
            self._append("write_tick", {"run": self._run_no, "t_run_s": round(b["index"] * TICK_S, 2),
                                        "ok": b["ok"], "fail": b["fail"],
                                        "max_latency_ms": round(b["max_latency_ms"], 1)})

    # ---- thread body -----------------------------------------------------
    def _main(self) -> None:
        metrics.EXPERIMENT_ACTIVE.set(1)
        try:
            run_experiment(self.cfg, self.dir, emit=self.emit, cancel=self.cancel,
                           on_attempt=self.on_attempt)
            self.status = "done"
        except Cancelled:
            self.status = "cancelled"
        except Exception as e:  # noqa: BLE001
            self.status = "failed"
            self.error = f"{type(e).__name__}: {e}"
            traceback.print_exc()
        finally:
            self._flush_bucket()
            metrics.EXPERIMENT_ACTIVE.set(0)
            metrics.set_stage(None)
            self._append("experiment_finished", {"status": self.status, "error": self.error})
            self._save()

    def _save(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        with open(self.dir / "events.jsonl", "w", encoding="utf-8") as f:
            for e in self.events:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
        (self.dir / "status.json").write_text(json.dumps({
            "status": self.status, "error": self.error,
            "finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "config": asdict(self.cfg),
        }, ensure_ascii=False, indent=2), encoding="utf-8")


class Manager:
    def __init__(self):
        self._lock = threading.Lock()
        self.current: Session | None = None

    def busy(self) -> bool:
        return self.current is not None and self.current.status == "running"

    def start(self, cfg: ExperimentConfig) -> Session:
        with self._lock:
            if self.busy():
                raise RuntimeError("An experiment is already running")
            session = Session(cfg)
            self.current = session
            session.thread.start()
            return session

    def get(self, exp_id: str) -> Session | None:
        s = self.current
        return s if s is not None and s.id == exp_id else None


manager = Manager()
