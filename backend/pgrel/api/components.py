"""Health checks for every layer of the setup, shown on the UI's guide page.

Layers (bottom to top): kind cluster -> CNPG operator -> PostgreSQL cluster ->
Prometheus (and whether it can scrape this API) -> Grafana. The API itself is
implicitly "up" when this endpoint answers.
"""
import json
import urllib.request

from ..kube import kubectl_json
from ..experiment import TARGETS
from ..switch import active_target

GRAFANA_URL = "http://127.0.0.1:13000"
PROMETHEUS_URL = "http://127.0.0.1:19090"


def _http_json(url: str, timeout: float = 2.0):
    with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 - fixed local URLs
        return json.loads(r.read().decode("utf-8"))


def _check(key: str, fn) -> dict:
    try:
        ok, detail = fn()
    except Exception as e:  # noqa: BLE001 - any failure means "down"
        ok, detail = False, str(e).strip().splitlines()[0][:200] if str(e).strip() else type(e).__name__
    return {"key": key, "ok": ok, "detail": detail}


def _kind():
    nodes = kubectl_json("get", "nodes", timeout=10)["items"]
    ready = sum(
        1 for n in nodes
        if any(c["type"] == "Ready" and c["status"] == "True" for c in n["status"]["conditions"])
    )
    return ready == len(nodes) and ready > 0, f"{ready}/{len(nodes)} node Ready"


OPERATORS = {"cnpg": ("cnpg-system", "cnpg-controller-manager"),
             "percona": ("percona-exp", "percona-postgresql-operator")}


def _operator():
    if active_target() == "manual":
        return True, "yok (elle yönetim: StatefulSet + runbook)"
    ns, name = OPERATORS[active_target() or "cnpg"]
    dep = kubectl_json("-n", ns, "get", "deployment", name, timeout=10)
    available = dep.get("status", {}).get("availableReplicas", 0) or 0
    image = dep["spec"]["template"]["spec"]["containers"][0]["image"].split("/")[-1]
    return available >= 1, f"{image}, {available} kopya hazır"


def _postgres():
    active = active_target()
    if active is None:
        return False, "Hiçbir hedef 30432 kapısına bağlı değil"
    s = TARGETS[active]().status()
    return s.healthy, f"{active}: primary {s.primary}, {s.ready}/{s.desired} hazır, {s.phase}"


def _prometheus():
    data = _http_json(f"{PROMETHEUS_URL}/api/v1/targets?state=active")
    targets = data["data"]["activeTargets"]
    up = sum(1 for t in targets if t["health"] == "up")
    return up > 0, f"{up}/{len(targets)} hedef çekiliyor"


def _prometheus_scrapes_api():
    data = _http_json(f"{PROMETHEUS_URL}/api/v1/targets?state=active")
    api = [t for t in data["data"]["activeTargets"] if t["labels"].get("job") == "pgrel-api"]
    if not api:
        return False, "pgrel-api hedefi tanımlı değil"
    t = api[0]
    return t["health"] == "up", "Prometheus API'yi okuyor" if t["health"] == "up" else (t.get("lastError") or t["health"])[:200]


def _grafana():
    data = _http_json(f"{GRAFANA_URL}/api/health")
    return data.get("database") == "ok", f"Grafana {data.get('version', '?')}"


def _chaos_mesh():
    dep = kubectl_json("-n", "chaos-mesh", "get", "deployment", "chaos-controller-manager", timeout=10)
    available = dep.get("status", {}).get("availableReplicas", 0) or 0
    image = dep["spec"]["template"]["spec"]["containers"][0]["image"].split("/")[-1]
    return available >= 1, f"{image}, {available} kontrolcü hazır"


def check_all() -> list[dict]:
    return [
        _check("kind", _kind),
        _check("operator", _operator),
        _check("postgres", _postgres),
        _check("prometheus", _prometheus),
        _check("prometheus_api_scrape", _prometheus_scrapes_api),
        _check("grafana", _grafana),
        _check("chaos_mesh", _chaos_mesh),
    ]
