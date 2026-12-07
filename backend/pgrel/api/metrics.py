"""Prometheus metrics exposed by the API at /metrics (scraped by Prometheus in the cluster).

These are for live viewing in Grafana only; the thesis numbers always come from the
result files written by the experiment engine.
"""
from prometheus_client import Counter, Gauge, Histogram

from ..experiment import STAGES

WRITE_SUCCESS = Counter("pgrel_write_success", "Successful writer INSERTs")
WRITE_FAILURE = Counter("pgrel_write_failure", "Failed writer attempts (connect or INSERT)")
WRITE_LATENCY = Histogram(
    "pgrel_write_latency_seconds", "Duration of writer attempts",
    buckets=(0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5),
)
LAST_LATENCY = Gauge("pgrel_write_last_latency_seconds", "Duration of the latest writer attempt")
EXPERIMENT_ACTIVE = Gauge("pgrel_experiment_active", "1 while an experiment is running")
EXPERIMENT_RUN = Gauge("pgrel_experiment_run", "Current run number of the active experiment")
EXPERIMENT_STAGE = Gauge("pgrel_experiment_stage", "1 for the current stage, 0 otherwise", ["stage"])
FAULT_INJECTED = Gauge("pgrel_fault_injected_timestamp_seconds", "Unix time of the latest fault injection")

ALL_STAGES = STAGES + ["rest"]


def set_stage(stage: str | None) -> None:
    for s in ALL_STAGES:
        EXPERIMENT_STAGE.labels(stage=s).set(1 if s == stage else 0)


set_stage(None)
