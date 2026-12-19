# Backup stack for Example 5 (backup / restore), called by deploy\setup.ps1 after both operators:
#   cert-manager v1.21.3 -> RustFS object store (HTTPS, local CA) + buckets
#   -> Barman Cloud Plugin v0.16.0 (CNPG) -> credentials and CA for both PostgreSQL namespaces.
# Everything runs on the control-plane node, away from the PostgreSQL workers (node faults).
# Note: with cert-manager installed the Percona operator issues its cluster certificates through
# it ("certManagementPolicy is auto"); experiments are run in this environment.
# Usage (from the repo root):  powershell -ExecutionPolicy Bypass -File deploy\backup\setup-backup.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root

function Invoke-Checked([scriptblock]$block, [string]$what) {
    & $block
    if ($LASTEXITCODE -ne 0) { throw "failed: $what" }
}
$placement = "deploy\cnpg\operator-placement.yaml"

Write-Host "  cert-manager v1.21.3"
Invoke-Checked { kubectl apply -f deploy\backup\cert-manager-v1.21.3.yaml } "cert-manager"
foreach ($d in "cert-manager", "cert-manager-cainjector", "cert-manager-webhook") {
    Invoke-Checked { kubectl -n cert-manager patch deployment $d --patch-file $placement } "placement $d"
}
Invoke-Checked { kubectl -n cert-manager rollout status deployment --timeout=300s } "cert-manager ready"

Write-Host "  RustFS object store"
# The webhook may need a few seconds after rollout before it accepts Certificates.
$ok = $false
for ($i = 0; $i -lt 12 -and -not $ok; $i++) {
    kubectl apply -f deploy\backup\rustfs.yaml
    if ($LASTEXITCODE -eq 0) { $ok = $true } else { Start-Sleep 10 }
}
if (-not $ok) { throw "failed: rustfs.yaml" }
Invoke-Checked { kubectl -n backup-store wait --for=condition=Ready certificate/rustfs-tls --timeout=180s } "rustfs certificate"
Invoke-Checked { kubectl -n backup-store rollout status deployment/rustfs --timeout=300s } "rustfs ready"
Invoke-Checked { kubectl -n backup-store wait --for=condition=complete job/create-buckets --timeout=300s } "buckets"

Write-Host "  Barman Cloud Plugin v0.16.0 (CNPG)"
Invoke-Checked { kubectl apply -f deploy\backup\plugin-barman-cloud-v0.16.0.yaml } "plugin"
Invoke-Checked { kubectl -n cnpg-system patch deployment barman-cloud --patch-file $placement } "plugin placement"
Invoke-Checked { kubectl -n cnpg-system rollout status deployment/barman-cloud --timeout=300s } "plugin ready"

Write-Host "  credentials and CA for the PostgreSQL namespaces"
$tmp = Join-Path $env:TEMP "pgrel-backup"
New-Item -ItemType Directory -Force $tmp | Out-Null
function Get-SecretValue([string]$ns, [string]$name, [string]$key) {
    $b64 = kubectl -n $ns get secret $name -o "jsonpath={.data.$($key.Replace('.', '\.'))}"
    if ($LASTEXITCODE -ne 0 -or -not $b64) { throw "failed: secret $ns/$name $key" }
    return [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($b64))
}
$caFile = Join-Path $tmp "ca.crt"
[IO.File]::WriteAllText($caFile, (Get-SecretValue "backup-store" "rustfs-tls" "ca.crt"))
$key = Get-SecretValue "backup-store" "rustfs-credentials" "ACCESS_KEY_ID"
$secret = Get-SecretValue "backup-store" "rustfs-credentials" "ACCESS_SECRET_KEY"

# CNPG: S3 credentials (and a manual test ObjectStore) + the CA of the RustFS certificate
Invoke-Checked { kubectl apply -f deploy\backup\cnpg-objectstore.yaml } "cnpg objectstore"
kubectl -n cnpg-exp create secret generic backup-store-ca --from-file=ca.crt=$caFile --dry-run=client -o yaml | kubectl apply -f -
if ($LASTEXITCODE -ne 0) { throw "failed: backup-store-ca" }

# Percona: pgBackRest reads repo1 keys from s3.conf and the CA from ca.crt
# (both mounted under /etc/pgbackrest/conf.d, see backend/pgrel/targets/percona.py).
$s3conf = Join-Path $tmp "s3.conf"
[IO.File]::WriteAllText($s3conf, "[global]`nrepo1-s3-key=$key`nrepo1-s3-key-secret=$secret`n")
kubectl -n percona-exp create secret generic pg-exp-pgbackrest-secrets --from-file=s3.conf=$s3conf --from-file=ca.crt=$caFile --dry-run=client -o yaml | kubectl apply -f -
if ($LASTEXITCODE -ne 0) { throw "failed: pg-exp-pgbackrest-secrets" }
Remove-Item -Recurse -Force $tmp
