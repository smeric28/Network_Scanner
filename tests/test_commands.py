#!/usr/bin/env python3
"""
Test script for OT/ICS scan command line examples.
Demonstrates all available scanning modes and options for uniformity testing.
"""

import subprocess
import sys
import time
from datetime import datetime


def run_command(cmd, description, timeout=60):
    """Run a command and capture its output."""
    print(f"\n{'='*80}")
    print(f"TEST: {description}")
    print(f"COMMAND: {cmd}")
    print(f"{'='*80}")
    
    try:
        start_time = time.time()
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True, 
            timeout=timeout
        )
        duration = time.time() - start_time
        
        print(f"Exit Code: {result.returncode}")
        print(f"Duration: {duration:.1f}s")
        
        if result.stdout:
            print(f"\nSTDOUT:\n{result.stdout}")
        
        if result.stderr:
            print(f"\nSTDERR:\n{result.stderr}")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT: Command exceeded {timeout} seconds")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    """Run all OT/ICS scan test examples."""
    print("="*80)
    print(" OT/ICS NETWORK DISCOVERY - COMMAND LINE TEST SUITE")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Test commands with localhost for safety and speed
    test_subnet = "127.0.0.1/32"  # Single host for quick testing
    
    test_cases = [
        # Basic functionality tests
        {
            "cmd": "python main.py --help",
            "desc": "Display help information",
            "timeout": 10
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet}",
            "desc": "Basic ICS discovery scan",
            "timeout": 60
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --threads 10 --timeout 1",
            "desc": "ICS scan with custom threads and timeout",
            "timeout": 45
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --safe-mode",
            "desc": "ICS scan in safe mode (production-safe)",
            "timeout": 60
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --intensive-mode --threads 5",
            "desc": "ICS scan in intensive mode",
            "timeout": 90
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --scan-unreachable",
            "desc": "ICS scan including unreachable devices",
            "timeout": 60
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --snmp-community private",
            "desc": "ICS scan with custom SNMP community",
            "timeout": 60
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --disable-smart-discovery",
            "desc": "ICS scan with full protocol discovery",
            "timeout": 90
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --verbose",
            "desc": "ICS scan with verbose logging",
            "timeout": 60
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --output ./test_reports/custom_scan.md",
            "desc": "ICS scan with custom output file",
            "timeout": 60
        },
        
        # Combined options tests
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --safe-mode --threads 5 --timeout 2 --snmp-community public",
            "desc": "ICS scan with multiple combined options",
            "timeout": 60
        },
        {
            "cmd": f"python main.py --mode ics --subnet {test_subnet} --intensive-mode --scan-unreachable --verbose",
            "desc": "Comprehensive ICS scan with all features",
            "timeout": 120
        },
        
        # Other modes for comparison
        {
            "cmd": "python main.py --mode lan --threads 10",
            "desc": "LAN discovery scan",
            "timeout": 30
        },
        {
            "cmd": "python main.py --mode diagnostics",
            "desc": "Network diagnostics",
            "timeout": 30
        },
        
        # Error handling tests
        {
            "cmd": "python main.py --mode ics",
            "desc": "ICS scan without required subnet (should fail)",
            "timeout": 10
        },
        {
            "cmd": "python main.py --mode ics --subnet invalid.subnet",
            "desc": "ICS scan with invalid subnet (should fail)",
            "timeout": 10
        },
    ]
    
    # Create test reports directory
    try:
        import os
        os.makedirs("./test_reports", exist_ok=True)
    except:
        pass
    
    # Run all test cases
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n[{i}/{len(test_cases)}] Running test case...")
        
        success = run_command(
            test_case["cmd"], 
            test_case["desc"], 
            test_case.get("timeout", 60)
        )
        
        if success:
            passed += 1
            print("✅ PASSED")
        else:
            failed += 1
            print("❌ FAILED")
        
        # Small delay between tests
        time.sleep(1)
    
    # Summary
    print(f"\n{'='*80}")
    print(" TEST SUMMARY")
    print(f"{'='*80}")
    print(f"Total Tests: {len(test_cases)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/len(test_cases)*100):.1f}%")
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}")
    
    # Return appropriate exit code
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n🛑 Test suite interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Test suite failed with error: {e}")
        sys.exit(1)