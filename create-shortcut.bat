@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo Creating Desktop Shortcut
echo ==========================================

set "SCRIPT_DIR=%~dp0"
set "DESKTOP=%USERPROFILE%\Desktop"
set "SHORTCUT_NAME=ICS Network Discovery.lnk"

REM Create VBS script to create shortcut
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%DESKTOP%\%SHORTCUT_NAME%" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%SCRIPT_DIR%run.bat" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%SCRIPT_DIR%" >> CreateShortcut.vbs
echo oLink.Description = "ICS Network Discovery Tool - Industrial device scanner" >> CreateShortcut.vbs
echo oLink.IconLocation = "shell32.dll,23" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

REM Run the VBS script
cscript CreateShortcut.vbs >nul

REM Clean up
del CreateShortcut.vbs

if exist "%DESKTOP%\%SHORTCUT_NAME%" (
    echo ✅ Desktop shortcut created successfully!
    echo    You can now double-click "ICS Network Discovery" on your desktop
) else (
    echo ❌ Failed to create desktop shortcut
)

echo.
pause