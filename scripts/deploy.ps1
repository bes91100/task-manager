param([string]$Tag = "v1")
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function K { & kubectl --context minikube @args; if ($LASTEXITCODE -ne 0) { throw "kubectl failed: $args" } }
K apply -f k8s/00-namespace.yaml
K apply -f k8s/02-secret.yaml
K apply -f k8s/01-postgres.yaml
K rollout status statefulset/postgres -n task-manager --timeout=240s
$tpl = Get-Content k8s/service.tpl.yaml -Raw
foreach ($n in 'users','projects','tasks','comments','tags') {
    $tpl.Replace('__NAME__',$n).Replace('__TAG__',$Tag) | kubectl --context minikube apply -f -
    if ($LASTEXITCODE -ne 0) { throw "Apply failed: $n" }
}
(Get-Content k8s/20-gateway.yaml -Raw).Replace('__TAG__',$Tag) | kubectl --context minikube apply -f -
if ($LASTEXITCODE -ne 0) { throw 'Gateway apply failed' }
foreach ($n in 'users-service','projects-service','tasks-service','comments-service','tags-service','gateway') {
    K rollout status "deployment/$n" -n task-manager --timeout=240s
}
K get all -n task-manager
