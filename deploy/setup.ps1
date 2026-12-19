# Builds the whole environment from scratch:
#   kind cluster + CNPG operator + PostgreSQL cluster + Prometheus + Grafana + Python env + UI deps.
# Usage (from the repo root):  powershell -ExecutionPolicy Bypass -File deploy\setup.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Invoke-Checked([scriptblock]$block, [string]$what) {
    & $block
    if ($LASTEXITCODE -ne 0) { throw "failed: $what" }
}

# A terminal opened before kind was installed does not see the updated user PATH.
if (-not (Get-Command kind -ErrorAction SilentlyContinue)) {
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$env:Path;$userPath"
    if (-not (Get-Command kind -ErrorAction SilentlyContinue)) {
        throw "kind not found. Install kind v0.33.0 and add its folder to PATH (here: D:\Araclar\bin)."
    }
}

Write-Host "1/7 kind cluster (pgrel)"
$clusters = kind get clusters
if ($clusters -notcontains "pgrel") {
    Invoke-Checked { kind create cluster --config deploy\kind-config.yaml } "kind create cluster"
}
Invoke-Checked { kubectl config use-context kind-pgrel } "use-context"
Invoke-Checked { kubectl wait --for=condition=Ready nodes --all --timeout=180s } "nodes ready"

Write-Host "2/7 CloudNativePG operator (v1.30.2)"
Invoke-Checked { kubectl apply --server-side -f deploy\cnpg\operator-1.30.2.yaml } "cnpg operator"
# Keep the operator on the control-plane node, away from the PostgreSQL workers (node faults).
Invoke-Checked { kubectl -n cnpg-system patch deployment cnpg-controller-manager --patch-file deploy\cnpg\operator-placement.yaml } "operator placement"
Invoke-Checked { kubectl -n cnpg-system rollout status deployment/cnpg-controller-manager --timeout=300s } "operator rollout"

Write-Host "3/7 PostgreSQL cluster (1 primary + 2 standbys)"
Invoke-Checked { kubectl apply -f deploy\cnpg\cluster.yaml } "cluster"

Write-Host "4/7 Prometheus + Grafana"
Invoke-Checked { kubectl apply -f deploy\monitoring\prometheus.yaml } "prometheus"
kubectl -n monitoring create configmap grafana-dashboards --from-file=deploy\monitoring\dashboards --dry-run=client -o yaml | kubectl apply -f -
Invoke-Checked { kubectl apply -f deploy\monitoring\grafana.yaml } "grafana"
Invoke-Checked { kubectl -n monitoring rollout status deployment/prometheus --timeout=300s } "prometheus rollout"
Invoke-Checked { kubectl -n monitoring rollout status deployment/grafana --timeout=300s } "grafana rollout"

Write-Host "4b/7 Chaos Mesh v2.8.9 (Helm)"
if (-not (Get-Command helm -ErrorAction SilentlyContinue)) { throw "helm not found (install Helm v3 and add it to PATH; here: D:\Araclar\bin)" }
helm repo add chaos-mesh https://charts.chaos-mesh.org 2>$null
Invoke-Checked { helm repo update chaos-mesh } "helm repo update"
Invoke-Checked { helm upgrade --install chaos-mesh chaos-mesh/chaos-mesh -n chaos-mesh --create-namespace --version 2.8.9 -f deploy\chaos-mesh\values.yaml --wait --timeout 10m } "chaos mesh"

Write-Host "4c/7 Percona Operator for PostgreSQL v3.1.1 (operator only)"
# The Percona cluster is created the first time it is activated:  python -m pgrel.switch percona
# (only one PostgreSQL cluster runs at a time; it owns NodePort 30432).
kubectl create namespace percona-exp --dry-run=client -o yaml | kubectl apply -f -
Invoke-Checked { kubectl apply --server-side -f deploy\percona\bundle-3.1.1.yaml -n percona-exp } "percona operator"
Invoke-Checked { kubectl -n percona-exp patch deployment percona-postgresql-operator --patch-file deploy\percona\operator-placement.yaml } "percona operator placement"
Invoke-Checked { kubectl -n percona-exp rollout status deployment/percona-postgresql-operator --timeout=300s } "percona operator rollout"

Write-Host "4d/7 Backup stack: cert-manager, RustFS, Barman Cloud Plugin, credentials"
Invoke-Checked { powershell -ExecutionPolicy Bypass -File deploy\backup\setup-backup.ps1 } "backup stack"

# The manual target (no operator) is created on first use:  python -m pgrel.switch manual

Write-Host "5/7 waiting for the PostgreSQL cluster"
Invoke-Checked { kubectl -n cnpg-exp wait cluster/pg-exp --for=condition=Ready --timeout=900s } "cluster ready"

Write-Host "6/7 Python environment (.venv)"
if (-not (Test-Path .venv)) { py -3.11 -m venv .venv }
Invoke-Checked { .\.venv\Scripts\python -m pip install -q -r backend\requirements.txt } "pip install"

Write-Host "7/7 UI dependencies (frontend)"
Push-Location frontend
Invoke-Checked { npm install --no-fund --no-audit } "npm install"
Pop-Location

kubectl -n cnpg-exp get pods -o wide -L cnpg.io/instanceRole
Write-Host ""
Write-Host "Ready. Start the API and the UI:"
Write-Host "  powershell -File deploy\start.ps1"
Write-Host "Grafana: http://127.0.0.1:13000   Prometheus: http://127.0.0.1:19090"
