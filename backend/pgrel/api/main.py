"""HTTP API for the experiment UI.

Run (from backend/):  ..\\.venv\\Scripts\\python -m uvicorn pgrel.api.main:app --host 0.0.0.0 --port 8000
(0.0.0.0 so that Prometheus inside the kind cluster can scrape /metrics via host.docker.internal.)
"""
import asyncio
import csv
import json
import re
from collections import Counter
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, Field

from ..experiment import FAULTS, TARGETS, ExperimentConfig
from ..interpretation import interpret
from ..i18n import translate
from ..paths import RESULTS_DIR
from ..summary import medians
from .components import check_all
from ..campaign import campaign_running, runs_done
from ..scenarios import CAMPAIGN, GROUPS, REPETITIONS, groups_of
from ..report import METRICS as REPORT_METRICS
from ..stats import describe
from ..thesis import ordered, variant
from ..switch import activate, active_target
import threading
from .runner import TICK_S, experiment_dir, experiment_id, manager

Lang = Literal["en", "tr"]

GRAFANA_URL = "http://127.0.0.1:13000"
PROMETHEUS_URL = "http://127.0.0.1:19090"
GRAFANA_DASHBOARD_UID = "pgrel-experiment"
ID_PATTERN = re.compile(r"^[a-z0-9-]+--\d{8}-\d{6}$")
FILE_PATTERN = re.compile(r"^(summary\.csv|SUMMARY\.md|config\.json|run-\d{2}/(attempts\.csv|events\.csv|operator\.log))$")

app = FastAPI(title="pgrel experiment API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/metrics", include_in_schema=False)
def prometheus_metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---------------------------------------------------------------- helpers
def _read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _checked_dir(exp_id: str) -> Path:
    if not ID_PATTERN.match(exp_id):
        raise HTTPException(400, "invalid experiment id")
    d = experiment_dir(exp_id)
    if not d.is_dir():
        raise HTTPException(404, "experiment not found")
    return d


def _runs(d: Path) -> list[dict]:
    return [r for r in (_read_json(p / "summary.json") for p in sorted(d.glob("run-*"))) if r]


def _status(exp_id: str, d: Path) -> str:
    live = manager.get(exp_id)
    if live is not None:
        return live.status
    saved = _read_json(d / "status.json")
    if saved:
        return saved["status"]
    meta = _read_json(d / "config.json", {})
    planned = meta.get("config", {}).get("repetitions")
    return "done" if planned and len(_runs(d)) >= planned else "incomplete"


# ---------------------------------------------------------------- endpoints
@app.get("/api/health")
def health():
    return {"ok": True}


# Target switching runs in the background (it takes ~30-60 s).
_switch = {"running": False, "target": None, "log": [], "error": None}
_switch_lock = threading.Lock()


def _do_switch(name: str) -> None:
    try:
        activate(name, log=lambda m: _switch["log"].append(m))
    except Exception as e:  # noqa: BLE001
        _switch["error"] = str(e)[:300]
    finally:
        _switch["running"] = False


@app.post("/api/targets/{name}/activate", status_code=202)
def activate_target(name: str):
    if name not in TARGETS:
        raise HTTPException(404, "unknown target")
    if campaign_running():
        raise HTTPException(409, "A campaign is running")
    with _switch_lock:
        if manager.busy():
            raise HTTPException(409, "An experiment is running")
        if _switch["running"]:
            raise HTTPException(409, "A target switch is already running")
        _switch.update(running=True, target=name, log=[], error=None)
        threading.Thread(target=_do_switch, args=(name,), daemon=True).start()
    return {"ok": True}


@app.get("/api/cluster")
def cluster():
    active = active_target()
    target = TARGETS[active or "cnpg"]()
    try:
        status = target.status().to_dict()
        settings = target.settings()
        versions = target.versions()
        error = None
    except Exception as e:  # noqa: BLE001
        status, settings, versions, error = None, None, None, str(e)[:300]
    return {
        "target": target.name, "active_target": active, "available_targets": list(TARGETS),
        "switch": dict(_switch),
        "cluster": target.cluster, "namespace": target.namespace,
        "status": status, "settings": settings, "versions": versions, "error": error,
        "busy": manager.busy(), "campaign_running": campaign_running(), "active_experiment": manager.current.id if manager.busy() else None,
        "links": {"grafana": GRAFANA_URL, "prometheus": PROMETHEUS_URL,
                  "dashboard_uid": GRAFANA_DASHBOARD_UID},
    }


