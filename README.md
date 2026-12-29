# pg-operator-reliability

**English** · [Türkçe](README.tr.md)

Experiment testbed for an MSc thesis on the reliability of **PostgreSQL Kubernetes operators**. It compares CloudNativePG, Percona Operator for PostgreSQL and manual management (StatefulSet + runbook, no operator) during failover, backup and restore, and minor version upgrades, and measures downtime (**RTO**) and data loss (**RPO**) from the application's point of view. Experiments are started from a web panel and followed stage by stage; Grafana panels are embedded in the page.

> Thesis (Turkish): *PostgreSQL Kubernetes Operatörleri ile Otomatik Yedekleme, Yük Devretme ve Sürüm Yükseltme İşlemlerinin Güvenilirlik Analizi* (Sakarya University, Computer Engineering MSc).

## Versions under test
| Component | Version |
|---|---|
| CloudNativePG | 1.30.2 (backups: Barman Cloud plugin 0.16.0) |
| Percona Operator for PostgreSQL | 3.1.1 (Patroni 4.1.5, pgBackRest) |
| PostgreSQL | 18.7 |
| Kubernetes | kind 0.33.0 (Kubernetes 1.37.0), 3 instances per cluster, asynchronous replication unless stated |
| Fault injection | Chaos Mesh, `kubectl delete pod`, `docker pause` on the kind node |

## Status
- **Main campaign `campaign-02` is complete:** 40 scenarios × 10 runs (2026-12-20 → 2026-12-21). Raw data: [`results/campaign-02/`](results/campaign-02/); data audit: [`docs/campaign-02-audit.md`](docs/campaign-02-audit.md); thesis tables and figures generated from the raw data: [`docs/thesis/campaign-02/`](docs/thesis/campaign-02/).
- **CloudNativePG finding:** after freezing the primary's node, the non-promoted replica stays connected to the frozen former primary and diverges onto the old timeline when the node thaws, while the operator reports the cluster as healthy (10/10 runs). Write-up with a verification experiment: [`docs/cnpg-stuck-standby.en.md`](docs/cnpg-stuck-standby.en.md). Upstream issue: [cloudnative-pg/cloudnative-pg#12286](https://github.com/cloudnative-pg/cloudnative-pg/issues/12286).

## Architecture
```
Browser ─► frontend/ (Next.js, :3000) ── REST + SSE ──► backend/ (FastAPI, :8000) ──► pgrel experiment engine
                │ iframe                                    │ /metrics                    │
                ▼                                           ▼                             ▼
         Grafana (:13000) ◄── Prometheus (:19090) ◄── API + CNPG metrics          kind cluster "pgrel"
                                                                                  PostgreSQL :15432 (NodePort)
```
The panel does not measure anything itself; it calls the experiment engine. Every number in the thesis comes from the files under `results/`.

**How a run is measured:** a writer inserts one row every 50 ms through the cluster's read-write Service and records every attempt (time, success, error). After the fault, the engine follows the cluster until it is healthy again. At the end a verifier checks that every acknowledged write is present in the new primary (RPO). Downtime is the longest gap between successful writes.

## Requirements (Windows)
Docker Desktop, `kind` v0.33.0, `kubectl`, Helm v3 (for Chaos Mesh), Python 3.11, Node.js ≥ 20.9.

## Setup and running
```powershell
powershell -ExecutionPolicy Bypass -File deploy\setup.ps1   # cluster + CNPG + PostgreSQL + Prometheus + Grafana + Chaos Mesh + dependencies
powershell -File deploy\start.ps1                           # API and panel (two windows)
```
| Address | What |
|---|---|
| http://127.0.0.1:3000 | Experiment panel |
| http://127.0.0.1:8000/docs | API docs |
| http://127.0.0.1:13000 | Grafana (anonymous viewing; admin/admin for editing, local only) |
| http://127.0.0.1:19090 | Prometheus |

Switching the target (only one PostgreSQL cluster runs at a time; the other is stopped and its data kept), from `backend/` or from the panel:
```powershell
..\.venv\Scripts\python -m pgrel.switch percona   # or: cnpg | manual | status
```

Running an experiment from the command line (no panel), from `backend/`:
```powershell
..\.venv\Scripts\python -m pgrel.cli --target cnpg --fault primary-pod-kill --repetitions 3 --group example-01
```

Teardown: `powershell -File deploy\teardown.ps1` (result files are not touched).

All credentials in `deploy/` (Grafana admin/admin, object-store keys) are test values for the local kind cluster only.

## Result files
`results/<group>/<date-time>/`:
- `config.json` (settings, versions, operator settings), `summary.csv`, `SUMMARY.md` (table + automatic first interpretation)
- `events.jsonl` (live event log of panel-started experiments), `status.json`, `comments.json` (user notes)
- `run-NN/attempts.csv` (every write attempt; time relative to the fault, T0), `run-NN/events.csv` (cluster state timeline), `run-NN/summary.json`, `run-NN/operator.log`

If a metric definition changes, recompute from the raw CSVs: `python -m pgrel.recompute ../results/<group>/<date-time>`

## Repository layout
```
backend/   pgrel/ (writer, verifier, targets/{cnpg,percona,manual}, faults, scenarios, experiment, campaign, summary, stats, cli, api/)
frontend/  Next.js panel
deploy/    kind config, setup/start/teardown scripts, cnpg/, percona/, manual/, backup/, chaos-mesh/, monitoring/
results/   raw data and summaries
docs/      plans, campaign notes, audits, example reports
```

## Language
Code identifiers are English. The panel is in English by default; the EN | TR switch in the top bar changes it to Turkish (the choice is kept in the browser). The result summaries (`SUMMARY.md`) and most of the working notes under `docs/` and `results/*/NOTES.md` are in Turkish, because they were written for a Turkish thesis. English documents: this README and [`docs/cnpg-stuck-standby.en.md`](docs/cnpg-stuck-standby.en.md).

## License
[MIT](LICENSE)
