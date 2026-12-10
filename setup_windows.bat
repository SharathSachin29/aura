@echo off
setlocal
cd /d "%~dp0"
py -3.12 -m deploy.native setup %*
if errorlevel 1 (
  echo Setup failed. Install Python 3.12 and inspect the error above.
  pause
  exit /b 1
)
