@echo off
setlocal
cd /d "%~dp0"

py -3.11 -m venv .venv
if errorlevel 1 goto :error

call .venv\Scripts\activate.bat
python -m pip install --no-index --find-links wheels -r backend\requirements-live.txt
if errorlevel 1 goto :error

if not exist .env copy .env.example .env >nul
echo Offline installation completed.
exit /b 0

:error
echo Offline installation failed. Check Python 3.11.7 and the wheels folder.
exit /b 1
