@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Environment missing. Run setup_windows.bat first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m deploy.native start %*
if errorlevel 1 (
  echo Startup failed. Inspect the error above.
  pause
  exit /b 1
)
