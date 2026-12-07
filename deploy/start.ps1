# Starts the experiment API (port 8000) and the UI (port 3000) in two new windows.
# Usage (from the repo root):  powershell -File deploy\start.ps1
# The API listens on 0.0.0.0 so that Prometheus inside the kind cluster can scrape
# http://host.docker.internal:8000/metrics.
$root = Split-Path -Parent $PSScriptRoot

Start-Process powershell -WorkingDirectory "$root\backend" -ArgumentList @(
    "-NoExit", "-Command",
    "..\.venv\Scripts\python -m uvicorn pgrel.api.main:app --host 0.0.0.0 --port 8000"
)
Start-Process powershell -WorkingDirectory "$root\frontend" -ArgumentList @(
    "-NoExit", "-Command",
    "npx next dev --hostname 127.0.0.1 --port 3000"
)
Write-Host "API: http://127.0.0.1:8000/docs   UI: http://127.0.0.1:3000   Grafana: http://127.0.0.1:13000"
