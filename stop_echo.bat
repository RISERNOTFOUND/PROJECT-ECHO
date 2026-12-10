@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Project-local Python environment is missing.& exit /b 1)
.venv\Scripts\python.exe scripts\stop_echo.py
if errorlevel 1 (echo Graceful stop request failed. Use Ctrl+C in the start_echo.bat window.& exit /b 1)
echo Shutdown request sent. The server will clear its in-memory state before exit.
