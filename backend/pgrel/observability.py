"""Read-only queries to Prometheus (inside the kind cluster, exposed on the host)."""
import json
import urllib.parse
import urllib.request

PROMETHEUS_URL = "http://127.0.0.1:19090"


def query_range_max(expr: str, start: float, end: float, step: str = "1s") -> float | None:
    """Maximum value of `expr` between two unix times, or None if Prometheus is unreachable."""
    params = urllib.parse.urlencode({"query": expr, "start": start, "end": end, "step": step})
    try:
        with urllib.request.urlopen(f"{PROMETHEUS_URL}/api/v1/query_range?{params}", timeout=5) as r:  # noqa: S310
            data = json.loads(r.read().decode("utf-8"))
    except Exception:  # noqa: BLE001 - live monitoring is optional; measurement must not depend on it
        return None
    values = [float(v[1]) for series in data.get("data", {}).get("result", []) for v in series["values"]]
    return max(values) if values else None


def max_primaries(cluster: str, start: float, end: float) -> int | None:
    """How many instances reported themselves as primary at the same time (split-brain if > 1).

    Uses CNPG's cnpg_pg_replication_in_recovery (0 = primary). Prometheus scrapes every 2 s,
    so a split-brain shorter than that can be missed.
    """
    value = query_range_max(
        f'count(cnpg_pg_replication_in_recovery{{cluster="{cluster}"}} == 0)', start, end)
    return int(value) if value is not None else None
