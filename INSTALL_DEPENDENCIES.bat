@echo off
TITLE Iron Curtain Dependency Installer
echo.
echo ==========================================
echo   IRON CURTAIN PROTOCOL - INSTALLER
echo ==========================================
echo.
echo [1/3] Checking for Python...
python --version
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Python is not supported or not added to PATH.
    echo Please install Python 3.10+ and check "Add Python to PATH".
    pause
    exit
)

echo.
echo [2/3] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [3/3] Installing Dependencies (this may take a minute)...
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Failed to install dependencies.
    echo Please check your internet connection.
) else (
    echo.
    echo ==========================================
    echo   SUCCESS! ALL SYSTEMS GO.
    echo ==========================================
    echo.
    echo You can now run "Iron Curtain Protocol" from your Desktop.
)

pause
