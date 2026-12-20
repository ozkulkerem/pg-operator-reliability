"""Campaign: runs the scenarios of pgrel.scenarios with N repetitions each.

- The target is switched when needed (pgrel.switch).
- Progress is stored in results/<campaign>/progress.json. The same command resumes an interrupted
  campaign: finished scenarios are skipped, and an unfinished one goes on after its last saved run.
- A run that fails is repeated (a scenario is given up after ATTEMPTS failures in a row); every
  error is recorded in progress.json, so failures stay visible.
- After every scenario docs/<campaign>.md is regenerated (pgrel.report).

Usage (from backend/):
    python -m pgrel.campaign campaign-02            # run / resume
    python -m pgrel.campaign campaign-02 --dry-run  # list scenarios and estimated duration
"""
import argparse
import json
import sys
import threading
import time
import traceback
import urllib.request
from datetime import datetime

from .experiment import TARGETS, ExperimentConfig, run_experiment
from .paths import RESULTS_DIR
from .replication import ensure_replicating
from .report import write_report
from .scenarios import REPETITIONS, all_scenarios
from .switch import activate, active_target

ATTEMPTS = 3
HEARTBEAT = RESULTS_DIR / ".campaign-heartbeat"   # read by the API: no panel experiment meanwhile
HEARTBEAT_S = 20


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def log(msg: str) -> None:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


def campaign_running() -> str | None:
    """Name of the campaign running now (its heartbeat file is fresh), else None."""
    try:
        if time.time() - HEARTBEAT.stat().st_mtime < 3 * HEARTBEAT_S:
            return HEARTBEAT.read_text(encoding="utf-8").strip() or None
    except FileNotFoundError:
        pass
    return None


def _beat(name: str, stop: threading.Event) -> None:
    while not stop.is_set():
        try:
            HEARTBEAT.write_text(name, encoding="utf-8")
        except OSError:   # read by the API at the same moment: the next beat follows soon
            pass
        stop.wait(HEARTBEAT_S)
    HEARTBEAT.unlink(missing_ok=True)


def _panel_busy() -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/api/components", timeout=20) as r:
            return bool(json.load(r)["api"]["busy"])
    except Exception:  # noqa: BLE001 - the panel is optional
        return False


def load_progress(path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"scenarios": {}}


def save_progress(path, progress: dict) -> None:
    tmp = path.with_suffix(".tmp")   # never leave a half-written file behind
    tmp.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    for _ in range(10):
        try:
            tmp.replace(path)
            return
        except PermissionError:      # Windows: the API is reading the file right now
            time.sleep(0.2)
    tmp.replace(path)


def runs_done(exp_dir) -> int:
    return len(list(exp_dir.glob("run-*/summary.json")))


def _prepare_target(name: str) -> None:
    """Makes the target active with every standby following the primary; rebuilds it if needed."""
    if active_target() != name:
        log(f"switching to {name}")
        try:
            activate(name, log=lambda m: log(f"  {m}"), healthy_timeout=300)
        except TimeoutError as e:
            log(f"  {name}: {e}")
    ensure_replicating(TARGETS[name](), log=lambda m: log(f"  {m}"), healthy_timeout=300,
                       evidence=RESULTS_DIR / "repairs" / f"{datetime.now():%Y%m%d-%H%M%S}-{name}")


def run_scenario(s, entry: dict, root, repetitions: int, save) -> None:
    settings = {"target": s.target, "fault": s.fault, "extra": s.extra}
    if entry.get("experiment_dir") and {k: entry.get(k) for k in settings} != settings:
        entry.clear()   # the definition changed: runs with different settings are never mixed
    entry.update(settings, status="running", repetitions=repetitions)
    entry.setdefault("started_at", _now())
    entry.setdefault("errors", [])
    entry.setdefault("experiment_dir", f"{datetime.now():%Y%m%d-%H%M%S}")
    entry.pop("error", None)
    save()
    exp_dir = root / entry["experiment_dir"]
    cfg = ExperimentConfig(target=s.target, fault=s.fault, repetitions=repetitions,
                           group=root.name, extra={"scenario": s.key}, **s.extra)

    def emit(kind, **payload):
        if kind == "run_result":
            r = payload["result"]
            log(f"  {s.key} run {r['run']}: gap={r.get('max_commit_gap_s')} s "
                f"T2={r.get('full_recovery_s')} s lost={r.get('rpo_lost_count')}"
                + (" STUCK STANDBY" if r.get("replica_stuck") else ""))
        elif kind == "repair":
            log(f"  {s.key}: {payload['detail']}")

    failures = 0
    while True:
        before = runs_done(exp_dir)
        log(f"{s.key}: start ({exp_dir.name}, {before}/{repetitions} runs done)")
        try:
            _prepare_target(s.target)
            run_experiment(cfg, exp_dir, emit=emit)
            entry.update(status="done", finished_at=_now())
            log(f"{s.key}: done")
            return
        except Exception as e:  # noqa: BLE001 - record, then try again
            done = runs_done(exp_dir)
            failures = 1 if done > before else failures + 1
            entry["errors"].append({"at": _now(), "run": done + 1, "error": f"{type(e).__name__}: {e}"[:500]})
            log(f"{s.key}: run {done + 1} FAILED ({failures}/{ATTEMPTS}): {e}")
            traceback.print_exc()
            if failures >= ATTEMPTS:
                entry.update(status="failed", error=entry["errors"][-1]["error"], finished_at=_now())
                return
            save()
            time.sleep(30)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("campaign")
    p.add_argument("--repetitions", type=int, default=REPETITIONS)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--only", nargs="*", help="run only these scenario keys")
    a = p.parse_args(argv)
    if a.campaign == "campaign-01":
        p.error("campaign-01 was the pretest; its scenarios are not in the list any more")
    unknown = set(a.only or []) - {s.key for s in all_scenarios()}
    if unknown:
        p.error(f"unknown scenarios: {', '.join(sorted(unknown))}")

    root = RESULTS_DIR / a.campaign
    progress_path = root / "progress.json"
    progress = load_progress(progress_path)
    todo = []
    for s in all_scenarios():
        e = progress["scenarios"].get(s.key, {})
        if (a.only and s.key not in a.only) or (e.get("status") == "done" and e.get("repetitions", 0) >= a.repetitions):
            continue
        done = runs_done(root / e["experiment_dir"]) if e.get("experiment_dir") else 0
        todo.append((s, max(0, a.repetitions - done)))

    total = sum(s.est_min * left for s, left in todo)
    log(f"campaign {a.campaign}: {len(todo)} scenarios to run, ~{total:.0f} min (~{total / 60:.1f} h)")
    for s, left in todo:
        log(f"  {s.key}: {left} runs, ~{s.est_min * left:.0f} min")
    if a.dry_run:
        return 0
    if campaign_running():
        p.error(f"a campaign is already running: {campaign_running()}")
    if _panel_busy():
        p.error("the panel is running an experiment; wait until it ends")

    root.mkdir(parents=True, exist_ok=True)
    stop = threading.Event()
    beat = threading.Thread(target=_beat, args=(a.campaign, stop), daemon=True)
    beat.start()
    try:
        for s, _left in todo:
            entry = progress["scenarios"].setdefault(s.key, {})
            run_scenario(s, entry, root, a.repetitions, lambda: save_progress(progress_path, progress))
            save_progress(progress_path, progress)
            try:
                write_report(a.campaign)
            except Exception as e:  # noqa: BLE001
                log(f"report failed: {e}")
    finally:
        stop.set()
        beat.join(timeout=5)
    log("campaign finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
