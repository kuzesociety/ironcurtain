@echo off
echo Creating Desktop Shortcut...
powershell -ExecutionPolicy Bypass -File "%~dp0create_shortcut.ps1"
echo.
echo Shortcut created! You can now launch "Iron Curtain Protocol" from your Desktop.
pause
