@echo off
if not exist reports mkdir reports
if exist test.db del /q test.db
.ci-venv\Scripts\python.exe -m pytest tests/ --junitxml=reports/results.xml -v
exit /b %errorlevel%
