@echo off
cd /d "%~dp0"
start "PO Pulse Backend" cmd /k call start-backend.bat
timeout /t 2 /nobreak >nul
start "PO Pulse Frontend" cmd /k call start-frontend.bat
echo PO Pulse is starting.
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:8000/docs
