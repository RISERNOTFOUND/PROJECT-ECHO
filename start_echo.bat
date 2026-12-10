@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run setup_echo.bat first.& exit /b 1)
if not exist .env (echo Local password settings are missing. Run setup_echo.bat first.& exit /b 1)
findstr /B /C:"ECHO_PASSWORD_HASH=" .env >nul
if errorlevel 1 (echo Password configuration is missing. Run setup_echo.bat first.& exit /b 1)
netstat -ano | findstr /C:":8000 " | findstr /C:"LISTENING" >nul
if not errorlevel 1 (echo Certificate download port 8000 is already in use. Close its owner before starting Echo.& exit /b 1)
netstat -ano | findstr /C:":8443 " | findstr /C:"LISTENING" >nul
if not errorlevel 1 (echo HTTPS port 8443 is already in use. Close its owner before starting Echo.& exit /b 1)
if exist .tmp\control.token del /q .tmp\control.token
if not exist .tmp mkdir .tmp
set PIP_CACHE_DIR=%CD%\.cache\pip
set TMP=%CD%\.tmp
set TEMP=%CD%\.tmp
set PYTHONDONTWRITEBYTECODE=1
echo Starting Project Echo on secure private Wi-Fi HTTPS.
echo Press Ctrl+C here for graceful shutdown, or run stop_echo.bat in another window.
echo The server prints its Wi-Fi address and a one-time iPhone certificate installation link.
.venv\Scripts\python.exe -m backend.serve
if exist .tmp\control.token del /q .tmp\control.token
