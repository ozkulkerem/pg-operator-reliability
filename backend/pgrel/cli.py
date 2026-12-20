"""Command line interface for the experiment engine.

Example (from backend/):
    python -m pgrel.cli --target cnpg --fault primary-pod-kill --repetitions 3 --group example-01
"""
import argparse
import sys
from datetime import datetime

from .experiment import FAULTS, TARGETS, ExperimentConfig, run_experiment
from .paths import RESULTS_DIR


def print_event(kind, **p):
    now = f"{datetime.now():%H:%M:%S}"
    if kind == "stage":
        print(f"[{now}] run {p['run']}: {p['stage']}", flush=True)
    elif kind == "milestone":
        print(f"[{now}]   {p['name']} at {p['t_s']} s ({p['detail']})", flush=True)
    elif kind == "repair":
        print(f"[{now}]   repair: {p['detail']}", flush=True)
    elif kind == "reset":
        print(f"[{now}]   reset: {p['detail']}", flush=True)
    elif kind == "run_result":
        r = p["result"]
        print(f"[{now}]   RTO(write)={r['rto_write_s']} s  T2={r['full_recovery_s']} s  "
              f"RPO lost={r['rpo_lost_count']}  {r['old_primary']}->{r['new_primary']}", flush=True)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="PostgreSQL operator reliability experiment")
    p.add_argument("--target", choices=TARGETS, default="cnpg")
    p.add_argument("--fault", choices=FAULTS, default="primary-pod-kill")
    p.add_argument("--repetitions", type=int, default=3)
    p.add_argument("--group", default="cli", help="results/<group>/<timestamp>/")
    p.add_argument("--warmup", type=float, default=10)
    p.add_argument("--warmup-max", type=float, default=None,
                   help="draw each run's warm-up at random from [--warmup, --warmup-max] (s)")
    p.add_argument("--warmup-seed", type=int, default=None,
                   help="same seed = same warm-ups per run number (to compare targets)")
    p.add_argument("--post-fault", type=float, default=5)
    p.add_argument("--interval", type=float, default=0.05)
    p.add_argument("--rest", type=float, default=20, help="pause between runs (s)")
    p.add_argument("--fault-duration", type=float, default=60, help="network partition length (s)")
    p.add_argument("--smart-shutdown-timeout", type=int, default=None,
                   help="set the cluster's smartShutdownTimeout for this experiment (restored afterwards)")
    p.add_argument("--client-timeout", type=float, default=None,
                   help="writer gives up on a write after this many seconds (default: no timeout)")
    p.add_argument("--sync-replicas", type=int, default=None,
                   help="0 = asynchronous, N = synchronous quorum of N standbys (restored afterwards)")
    p.add_argument("--dataset-mb", type=int, default=200, help="backup operations: data loaded before each run")
    p.add_argument("--pitr-after", type=float, default=20, help="restore-pitr: writes after the target time (s)")
    p.add_argument("--immediate-checkpoint", action="store_true",
                   help="backup operations: start backups with an immediate checkpoint "
                        "(CNPG immediateCheckpoint, pgBackRest start-fast)")
    p.add_argument("--detection", type=float, default=30,
                   help="manual target: seconds of uninterrupted failed writes before the alarm")
    p.add_argument("--reaction", type=float, default=30,
                   help="manual target: seconds from the alarm until the person starts the runbook")
    a = p.parse_args(argv)

    cfg = ExperimentConfig(target=a.target, fault=a.fault, repetitions=a.repetitions,
                           interval_s=a.interval, warmup_s=a.warmup,
                           warmup_max_s=a.warmup_max, warmup_seed=a.warmup_seed, post_fault_s=a.post_fault,
                           rest_s=a.rest, fault_duration_s=a.fault_duration,
                           smart_shutdown_timeout_s=a.smart_shutdown_timeout,
                           sync_replicas=a.sync_replicas, client_timeout_s=a.client_timeout, group=a.group,
                           dataset_mb=a.dataset_mb, pitr_after_s=a.pitr_after,
                           immediate_checkpoint=a.immediate_checkpoint,
                           detection_s=a.detection, reaction_s=a.reaction)
    exp_dir = RESULTS_DIR / a.group / datetime.now().strftime("%Y%m%d-%H%M%S")
    run_experiment(cfg, exp_dir, emit=print_event)
    print(f"Results: {exp_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
