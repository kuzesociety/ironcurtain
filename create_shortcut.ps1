$WshShell = New-Object -comObject WScript.Shell
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$Shortcut = $WshShell.CreateShortcut("$DesktopPath\Iron Curtain Protocol.lnk")
$Shortcut.TargetPath = "$PWD\run_app.bat"
$Shortcut.WorkingDirectory = "$PWD"
$Shortcut.IconLocation = "shell32.dll, 238"  # Uses a generic "run/gear" icon from system
$Shortcut.Description = "Launch Iron Curtain Protocol"
$Shortcut.Save()
Write-Host "Shortcut created on Desktop!"
