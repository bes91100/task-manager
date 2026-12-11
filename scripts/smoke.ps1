param([int]$Port = 18081)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
New-Item -ItemType Directory -Force reports | Out-Null
$pf = Start-Process kubectl -ArgumentList "--context minikube port-forward -n task-manager svc/gateway ${Port}:80" -PassThru -WindowStyle Hidden
try {
    $ok = $false
    foreach ($i in 1..30) {
        $pf.Refresh()
        if ($pf.HasExited) { throw 'Port-forward exited' }
        try { Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:$Port/api/health" -TimeoutSec 2 | Out-Null; $ok = $true; break }
        catch { Start-Sleep -Seconds 1 }
    }
    if (-not $ok) { throw 'Gateway not reachable' }
    $env:BASE_URL = "http://127.0.0.1:$Port"
    & .ci-venv/Scripts/python.exe -m pytest tests/smoke_test.py -v --junitxml=reports/results.xml
    $code = $LASTEXITCODE
    if ($code -ne 0) { throw "Smoke tests failed: $code" }
} finally { Stop-Process -Id $pf.Id -Force -ErrorAction SilentlyContinue }
