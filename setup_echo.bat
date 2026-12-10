@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul || (echo Python 3.11 or newer is required. Install Python, then rerun setup_echo.bat.& exit /b 1)
if not exist .cache mkdir .cache
if not exist .tmp mkdir .tmp
set PIP_CACHE_DIR=%CD%\.cache\pip
set TMP=%CD%\.tmp
set TEMP=%CD%\.tmp
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || (echo Could not create project-local Python environment.& exit /b 1)
)
.venv\Scripts\python.exe -m pip install --cache-dir "%CD%\.cache\pip" -r backend\requirements-lock.txt
if errorlevel 1 (echo Dependency installation failed. Check network access and rerun.& exit /b 1)
if not exist .env type nul > .env
findstr /B /C:"ECHO_PASSWORD_HASH=" .env >nul
if errorlevel 1 .venv\Scripts\python.exe scripts\make_password.py
if errorlevel 1 exit /b 1
netsh advfirewall firewall delete rule name="Project Echo private Wi-Fi" >nul 2>nul
netsh advfirewall firewall add rule name="Project Echo private Wi-Fi" dir=in action=allow protocol=TCP localport=8000,8443 profile=private remoteip=localsubnet >nul 2>nul
if errorlevel 1 echo Windows Firewall rule was not added. Run setup_echo.bat as Administrator to enable iPhone access on Private networks.
echo Setup complete. Python environment, packages, pip cache, temp files, and password config are inside this project folder.
echo Run start_echo.bat to launch Project Echo.
