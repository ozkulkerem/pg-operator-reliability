"""Campaign: runs a list of scenarios (target x fault x settings) with N repetitions each.

- Scenarios run in order; the target is switched when needed (pgrel.switch).
- Progress is stored in results/<campaign>/progress.json: a rerun skips finished scenarios,
  so an interrupted campaign can be resumed with the same command.
- A failing scenario is recorded and the campaign continues with the next one.
- At the end (and after every scenario) docs/<campaign>.md is regenerated (pgrel.report).

Usage (from backend/):
    python -m pgrel.campaign campaign-01            # run / resume
    python -m pgrel.campaign campaign-01 --dry-run  # list scenarios and estimated duration
"""
import argparse
import json
import sys
import time
import traceback
from dataclasses import asdict
from datetime import datetime

from .experiment import ExperimentConfig, run_experiment
from .paths import RESULTS_DIR
from .report import write_report
from .switch import activate, active_target

REPS = 10

# Core comparison set: the same scenarios for both operators. Percona first (fewer switches when
# it is already active). Estimated minutes per run include warm-up, recovery and rest.
SCENARIOS = [
    # key,                        target,   fault,                 extra settings,                       est. min/run
    ("percona-pod-kill",          "percona", "primary-pod-kill",     {},                                    0.8),
    ("percona-node-freeze",       "percona", "node-freeze",          {"fault_duration_s": 60},              1.9),
    ("percona-node-freeze-to2",   "percona", "node-freeze",          {"fault_duration_s": 60, "client_timeout_s": 2}, 1.9),
    ("percona-partition-async",   "percona", "chaos-partition-full", {"fault_duration_s": 90},              2.3),
    ("percona-partition-sync",    "percona", "chaos-partition-full", {"fault_duration_s": 90, "sync_replicas": 1}, 2.3),
    ("cnpg-pod-kill",             "cnpg",    "primary-pod-kill",     {},                                    1.2),
    ("cnpg-node-freeze",          "cnpg",    "node-freeze",          {"fault_duration_s": 60},              1.9),
    ("cnpg-node-freeze-to2",      "cnpg",    "node-freeze",          {"fault_duration_s": 60, "client_timeout_s": 2}, 1.9),
    ("cnpg-partition-async",      "cnpg",    "chaos-partition-full", {"fault_duration_s": 90},              4.3),
    ("cnpg-partition-sync",       "cnpg",    "chaos-partition-full", {"fault_duration_s": 90, "sync_replicas": 1}, 4.3),
]


def log(msg: str) -> None:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


def load_progress(path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"scenarios": {}}


def save_progress(path, progress: dict) -> None:
    path.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("campaign")
    p.add_argument("--repetitions", type=int, default=REPS)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--only", nargs="*", help="run only these scenario keys")
    a = p.parse_args(argv)

    root = RESULTS_DIR / a.campaign
    root.mkdir(parents=True, exist_ok=True)
    progress_path = root / "progress.json"
    progress = load_progress(progress_path)
    todo = [s for s in SCENARIOS if (not a.only or s[0] in a.only)
            and progress["scenarios"].get(s[0], {}).get("status") != "done"]

    total_min = sum(s[4] * a.repetitions for s in todo)
    log(f"campaign {a.campaign}: {len(todo)} scenarios to run, ~{total_min:.0f} min "
        f"(~{total_min / 60:.1f} h) at {a.repetitions} repetitions")
    for key, target, fault, extra, est in todo:
        log(f"  {key}: {target} {fault} {extra} ~{est * a.repetitions:.0f} min")
    if a.dry_run:
        return 0

    for key, target, fault, extra, _est in todo:
        entry = progress["scenarios"].setdefault(key, {})
        entry.update(status="running", started_at=datetime.now().astimezone().isoformat(timespec="seconds"),
                     target=target, fault=fault, extra=extra, repetitions=a.repetitions)
        save_progress(progress_path, progress)
        try:
            if active_target() != target:
                log(f"switching to {target}")
                activate(target, log=lambda m: log(f"  {m}"))
            cfg = ExperimentConfig(target=target, fault=fault, repetitions=a.repetitions,
                                   group=a.campaign, extra={"scenario": key}, **extra)
            exp_dir = root / f"{datetime.now():%Y%m%d-%H%M%S}"
            entry["experiment_dir"] = exp_dir.name
            save_progress(progress_path, progress)
            log(f"{key}: start ({exp_dir.name})")

            def emit(kind, **payload):
                if kind == "run_result":
                    r = payload["result"]
                    log(f"  {key} run {r['run']}: gap={r.get('max_commit_gap_s')} s "
                        f"switch={r.get('primary_switched_s')} s lost={r.get('rpo_lost_count')}")

            run_experiment(cfg, exp_dir, emit=emit)
            entry.update(status="done", finished_at=datetime.now().astimezone().isoformat(timespec="seconds"))
            log(f"{key}: done")
        except Exception as e:  # noqa: BLE001 - record and continue with the next scenario
            entry.update(status="failed", error=f"{type(e).__name__}: {e}"[:500],
                         finished_at=datetime.now().astimezone().isoformat(timespec="seconds"))
            log(f"{key}: FAILED {e}")
            traceback.print_exc()
            time.sleep(30)
        save_progress(progress_path, progress)
        try:
            write_report(a.campaign)
        except Exception as e:  # noqa: BLE001
            log(f"report failed: {e}")

    log("campaign finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
