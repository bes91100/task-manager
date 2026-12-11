$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
python -m venv .ci-venv
if ($LASTEXITCODE -ne 0) { throw 'venv failed' }
& .ci-venv/Scripts/python.exe -m pip install -r tests/requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'pip failed' }
