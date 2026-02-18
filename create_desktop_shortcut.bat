@echo off
set "target=%~dp0run_app.bat"
set "shortcut=%USERPROFILE%\Desktop\Iron Curtain.lnk"
set "icon=%~dp0frontend\static\favicon.ico"

echo Creating shortcut for Iron Curtain at %shortcut%...

powershell "$s=(New-Object -COM WScript.Shell).CreateShortcut('%shortcut%');$s.TargetPath='%target%';$s.WorkingDirectory='%~dp0';if(Test-Path '%icon%'){$s.IconLocation='%icon%'};$s.Save()"

echo Done! You should see the Iron Curtain icon on your desktop.
pause
