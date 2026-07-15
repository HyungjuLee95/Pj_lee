@echo off
cd /d "%~dp0"
if not exist node_modules (
  echo node_modules is missing. Export again without -SkipNodeModules.
  exit /b 1
)
call npm.cmd --workspace frontend run start
