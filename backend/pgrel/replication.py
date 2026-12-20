"""Checks that every standby really follows the current primary, and repairs the cluster if not.

"3/3 ready" is not enough: after a node freeze CNPG reported a healthy cluster while one standby had
stayed on the old timeline (results/dev-freeze-10min/NOTES.md, 2026-12-20; first seen 2026-12-07).
The same question is asked on every target: which standbys stream from the primary right now
(pg_stat_replication, state 'streaming')?
"""
import time
from pathlib import Path

from .kube import kubectl
from .lifecycle import instance_pods, primary_sql, recreate

STUCK_AFTER_S = 180   # healthy for this long without all standbys streaming = a stuck standby


def missing_standbys(target) -> list[str]:
    """Instances that are neither the primary nor streaming from it (empty = all is well)."""
    status = target.status()
    streaming = set(primary_sql(
        target, "SELECT DISTINCT application_name FROM pg_stat_replication WHERE state = 'streaming'").split())
    pods = [p["name"] for p in instance_pods(target) if not p["terminating"]]
    missing = [p for p in pods if p != status.primary and p not in streaming]
    if len(pods) < status.desired:
        missing.append(f"({status.desired - len(pods)} pod missing)")
    return missing


def wait_replicating(target, timeout: float, cancel=None) -> list[str]:
    """Waits until every standby streams; returns the ones still missing after `timeout`."""
    from .experiment import _wait
    deadline = time.perf_counter() + timeout
    while True:
        try:
            missing = missing_standbys(target)
            if not missing:
                return []
        except Exception as e:  # noqa: BLE001 - the primary may briefly not answer
            missing = [f"check failed: {str(e)[:120]}"]
        if time.perf_counter() > deadline:
            return missing
        _wait(cancel, 3)


def save_evidence(target, folder: Path) -> None:
    """PostgreSQL logs of every instance, kept before a repair deletes them."""
    folder.mkdir(parents=True, exist_ok=True)
    for pod in instance_pods(target):
        try:
            text = kubectl("-n", target.namespace, "logs", pod["name"], "-c", target.container, "--tail=3000")
        except Exception as e:  # noqa: BLE001
            text = f"unavailable: {e}"
        (folder / f"{pod['name']}.log").write_text(text, encoding="utf-8")


def ensure_replicating(target, cancel=None, log=print, evidence: Path | None = None,
                       healthy_timeout: float = 600) -> bool:
    """True if the cluster had to be rebuilt. A broken standby would change the next run (fewer
    candidates for a failover), so the whole cluster is created again from the deploy file."""
    from .experiment import wait_healthy
    try:
        wait_healthy(target, timeout=healthy_timeout, cancel=cancel)
        missing = wait_replicating(target, 90, cancel)
        if not missing:
            return False
        reason = f"not streaming from the primary: {', '.join(missing)}"
    except TimeoutError as e:
        reason = str(e)
    log(f"cluster is rebuilt ({reason})")
    if evidence is not None:
        try:
            save_evidence(target, evidence)
        except Exception as e:  # noqa: BLE001 - the repair matters more
            log(f"evidence not saved: {str(e)[:120]}")
    recreate(target, cancel=cancel, log=log)
    missing = wait_replicating(target, 120, cancel)
    if missing:
        raise RuntimeError(f"rebuilt cluster still not replicating: {missing}")
    return True
