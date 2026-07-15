@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Run install-offline.bat first.
  exit /b 1
)
set PYTHONPATH=%CD%\backend
.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000
