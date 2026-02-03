@echo off
chcp 65001 > nul
title ICS Network Discovery - Quick Scan

echo ============================================================
echo  ICS NETWORK DISCOVERY - QUICK SCAN
echo ============================================================

REM Check if virtual environment exists
if not exist venv (
    echo Virtual environment not found. Please run install.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Failed to activate virtual environment.
    pause
    exit /b 1
)

echo Detecting network automatically...

REM Get network information using ipconfig
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4"') do (
    set "ip=%%a"
    set "ip=!ip: =!"
    if defined ip (
        REM Extract network address (assuming /24)
        for /f "tokens=1,2,3 delims=." %%i in ("!ip!") do (
            set "network=%%i.%%j.%%k.0/24"
            goto :found_network
        )
    )
)

:found_network
if defined network (
    echo Detected network: %network%
    echo Starting ICS discovery scan...
    python main.py --mode ics --subnet %network%
) else (
    echo Could not auto-detect network.
    echo Please specify the network manually:
    echo Example: python main.py --mode ics --subnet 192.168.1.0/24
)

if errorlevel 1 (
    echo.
    echo Scan failed. Press any key to continue...
    pause > nul
)

echo.
echo Quick scan complete!
pause