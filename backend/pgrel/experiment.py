"""Experiment engine: target x fault x repetitions.

Flow of one run:
  preflight (cluster healthy?) -> prepare_table -> warmup (writer running) ->
  inject_fault (T0) -> failover_watch (until healthy again: T2) ->
  post_fault_writes -> verify (RPO) -> save

The engine reports progress through an `emit(kind, **payload)` callback so that the
CLI can print it and the API can stream it to the browser. Measurement itself never
depends on the callback.
"""
import csv
import json
import threading
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

from .targets.cnpg import CnpgTarget
from .verifier import compute_metrics, table_ids
from .writer import Writer

TARGETS = {"cnpg": CnpgTarget}
FAULTS = {
    "primary-pod-kill": {"hard": True},              # grace period 0, forced (crash-like)
    "primary-pod-delete-graceful": {"hard": False},  # normal delete (maintenance-like)
}
STAGES = ["preflight", "prepare_table", "warmup", "inject_fault", "failover_watch",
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
    post_fault_s: float = 5
    rest_s: float = 20
    watch_timeout_s: float = 300
    group: str = "ui"
    extra: dict = field(default_factory=dict)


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


def run_once(target, cfg: ExperimentConfig, run_no: int, run_dir: Path,
             emit: Emit = _noop, cancel: threading.Event | None = None,
             on_attempt=None) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)

    def stage(name):
        _check(cancel)
        emit("stage", run=run_no, stage=name)

    stage("preflight")
    wait_healthy(target, cancel=cancel)
    before = target.status()
    old_primary = before.primary
    emit("cluster", run=run_no, t_s=None, status=before.to_dict())

    stage("prepare_table")
    conninfo = target.conninfo()
    Writer.prepare_table(conninfo)

    stage("warmup")
    writer = Writer(conninfo, interval=cfg.interval_s, on_attempt=on_attempt)
    run_start = time.perf_counter()
    writer.start()
    emit("writer_started", run=run_no, perf=run_start)
    events: list[dict] = []
    try:
        _wait(cancel, cfg.warmup_s)

        stage("inject_fault")
        wall_clock = datetime.now().astimezone().isoformat(timespec="milliseconds")
        t0 = time.perf_counter()
        target.kill_primary(old_primary, hard=FAULTS[cfg.fault]["hard"])
        returned = time.perf_counter() - t0
        events.append({"t_s": 0.0, "event": "fault_injected", "detail": old_primary})
        events.append({"t_s": round(returned, 3), "event": "fault_command_returned", "detail": ""})
        emit("fault_injected", run=run_no, perf=t0, t_run_s=round(t0 - run_start, 3),
             pod=old_primary, fault=cfg.fault)

        stage("failover_watch")
        full_recovery = None
        primary_switched = None
        target_selected = None
        previous = None
        while time.perf_counter() - t0 < cfg.watch_timeout_s:
            _check(cancel)
            try:
                s = target.status()
            except Exception as e:  # noqa: BLE001
                events.append({"t_s": round(time.perf_counter() - t0, 3),
                               "event": "status_unavailable", "detail": str(e)[:120]})
                time.sleep(0.3)
                continue
            now = round(time.perf_counter() - t0, 3)
            key = (s.primary, s.target_primary, s.ready, s.phase)
            if key != previous:
                events.append({"t_s": now, "event": "status",
                               "detail": f"primary={s.primary} target={s.target_primary} "
                                         f"ready={s.ready}/{s.desired} phase={s.phase}"})
                emit("cluster", run=run_no, t_s=now, status=s.to_dict())
                previous = key
            if (target_selected is None and s.target_primary
                    and s.target_primary not in (old_primary, "pending")):
                target_selected = now
                emit("milestone", run=run_no, name="target_primary_selected", t_s=now,
                     detail=s.target_primary)
            if primary_switched is None and s.primary and s.primary != old_primary:
                primary_switched = now
                emit("milestone", run=run_no, name="primary_switched", t_s=now, detail=s.primary)
            if s.healthy and s.primary != old_primary:
                full_recovery = now
                emit("milestone", run=run_no, name="cluster_healthy", t_s=now, detail=s.primary)
                break
            time.sleep(0.3)

        stage("post_fault_writes")
        _wait(cancel, cfg.post_fault_s)
    finally:
        writer.stop()
        writer.join(timeout=30)

    stage("verify")
    ids = table_ids(conninfo)
    metrics = compute_metrics(writer.attempts, ids, t0)
    after = target.status()

    stage("save")
    result = {
        "run": run_no,
        "timestamp": wall_clock,
        "target": target.name,
        "fault": cfg.fault,
        "old_primary": old_primary,
        "new_primary": after.primary,
        "target_selected_s": target_selected,
        "primary_switched_s": primary_switched,
        "full_recovery_s": full_recovery,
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
        since = int(time.perf_counter() - t0 + cfg.warmup_s + 30)
        (run_dir / "operator.log").write_text(target.operator_log(since), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        (run_dir / "operator.log").write_text(f"unavailable: {e}", encoding="utf-8")
    emit("run_result", run=run_no, result=result)
    return result


def run_experiment(cfg: ExperimentConfig, exp_dir: Path, emit: Emit = _noop,
                   cancel: threading.Event | None = None, on_attempt=None) -> list[dict]:
    from .summary import write_summary

    target = TARGETS[cfg.target]()
    exp_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        "config": asdict(cfg),
        "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "versions": target.versions(),
        "settings": target.settings(),
    }
    (exp_dir / "config.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    emit("experiment_started", config=asdict(cfg), versions=meta["versions"],
         settings=meta["settings"])
    results: list[dict] = []
    for i in range(1, cfg.repetitions + 1):
        results.append(run_once(target, cfg, i, exp_dir / f"run-{i:02d}", emit, cancel, on_attempt))
        write_summary(exp_dir, results, meta)
        if i < cfg.repetitions:
            emit("stage", run=i, stage="rest")
            _wait(cancel, cfg.rest_s)
    return results
