@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Project-local Python environment is missing. Run setup_echo.bat first.
  exit /b 1
)
if not exist .env type nul > .env
findstr /B /C:"ECHO_PASSWORD_HASH=" .env >nul
if errorlevel 1 (
  .venv\Scripts\python.exe scripts\make_password.py
  if errorlevel 1 (
    echo Password setup failed. Make sure both entries match and have at least 12 characters.
    exit /b 1
  )
  echo Password setup complete. The plaintext password was not saved.
  exit /b 0
)
echo A password already exists. Enter a new one to replace it.
call reset_password.bat
exit /b %errorlevel%
