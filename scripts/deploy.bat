@echo off
"%DOCKER%" compose up -d --no-build --remove-orphans
if errorlevel 1 exit /b 1
powershell -NoProfile -ExecutionPolicy Bypass -Command "for ($i=0; $i -lt 30; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost:8000/openapi.json' -TimeoutSec 2; if ($r.StatusCode -eq 200) { Write-Host 'Health check OK'; exit 0 } } catch {} ; Start-Sleep -Seconds 1 }; Write-Host 'Health check FAILED'; exit 1"
exit /b %errorlevel%
