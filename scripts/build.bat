@echo off
"%DOCKER%" compose build
exit /b %errorlevel%
