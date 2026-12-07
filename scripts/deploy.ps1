# подготовка путей
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$root = Join-Path $env:LOCALAPPDATA 'TaskManager-Jenkins'
$releases = Join-Path $root 'releases'
$data = Join-Path $root 'data'

# создание новой версии прилож.
New-Item -ItemType Directory -Force -Path $releases, $data | Out-Null
$release = Join-Path $releases ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $release | Out-Null

# копир-ие исходного кода
Copy-Item (Join-Path $source 'app') -Destination $release -Recurse
Copy-Item (Join-Path $source 'requirements.txt') -Destination $release

# подготовка окружения новой версии
& python -m venv (Join-Path $release '.venv')
if ($LASTEXITCODE -ne 0) { throw 'Cannot create deployment venv' }
$python = Join-Path $release '.venv\Scripts\python.exe'
& $python -m pip install -r (Join-Path $release 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Cannot install deployment dependencies' }

# поиск работающего приложения
function Get-ManagedProcesses {
    Get-CimInstance Win32_Process | Where-Object {
        $_.Name -eq 'python.exe' -and $_.CommandLine -and
        $_.CommandLine.Contains('-m uvicorn app.main:app') -and
        $_.CommandLine.Contains($releases + '\')
    }
}

# проверка порта и остановка старой версии
$old = @(Get-ManagedProcesses)
$listeners = @(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)
foreach ($listener in $listeners) {
    if ($listener.OwningProcess -notin @($old | ForEach-Object ProcessId)) {
        throw 'Port 8000 is occupied by another application. Stop it manually first.'
    }
}

# останавливаются процессы предыдущей версии
foreach ($process in $old) {
    Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue
}

# проверка освобождения порта
for ($i = 0; $i -lt 20; $i++) {
    if (-not (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue)) { break }
    Start-Sleep -Milliseconds 500
}
if (Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue) { throw 'Port 8000 did not become free' }


$env:JENKINS_NODE_COOKIE = 'taskmanager-background-server' # фоновый запускъ

$db = (Join-Path $data 'taskmanager.db').Replace('\','/') # подключение бд
$env:TASKMANAGER_DATABASE_URL = 'sqlite:///' + $db

# запуск новой версии
$stdout = Join-Path $release 'server.log'
$stderr = Join-Path $release 'server-error.log'
$argsString = '-m uvicorn app.main:app --host 127.0.0.1 --port 8000 --app-dir "' + $release + '"'
$proc = Start-Process -FilePath $python -ArgumentList $argsString -WorkingDirectory $release -RedirectStandardOutput $stdout -RedirectStandardError $stderr -WindowStyle Hidden -PassThru

# проверка работоспособности приложения
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    $proc.Refresh()
    if ($proc.HasExited) { break }
    try {
        $response = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/openapi.json' -TimeoutSec 2
        if ($response.openapi -and $response.info.title) { $ready = $true; break }
    } catch { }
}
if (-not $ready) {
    Get-Content $stderr -ErrorAction SilentlyContinue
    Get-ManagedProcesses | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    throw 'FastAPI did not start. See server-error.log.'
}

# вывод результатов
Write-Host "Deployed commit $env:GIT_COMMIT"
Write-Host "API: http://localhost:8000/docs"
Write-Host "Database: $db"
Write-Host "Logs: $release"
