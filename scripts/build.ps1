param([string]$Tag = "v1")
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$images = @()
foreach ($n in 'users','projects','tasks','comments','tags') {
    $image = "task-manager/${n}-service:${Tag}"
    docker build -f services/Dockerfile --build-arg "SERVICE=$n" -t $image services
    if ($LASTEXITCODE -ne 0) { throw "Build failed: $image" }
    $images += $image
}
$image = "task-manager/gateway:$Tag"
docker build -t $image gateway
if ($LASTEXITCODE -ne 0) { throw 'Gateway build failed' }
$images += $image
foreach ($image in $images) {
    minikube image load $image
    if ($LASTEXITCODE -ne 0) { throw "Image load failed: $image" }
}
