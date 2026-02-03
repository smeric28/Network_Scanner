#!/usr/bin/env python3
"""
Standalone targeted scan tool.
Provides a simple interface for targeted device analysis.
"""

import sys
import os
from datetime import datetime

# Add core module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'core'))

from core.scanner import TargetScanner
from core.utils import ensure_directory, validate_ip


def main():
    """Main function for standalone targeted scan."""
    print("=" * 70)
    print(" TARGETED SCAN TOOL")
    print("=" * 70)
    
    # Get target from user
    target = input("Enter target IP address or hostname: ").strip()
    
    if not target:
        print("❌ No target specified.")
        return
    
    # Get scan parameters
    try:
        duration = int(input("Enter scan duration in minutes [5]: ").strip() or "5")
        update_interval = int(input("Enter update interval in seconds [2]: ").strip() or "2")
        snmp_community = input("Enter SNMP community string [public]: ").strip() or "public"
    except ValueError:
        print("❌ Invalid input. Using default values.")
        duration = 5
        update_interval = 2
        snmp_community = "public"
    
    print(f"\n[SETTINGS] Scan Configuration:")
    print(f"Target: {target}")
    print(f"Duration: {duration} minutes")
    print(f"Update Interval: {update_interval} seconds")
    print(f"SNMP Community: {snmp_community}")
    
    try:
        print(f"\n[START] Starting targeted scan...")
        
        # Initialize scanner
        scanner = TargetScanner(target, snmp_community)
        
        # Run scan
        metrics = scanner.start_targeted_scan(duration, update_interval)
        
        # Generate report
        ensure_directory("./reports")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"./reports/targeted_scan_{target.replace('.', '_')}_{timestamp}.md"
        
        report_content = scanner.generate_report()
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"\n[COMPLETE] Targeted scan complete!")
        print(f"Report saved to: {report_filename}")
        
        print(f"\n[SUMMARY] Quick Summary:")
        print(f"  Status: {metrics.status}")
        print(f"  Success Rate: {metrics.success_rate:.1f}%")
        print(f"  Average Ping: {metrics.average_ping_time:.1f}ms")
        print(f"  Open Ports: {len(metrics.open_ports)}")
        print(f"  Services: {len(metrics.detected_services)}")
        
        print(f"\nSee full report at: {report_filename}")
        
    except KeyboardInterrupt:
        print(f"\n\n[STOPPED] Scan stopped by user")
    except Exception as e:
        print(f"\n❌ Error during targeted scan: {e}")


if __name__ == "__main__":
    main()