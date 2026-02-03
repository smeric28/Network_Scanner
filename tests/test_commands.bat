@echo off
REM OT/ICS Network Discovery - Command Line Examples Test Script
REM This script demonstrates all available scanning modes and options

echo ============================================================
echo  OT/ICS NETWORK DISCOVERY - COMMAND LINE EXAMPLES
echo ============================================================
echo.

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo Virtual environment activated.
    echo.
)

REM Create test reports directory
if not exist test_reports mkdir test_reports

echo Testing basic functionality...
echo.

echo [1/15] Display help information
python main.py --help
echo.
pause

echo [2/15] Basic ICS discovery scan
python main.py --mode ics --subnet 127.0.0.1/32
echo.
pause

echo [3/15] ICS scan with custom threads and timeout
python main.py --mode ics --subnet 127.0.0.1/32 --threads 10 --timeout 1
echo.
pause

echo [4/15] ICS scan in safe mode (production-safe)
python main.py --mode ics --subnet 127.0.0.1/32 --safe-mode
echo.
pause

echo [5/15] ICS scan in intensive mode
python main.py --mode ics --subnet 127.0.0.1/32 --intensive-mode --threads 5
echo.
pause

echo [6/15] ICS scan including unreachable devices
python main.py --mode ics --subnet 127.0.0.1/32 --scan-unreachable
echo.
pause

echo [7/15] ICS scan with custom SNMP community
python main.py --mode ics --subnet 127.0.0.1/32 --snmp-community private
echo.
pause

echo [8/15] ICS scan with full protocol discovery
python main.py --mode ics --subnet 127.0.0.1/32 --disable-smart-discovery
echo.
pause

echo [9/15] ICS scan with verbose logging
python main.py --mode ics --subnet 127.0.0.1/32 --verbose
echo.
pause

echo [10/15] ICS scan with custom output file
python main.py --mode ics --subnet 127.0.0.1/32 --output ./test_reports/custom_scan.md
echo.
pause

echo [11/15] ICS scan with multiple combined options
python main.py --mode ics --subnet 127.0.0.1/32 --safe-mode --threads 5 --timeout 2 --snmp-community public
echo.
pause

echo [12/15] Comprehensive ICS scan with all features
python main.py --mode ics --subnet 127.0.0.1/32 --intensive-mode --scan-unreachable --verbose
echo.
pause

echo [13/15] LAN discovery scan
python main.py --mode lan --threads 10
echo.
pause

echo [14/15] Network diagnostics
python main.py --mode diagnostics
echo.
pause

echo [15/15] Error handling test - ICS scan without subnet (should fail)
python main.py --mode ics
echo.

echo ============================================================
echo  COMMAND LINE EXAMPLES COMPLETE
echo ============================================================
echo.
echo All example commands have been demonstrated.
echo Check the test_reports directory for generated reports.
echo.
pause