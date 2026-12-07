# Rebuilds a broken CNPG standby from the primary: deletes the instance's PVC and pod; the
# operator then recreates the instance (seen 2026-12-07: same name, via a "-join" job) and
# clones it from the primary.
# Use it when a standby cannot follow the primary any more, e.g. it keeps restarting with
#   "requested timeline N is not a child of this server's history".
# The standby's local data is deleted (it cannot be recovered); the primary is never touched.
#
# Usage (from the repo root):
#   powershell -File deploy\rebuild-replica.ps1                      # list instances, rebuild nothing
#   powershell -File deploy\rebuild-replica.ps1 -Instance pg-exp-3   # asks for confirmation
#   powershell -File deploy\rebuild-replica.ps1 -Instance pg-exp-3 -Yes
# CNPG only (namespace cnpg-exp, cluster pg-exp).
param(
    [string]$Instance = "",
    [switch]$Yes,
    [int]$TimeoutSeconds = 600
)
$ErrorActionPreference = "Stop"
$ns = "cnpg-exp"
$cluster = "pg-exp"

function Get-Cluster { kubectl -n $ns get cluster $cluster -o json | ConvertFrom-Json }

$c = Get-Cluster
$primary = $c.status.currentPrimary
Write-Host "Primary: $primary   Ready: $($c.status.readyInstances)/$($c.spec.instances)   Phase: $($c.status.phase)"
kubectl -n $ns get pods -l "cnpg.io/cluster=$cluster" -o wide

if (-not $Instance) {
    Write-Host "`nNo -Instance given: nothing rebuilt. Example: powershell -File deploy\rebuild-replica.ps1 -Instance pg-exp-3"
    exit 0
}
if ($Instance -eq $primary) {
    Write-Host "Refusing: $Instance is the current primary." -ForegroundColor Red
    exit 1
}
$pvc = kubectl -n $ns get pvc $Instance --ignore-not-found -o name
if (-not $pvc) {
    Write-Host "No PVC named $Instance in $ns." -ForegroundColor Red
    exit 1
}
if (-not $Yes) {
    $answer = Read-Host "Delete the PVC and pod of $Instance (its data is lost; the primary is not touched)? Type yes"
    if ($answer -ne "yes") { Write-Host "Cancelled."; exit 0 }
}

kubectl -n $ns delete pvc $Instance --wait=false
kubectl -n $ns delete pod $Instance --wait=false --ignore-not-found

Write-Host "Waiting for the operator to create and clone a new standby (up to $TimeoutSeconds s)..."
$deadline = (Get-Date).AddSeconds($TimeoutSeconds)
Start-Sleep -Seconds 10
while ((Get-Date) -lt $deadline) {
    $c = Get-Cluster
    $ready = $c.status.readyInstances
    Write-Host ("  {0:HH:mm:ss}  ready {1}/{2}  {3}" -f (Get-Date), $ready, $c.spec.instances, $c.status.phase)
    if ($ready -eq $c.spec.instances -and $c.status.phase -eq "Cluster in healthy state") {
        kubectl -n $ns get pods -l "cnpg.io/cluster=$cluster" -o wide
        Write-Host "Done." -ForegroundColor Green
        exit 0
    }
    Start-Sleep -Seconds 5
}
Write-Host "Timed out; check: kubectl -n $ns get pods; kubectl -n $ns describe cluster $cluster" -ForegroundColor Yellow
exit 1
