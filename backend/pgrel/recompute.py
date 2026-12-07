"""Recomputes an experiment's metrics from the raw CSV files.

Use it when a metric definition changes, instead of re-running the experiment:
    python -m pgrel.recompute ../results/example-01/20261207-022316
"""
import csv
import json
import sys
from pathlib import Path

from .summary import write_summary
from .verifier import compute_metrics, split_brain_metrics
from .writer import Attempt


def recompute_run(run_dir: Path) -> dict:
    attempts, in_table = [], set()
    with open(run_dir / "attempts.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            a = Attempt(int(r["id"]), float(r["start_s"]), float(r["end_s"]),
                        r["success"] == "1", r["error"])
            attempts.append(a)
            if r["in_table"] == "1":
                in_table.add(a.id)
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    summary.update(compute_metrics(attempts, in_table, t0=0.0))  # CSV times are already relative to T0
    summary.update(split_brain_metrics(attempts, in_table, 0.0, summary.get("primary_switched_s")))
    if "max_primaries" in summary:  # renamed field
        summary["metrics_max_primaries"] = summary.pop("max_primaries")
    (run_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                          encoding="utf-8")
    return summary


def recompute_experiment(exp_dir: Path) -> list[dict]:
    runs = [recompute_run(d) for d in sorted(exp_dir.glob("run-*")) if (d / "summary.json").exists()]
    meta = json.loads((exp_dir / "config.json").read_text(encoding="utf-8"))
    write_summary(exp_dir, runs, meta)
    return runs


def main(argv=None) -> int:
    for exp_dir in map(Path, argv or sys.argv[1:]):
        runs = recompute_experiment(exp_dir)
        print(f"{exp_dir}: {len(runs)} runs recomputed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
