@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Project-local Python environment is missing. Run setup_echo.bat first.
  exit /b 1
)
if exist .tmp\control.token (
  echo Stopping Project Echo before changing the password...
  call stop_echo.bat
  if errorlevel 1 (
    echo Could not stop the server safely. Stop it manually, then run reset_password.bat again.
    exit /b 1
  )
)
.venv\Scripts\python.exe scripts\make_password.py --reset
if errorlevel 1 (
  echo Password was not changed. Check that both entries match and contain at least 12 characters.
  exit /b 1
)
echo Password changed. Starting Project Echo with the new password...
call start_echo.bat
