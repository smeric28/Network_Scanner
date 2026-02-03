@echo off
chcp 65001 > nul
title ICS Network Discovery Tool - Installation

echo ============================================================
echo  ICS NETWORK DISCOVERY TOOL - INSTALLATION
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.7 or later from https://python.org
    pause
    exit /b 1
)

REM Check Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Found Python %PYTHON_VERSION%

REM Create virtual environment
echo.
echo 📦 Creating virtual environment...
if exist venv (
    echo Virtual environment already exists, removing old one...
    rmdir /s /q venv
)

python -m venv venv
if errorlevel 1 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment created

REM Activate virtual environment
echo.
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo 📚 Installing Python packages...
pip install scapy pysnmp pymodbus ping3 requests psutil

REM Try to install netifaces (may fail on Windows)
echo.
echo 🌐 Installing network interface detection...
pip install netifaces
if errorlevel 1 (
    echo ⚠️  Warning: netifaces installation failed. Some features may be limited.
)

REM Install development dependencies
echo.
echo 🧪 Installing development dependencies...
pip install pytest pytest-cov

REM Create directories
echo.
echo 📁 Creating directories...
if not exist reports mkdir reports
if not exist logs mkdir logs

echo.
echo ============================================================
echo  INSTALLATION COMPLETE
echo ============================================================
echo.
echo ✅ ICS Network Discovery Tool is ready to use!
echo.
echo 🚀 To get started:
echo    1. Activate the virtual environment: venv\Scripts\activate.bat
echo    2. Run the tool: python main.py
echo.
echo 📖 Usage examples:
echo    python main.py                                    # Interactive mode
echo    python main.py --mode ics --subnet 192.168.1.0/24 # ICS discovery
echo    python main.py --mode lan --threads 50            # LAN discovery
echo    python main.py --mode diagnostics                 # Network diagnostics
echo.
echo 🔧 For Windows users: You can also use run.bat for easier execution
echo.
pause