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
from ..i18n import pick

GRAFANA_URL = "http://127.0.0.1:13000"
PROMETHEUS_URL = "http://127.0.0.1:19090"


def _http_json(url: str, timeout: float = 2.0):
    with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 - fixed local URLs
        return json.loads(r.read().decode("utf-8"))


def _check(key: str, fn, lang: str) -> dict:
    try:
        ok, detail = fn(lang)
    except Exception as e:  # noqa: BLE001 - any failure means "down"
        ok, detail = False, str(e).strip().splitlines()[0][:200] if str(e).strip() else type(e).__name__
    return {"key": key, "ok": ok, "detail": detail}


def _kind(L):
    nodes = kubectl_json("get", "nodes", timeout=10)["items"]
    ready = sum(
        1 for n in nodes
        if any(c["type"] == "Ready" and c["status"] == "True" for c in n["status"]["conditions"])
    )
    return ready == len(nodes) and ready > 0, f"{ready}/{len(nodes)} node Ready"


OPERATORS = {"cnpg": ("cnpg-system", "cnpg-controller-manager"),
             "percona": ("percona-exp", "percona-postgresql-operator")}


def _operator(L):
    if active_target() == "manual":
        return True, pick(L, "yok (elle yönetim: StatefulSet + runbook)", "none (manual management: StatefulSet + runbook)")
    ns, name = OPERATORS[active_target() or "cnpg"]
    dep = kubectl_json("-n", ns, "get", "deployment", name, timeout=10)
    available = dep.get("status", {}).get("availableReplicas", 0) or 0
    image = dep["spec"]["template"]["spec"]["containers"][0]["image"].split("/")[-1]
    return available >= 1, pick(L, f"{image}, {available} kopya hazır", f"{image}, {available} replica(s) ready")


def _postgres(L):
    active = active_target()
    if active is None:
        return False, pick(L, "Hiçbir hedef 30432 kapısına bağlı değil", "No target is bound to port 30432")
    s = TARGETS[active]().status()
    return s.healthy, f"{active}: primary {s.primary}, {s.ready}/{s.desired} " + pick(L, "hazır", "ready") + f", {s.phase}"


def _prometheus(L):
    data = _http_json(f"{PROMETHEUS_URL}/api/v1/targets?state=active")
    targets = data["data"]["activeTargets"]
    up = sum(1 for t in targets if t["health"] == "up")
    return up > 0, pick(L, f"{up}/{len(targets)} hedef çekiliyor", f"{up}/{len(targets)} targets scraped")


def _prometheus_scrapes_api(L):
    data = _http_json(f"{PROMETHEUS_URL}/api/v1/targets?state=active")
    api = [t for t in data["data"]["activeTargets"] if t["labels"].get("job") == "pgrel-api"]
    if not api:
        return False, pick(L, "pgrel-api hedefi tanımlı değil", "pgrel-api target is not defined")
    t = api[0]
    return t["health"] == "up", pick(L, "Prometheus API'yi okuyor", "Prometheus is scraping the API") if t["health"] == "up" else (t.get("lastError") or t["health"])[:200]


def _grafana(L):
    data = _http_json(f"{GRAFANA_URL}/api/health")
    return data.get("database") == "ok", f"Grafana {data.get('version', '?')}"


def _chaos_mesh(L):
    dep = kubectl_json("-n", "chaos-mesh", "get", "deployment", "chaos-controller-manager", timeout=10)
    available = dep.get("status", {}).get("availableReplicas", 0) or 0
    image = dep["spec"]["template"]["spec"]["containers"][0]["image"].split("/")[-1]
    return available >= 1, pick(L, f"{image}, {available} kontrolcü hazır", f"{image}, {available} controller(s) ready")


def check_all(lang: str = "tr") -> list[dict]:
    return [
        _check("kind", _kind, lang),
        _check("operator", _operator, lang),
        _check("postgres", _postgres, lang),
        _check("prometheus", _prometheus, lang),
        _check("prometheus_api_scrape", _prometheus_scrapes_api, lang),
        _check("grafana", _grafana, lang),
        _check("chaos_mesh", _chaos_mesh, lang),
    ]