@app.get("/api/components")
def components(lang: Lang = "tr"):
    """Up/down state of every layer, for the guide page."""
    return {"api": {"ok": True, "busy": manager.busy()}, "components": check_all(lang)}


@app.get("/api/campaign")
def campaign(lang: Lang = "tr"):
    """The scenarios of the main campaign with their explanations and progress (overview page)."""
    root = RESULTS_DIR / CAMPAIGN
    entries = (_read_json(root / "progress.json", {}) or {}).get("scenarios", {})
    groups = []
    for g in GROUPS:
        rows = []
        for s in g.scenarios:
            e = entries.get(s.key, {})
            folder = e.get("experiment_dir")
            rows.append({"key": s.key, "label": translate(s.label, lang), "target": s.target, "fault": s.fault, "extra": s.extra,
                         "est_min": s.est_min, "status": e.get("status", "waiting"),
                         "runs_done": runs_done(root / folder) if folder else 0,
                         "errors": len(e.get("errors", [])),
                         "experiment_id": experiment_id(CAMPAIGN, folder) if folder else None})
        groups.append({"key": g.key, "title": translate(g.title, lang), "what": translate(g.what, lang),
                       "why": translate(g.why, lang), "scenarios": rows})
    return {"name": CAMPAIGN, "repetitions": REPETITIONS, "running": campaign_running() == CAMPAIGN, "groups": groups}


@app.get("/api/comparison")
def comparison(campaign: str = CAMPAIGN, lang: Lang = "tr"):
    """Comparison page: every group of a finished (or running) campaign, its scenarios side by side,
    the statistics of each metric (same as docs/<campaign>.md) and every run's value for the dot plots."""
    campaigns = sorted(p.name for p in RESULTS_DIR.glob("campaign-*") if (p / "progress.json").exists())
    if campaign not in campaigns:
        raise HTTPException(404, "campaign not found")
    entries = (_read_json(RESULTS_DIR / campaign / "progress.json", {}) or {}).get("scenarios", {})
    groups = []
    for g in groups_of(campaign):
        scenarios = []
        for s in ordered(g.scenarios):
            folder = entries.get(s.key, {}).get("experiment_dir")
            if not folder:
                continue
            runs = _runs(RESULTS_DIR / campaign / folder)
            stats, values = {}, {}
            for m in g.metrics:
                kind = REPORT_METRICS[m][1]
                vs = [r.get(m) for r in runs]
                if kind == "yes":
                    known = [v for v in vs if v is not None]
                    stats[m] = {"count": sum(map(bool, known)), "n": len(known)} if known else None
                elif kind == "text":
                    stats[m] = dict(Counter(v for v in vs if v is not None)) or None
                else:
                    stats[m] = describe(vs)
                    values[m] = vs
            scenarios.append({"key": s.key, "label": translate(variant(s), lang), "target": s.target,
                              "experiment_id": experiment_id(campaign, folder),
                              "runs": [r.get("run") for r in runs], "stats": stats, "values": values})
        if scenarios:
            groups.append({"key": g.key, "title": translate(g.title, lang), "what": translate(g.what, lang),
                           "why": translate(g.why, lang),
                           "metrics": g.metrics, "scenarios": scenarios})
    metrics = {k: {"label": translate(v[0], lang), "kind": v[1], "help": translate(v[2], lang)}
               for k, v in REPORT_METRICS.items()}
    return {"name": campaign, "campaigns": campaigns, "metrics": metrics, "groups": groups}


@app.get("/api/options")
def options():
    return {"targets": list(TARGETS), "faults": list(FAULTS), "defaults": asdict(ExperimentConfig())}


