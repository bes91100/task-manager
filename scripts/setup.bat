@echo off
python -m venv .ci-venv
if errorlevel 1 exit /b 1
.ci-venv\Scripts\python.exe -m pip install -r requirements.txt
exit /b %errorlevel%
