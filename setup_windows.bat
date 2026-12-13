@echo off
setlocal
cd /d "%~dp0"
py -3.12 -m deploy.native setup %*
if errorlevel 1 (
  echo Setup failed. Install Python 3.12 and inspect the error above.
  if not defined AURA_NO_PAUSE pause
  exit /b 1
)
