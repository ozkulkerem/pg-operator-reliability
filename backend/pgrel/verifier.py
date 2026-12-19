"""Verifier: compares the writer's attempts with the final table and computes metrics."""
import psycopg

from .writer import TABLE, Attempt


def table_ids(conninfo: dict) -> set[int]:
    """Ids in the probe table. A missing table counts as empty (after a restore the table itself
    can be lost, e.g. when the WAL that created it was never archived)."""
    with psycopg.connect(**conninfo, autocommit=True, connect_timeout=5,
                         target_session_attrs="read-write") as c:
        exists = c.execute("SELECT to_regclass(%s) IS NOT NULL", (TABLE,)).fetchone()[0]
        if not exists:
            return set()
        return {r[0] for r in c.execute(f"SELECT id FROM {TABLE}")}


def table_exists(conninfo: dict) -> bool:
    with psycopg.connect(**conninfo, autocommit=True, connect_timeout=5,
                         target_session_attrs="read-write") as c:
        return c.execute("SELECT to_regclass(%s) IS NOT NULL", (TABLE,)).fetchone()[0]


def compute_metrics(attempts: list[Attempt], in_table: set[int], t0: float) -> dict:
    """t0: moment the fault was injected (perf_counter). All durations in seconds."""
    confirmed = {a.id: a for a in attempts if a.success}
    lost = sorted(i for i in confirmed if i not in in_table)
    ambiguous = [a for a in attempts if not a.success and a.id in in_table]

    before = [a for a in attempts if a.success and a.end <= t0]
    after = [a for a in attempts if a.start >= t0]
    first_error = next((a for a in after if not a.success), None)
    t1 = None
    if first_error is not None:
        t1_attempt = next((a for a in after if a.success and a.start > first_error.start), None)
        t1 = t1_attempt.end if t1_attempt else None
    failed_after = [a for a in after if not a.success]

    # Outage window: last successful write before the first error -> T1.
    # (After a graceful delete the old primary may keep accepting writes for a
    #  while, so the window starts at the real last success, not at T0.)
    if first_error is not None:
        earlier = [a for a in attempts if a.success and a.end <= first_error.start]
        last_success = earlier[-1].end if earlier else None
    else:
        last_success = before[-1].end if before else None

    # Longest time without any commit completing, from the last commit before T0 onwards.
    # Catches both failing writes and writes that hang (e.g. a frozen node never answers).
    commits = sorted(a.end for a in attempts if a.success)
    start = max((c for c in commits if c <= t0), default=None)
    tail = [c for c in commits if start is not None and c >= start]
    max_gap = max((b - a for a, b in zip(tail, tail[1:])), default=None)

    return {
        "attempt_count": len(attempts),
        "max_commit_gap_s": round(max_gap, 3) if max_gap is not None else None,
        "longest_attempt_s": round(max((a.end - a.start for a in attempts if a.end > t0), default=0.0), 3),
        "confirmed_writes": len(confirmed),
        "failed_writes": len(failed_after),
        "first_error_s": round(first_error.start - t0, 3) if first_error else None,
        "rto_write_s": round(t1 - t0, 3) if t1 is not None else (0.0 if first_error is None else None),
        "outage_window_s": (round(t1 - last_success, 3)
                            if t1 is not None and last_success is not None else None),
        "rpo_lost_count": len(lost),
        "rpo_lost_span_s": (round(confirmed[lost[-1]].end - confirmed[lost[0]].start, 3) if lost else 0.0),
        "lost_ids": lost[:50],
        "ambiguous_writes": len(ambiguous),
        "error_types": _error_types(failed_after),
    }


def split_brain_metrics(attempts: list[Attempt], in_table: set[int], t0: float,
                        primary_switched_s: float | None) -> dict:
    """Splits the lost confirmed writes at the moment the new primary took over.

    Lost writes confirmed *after* the switch were accepted by the old primary while a new
    primary already existed: a dual-primary (split-brain) write window. Lost writes confirmed
    *before* the switch were accepted while the replicas could not receive them.
    """
    lost = [a for a in attempts if a.success and a.id not in in_table]
    if primary_switched_s is None or not lost:
        return {"lost_before_switch": len(lost) if primary_switched_s is None else 0,
                "split_brain_writes": 0, "split_brain_window_s": 0.0}
    switch = t0 + primary_switched_s
    after = [a for a in lost if a.end > switch]
    return {
        "lost_before_switch": len(lost) - len(after),
        "split_brain_writes": len(after),
        "split_brain_window_s": round(max(a.end for a in after) - switch, 3) if after else 0.0,
    }


def _error_types(attempts: list[Attempt]) -> dict:
    counts: dict[str, int] = {}
    for a in attempts:
        kind = a.error.split(":")[0]
        counts[kind] = counts.get(kind, 0) + 1
    return counts
