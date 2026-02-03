@echo off
chcp 65001 > nul
title ICS Network Discovery Tool

REM Check if virtual environment exists
if not exist venv (
    echo Virtual environment not found. Running installation...
    call install.bat
    if errorlevel 1 (
        echo Installation failed. Exiting.
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if arguments were provided
if "%~1"=="" (
    REM No arguments - run in interactive mode
    python main.py
) else (
    REM Arguments provided - pass them to main.py
    python main.py %*
)

REM Check if script exited with error
if errorlevel 1 (
    echo.
    echo Script exited with error. Press any key to continue...
    pause > nul
)