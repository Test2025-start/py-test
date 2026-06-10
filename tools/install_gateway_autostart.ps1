$startupDir = [Environment]::GetFolderPath('Startup')
$scriptPath = Join-Path $PSScriptRoot "start_gateway.bat"
$shortcutPath = Join-Path $startupDir "CodeBuddyGateway.lnk"

# Also create a VBS wrapper to run silently
$vbsPath = Join-Path $PSScriptRoot "start_gateway_silent.vbs"
$vbsContent = @"
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run """$scriptPath""", 0, False
"@
Set-Content -Path $vbsPath -Value $vbsContent -Encoding ASCII

# Create shortcut pointing to the VBS (silent mode)
$WScriptShell = New-Object -ComObject WScript.Shell
$Shortcut = $WScriptShell.CreateShortcut($shortcutPath)
$Shortcut.TargetPath = "wscript.exe"
$Shortcut.Arguments = "`"$vbsPath`""
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.WindowStyle = 7
$Shortcut.Description = "CodeBuddy Gateway"
$Shortcut.Save()

Write-Host "OK - Shortcut created in Startup folder"
Write-Host "Path: $shortcutPath"