class StartRequest(BaseModel):
    target: Literal["cnpg", "percona", "manual"] = "cnpg"
    fault: Literal["primary-pod-kill", "primary-pod-delete-graceful", "chaos-pod-kill",
                   "chaos-partition-peers", "chaos-partition-full", "node-freeze",
                   "minor-upgrade", "minor-upgrade-switchover",
                   "backup-under-load", "restore-latest", "restore-latest-crash",
                   "restore-pitr"] = "primary-pod-kill"
    repetitions: int = Field(3, ge=1, le=20)
    interval_s: float = Field(0.05, ge=0.01, le=1)
    warmup_s: float = Field(10, ge=3, le=900)
    warmup_max_s: float | None = Field(None, ge=3, le=900)  # set = random warm-up per run
    post_fault_s: float = Field(5, ge=1, le=60)
    rest_s: float = Field(20, ge=5, le=300)
    fault_duration_s: float = Field(60, ge=10, le=600)
    smart_shutdown_timeout_s: int | None = Field(None, ge=0, le=1800)
    sync_replicas: int | None = Field(None, ge=0, le=2)
    client_timeout_s: float | None = Field(None, ge=0.5, le=60)
    dataset_mb: int = Field(200, ge=1, le=2000)          # backup operations: data loaded at reset
    pitr_after_s: float = Field(20, ge=5, le=300)       # restore-pitr: writes after the target
    immediate_checkpoint: bool = False                  # backups: immediate initial checkpoint
    detection_s: float = Field(30, ge=0, le=3600)       # manual target: failed writes before the alarm
    reaction_s: float = Field(30, ge=0, le=3600)        # manual target: alarm -> person starts


@app.post("/api/experiments", status_code=201)
def start(req: StartRequest):
    if campaign_running():
        raise HTTPException(409, "A campaign is running")
    if _switch["running"]:
        raise HTTPException(409, "A target switch is running")
    active = active_target()
    if req.target != active:
        raise HTTPException(409, f"Target '{req.target}' is not active (active: {active}). Activate it first.")
    if req.target != "cnpg" and req.smart_shutdown_timeout_s is not None:
        raise HTTPException(422, "smartShutdownTimeout is a CNPG setting")
    if req.fault == "minor-upgrade-switchover" and req.target == "percona":
        raise HTTPException(422, "Percona always switches over; use minor-upgrade")
    if req.fault.startswith(("minor-upgrade", "backup-", "restore-")):
        if req.smart_shutdown_timeout_s is not None or req.sync_replicas is not None:
            raise HTTPException(422, "This operation rebuilds the cluster before every run: "
                                     "smartShutdownTimeout / synchronous are not supported")
    if req.warmup_max_s is not None and req.warmup_max_s < req.warmup_s:
        raise HTTPException(422, "warmup_max_s must not be smaller than warmup_s")
    cfg = ExperimentConfig(**req.model_dump(), group="ui")
    try:
        session = manager.start(cfg)
    except RuntimeError as e:
        raise HTTPException(409, str(e)) from e
    return {"id": session.id}


@app.get("/api/experiments")
def list_experiments():
    items = []
    if RESULTS_DIR.is_dir():
        for group in RESULTS_DIR.iterdir():
            if not group.is_dir():
                continue
            for d in group.iterdir():
                meta = _read_json(d / "config.json")
                if not d.is_dir() or meta is None:
                    continue
                exp_id = experiment_id(group.name, d.name)
                runs = _runs(d)
                m = medians(runs)
                items.append({
                    "id": exp_id, "group": group.name, "started_at": meta.get("started_at"),
                    "target": meta["config"]["target"], "fault": meta["config"]["fault"],
                    "repetitions": meta["config"]["repetitions"], "runs_done": len(runs),
                    "status": _status(exp_id, d),
                    "median_rto_write_s": m["rto_write_s"]["median"] if m["rto_write_s"] else None,
                    "median_outage_window_s": (m["outage_window_s"]["median"]
                                               if m["outage_window_s"] else None),
                    "lost_writes": sum(r.get("rpo_lost_count") or 0 for r in runs),
                })
    items.sort(key=lambda x: x["started_at"] or "", reverse=True)
    return items


