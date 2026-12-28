@echo off
setlocal
cd /d "%~dp0"
set "PY=..\.venv\Scripts\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo Please create the local environment first. See README.md.
    pause
    exit /b 1
)
"%PY%" editor.py
if errorlevel 1 pause
