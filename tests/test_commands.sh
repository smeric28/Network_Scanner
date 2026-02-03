#!/bin/bash
# OT/ICS Network Discovery - Command Line Examples Test Script
# This script demonstrates all available scanning modes and options

echo "============================================================"
echo " OT/ICS NETWORK DISCOVERY - COMMAND LINE EXAMPLES"
echo "============================================================"
echo

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "Virtual environment activated."
    echo
fi

# Create test reports directory
mkdir -p test_reports

echo "Testing basic functionality..."
echo

echo "[1/15] Display help information"
python main.py --help
echo
read -p "Press Enter to continue..."

echo "[2/15] Basic ICS discovery scan"
python main.py --mode ics --subnet 127.0.0.1/32
echo
read -p "Press Enter to continue..."

echo "[3/15] ICS scan with custom threads and timeout"
python main.py --mode ics --subnet 127.0.0.1/32 --threads 10 --timeout 1
echo
read -p "Press Enter to continue..."

echo "[4/15] ICS scan in safe mode (production-safe)"
python main.py --mode ics --subnet 127.0.0.1/32 --safe-mode
echo
read -p "Press Enter to continue..."

echo "[5/15] ICS scan in intensive mode"
python main.py --mode ics --subnet 127.0.0.1/32 --intensive-mode --threads 5
echo
read -p "Press Enter to continue..."

echo "[6/15] ICS scan including unreachable devices"
python main.py --mode ics --subnet 127.0.0.1/32 --scan-unreachable
echo
read -p "Press Enter to continue..."

echo "[7/15] ICS scan with custom SNMP community"
python main.py --mode ics --subnet 127.0.0.1/32 --snmp-community private
echo
read -p "Press Enter to continue..."

echo "[8/15] ICS scan with full protocol discovery"
python main.py --mode ics --subnet 127.0.0.1/32 --disable-smart-discovery
echo
read -p "Press Enter to continue..."

echo "[9/15] ICS scan with verbose logging"
python main.py --mode ics --subnet 127.0.0.1/32 --verbose
echo
read -p "Press Enter to continue..."

echo "[10/15] ICS scan with custom output file"
python main.py --mode ics --subnet 127.0.0.1/32 --output ./test_reports/custom_scan.md
echo
read -p "Press Enter to continue..."

echo "[11/15] ICS scan with multiple combined options"
python main.py --mode ics --subnet 127.0.0.1/32 --safe-mode --threads 5 --timeout 2 --snmp-community public
echo
read -p "Press Enter to continue..."

echo "[12/15] Comprehensive ICS scan with all features"
python main.py --mode ics --subnet 127.0.0.1/32 --intensive-mode --scan-unreachable --verbose
echo
read -p "Press Enter to continue..."

echo "[13/15] LAN discovery scan"
python main.py --mode lan --threads 10
echo
read -p "Press Enter to continue..."

echo "[14/15] Network diagnostics"
python main.py --mode diagnostics
echo
read -p "Press Enter to continue..."

echo "[15/15] Error handling test - ICS scan without subnet (should fail)"
python main.py --mode ics
echo

echo "============================================================"
echo " COMMAND LINE EXAMPLES COMPLETE"
echo "============================================================"
echo
echo "All example commands have been demonstrated."
echo "Check the test_reports directory for generated reports."
echo