@app.get("/api/experiments/{exp_id}")
def get_experiment(exp_id: str, lang: Lang = "tr"):
    live = manager.get(exp_id)
    d = experiment_dir(exp_id) if live else _checked_dir(exp_id)
    meta = _read_json(d / "config.json") or {"config": asdict(live.cfg) if live else {}}
    runs = _runs(d)
    return {
        "id": exp_id,
        "status": _status(exp_id, d) if d.is_dir() else "running",
        "error": (live.error if live else (_read_json(d / "status.json", {}) or {}).get("error")),
        "meta": meta,
        "runs": runs,
        "medians": medians(runs),
        "interpretation": interpret(runs, meta, lang) if runs else [],
        "comments": _read_json(d / "comments.json", {"text": "", "updated_at": None}),
        "live": live is not None and live.status == "running",
    }


@app.get("/api/experiments/{exp_id}/events")
def saved_events(exp_id: str):
    """Event log of a finished experiment (the live one is served by /stream)."""
    live = manager.get(exp_id)
    if live is not None:
        return live.events
    d = _checked_dir(exp_id)
    path = d / "events.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


@app.get("/api/experiments/{exp_id}/stream")
async def stream(exp_id: str, after: int = 0, last_event_id: str | None = Header(None)):
    # EventSource sends Last-Event-ID when it reconnects: resume from there, not from `after`.
    if last_event_id and last_event_id.isdigit():
        after = max(after, int(last_event_id))
    session = manager.get(exp_id)
    if session is None:
        raise HTTPException(404, "experiment is not running in this API process")

    async def gen():
        seen = after
        while True:
            events = await asyncio.to_thread(session.wait_events, seen, 10)
            if not events:
                yield ": keep-alive\n\n"
            for e in events:
                seen = e["seq"]
                yield f"id: {e['seq']}\nevent: {e['kind']}\ndata: {json.dumps(e, ensure_ascii=False)}\n\n"
            if session.status != "running" and seen >= len(session.events):
                break

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.post("/api/experiments/{exp_id}/cancel")
def cancel(exp_id: str):
    session = manager.get(exp_id)
    if session is None or session.status != "running":
        raise HTTPException(409, "experiment is not running")
    session.cancel.set()
    return {"ok": True}


class Comment(BaseModel):
    text: str = Field("", max_length=20000)


@app.get("/api/experiments/{exp_id}/comments")
def get_comments(exp_id: str):
    return _read_json(_checked_dir(exp_id) / "comments.json", {"text": "", "updated_at": None})


@app.put("/api/experiments/{exp_id}/comments")
def put_comments(exp_id: str, body: Comment):
    d = _checked_dir(exp_id)
    data = {"text": body.text, "updated_at": datetime.now().astimezone().isoformat(timespec="seconds")}
    (d / "comments.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


@app.get("/api/experiments/{exp_id}/runs/{run}/timeline")
def run_timeline(exp_id: str, run: int):
    """Writes per 0.25 s bucket (time relative to T0) and the cluster events of one run."""
    d = _checked_dir(exp_id)
    run_dir = d / f"run-{run:02d}"
    if not (run_dir / "attempts.csv").exists():
        raise HTTPException(404, "run not found")
    buckets: dict[int, dict] = {}
    with open(run_dir / "attempts.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            end = float(r["end_s"])
            i = int(end // TICK_S)
            b = buckets.setdefault(i, {"t_s": round(i * TICK_S, 2), "ok": 0, "fail": 0, "max_latency_ms": 0.0})
            b["ok" if r["success"] == "1" else "fail"] += 1
            b["max_latency_ms"] = max(b["max_latency_ms"], round((end - float(r["start_s"])) * 1000, 1))
    with open(run_dir / "events.csv", encoding="utf-8") as f:
        events = list(csv.DictReader(f))
    return {"ticks": [buckets[k] for k in sorted(buckets)], "events": events,
            "summary": _read_json(run_dir / "summary.json")}


@app.get("/api/experiments/{exp_id}/download")
def download(exp_id: str, file: str = "summary.csv"):
    d = _checked_dir(exp_id)
    if not FILE_PATTERN.match(file):
        raise HTTPException(400, "file not allowed")
    path = d / file
    if not path.exists():
        raise HTTPException(404, "file not found")
    return FileResponse(path, filename=f"{exp_id}-{file.replace('/', '-')}")
