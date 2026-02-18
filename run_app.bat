@echo off
TITLE Iron Curtain
cd /d "%~dp0"
set PYTHONPATH=%CD%
echo Starting Iron Curtain Server & Frontend...
echo.
echo [1/2] Launching Backend...
start "Iron Curtain Server" cmd /k "python -m uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000"
echo.
echo [2/2] Opening Frontend...
timeout /t 5 >nul
start http://127.0.0.1:8000
echo.
echo Done! You can close this window, but keep the "Iron Curtain Server" window open.
timeout /t 5 >nul
exit
