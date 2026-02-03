#!/usr/bin/env python3
"""
Demo script for targeted scanning functionality.
Demonstrates the TargetScanner class with Google DNS as target.
"""

import sys
import os
from datetime import datetime

# Add parent directory to path to find core module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.scanner import TargetScanner
from core.utils import ensure_directory


def demo_targeted_scan():
    """Demonstrate targeted scanning functionality."""
    print("=" * 70)
    print(" [DEMO] TARGETED SCAN DEMONSTRATION")
    print("=" * 70)
    print("Target: 8.8.8.8 (Google DNS)")
    print("Duration: 1 minute")
    print("Update Interval: 2 seconds")
    print("=" * 70)
    
    print("\n[START] Starting targeted scan demo...")
    
    try:
        # Initialize scanner
        scanner = TargetScanner("8.8.8.8", "public")
        
        # Run scan
        metrics = scanner.start_targeted_scan(duration_minutes=1, update_interval=2)
        
        # Generate report
        ensure_directory("./reports")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"./reports/targeted_scan_demo_{timestamp}.md"
        
        report_content = scanner.generate_report()
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"\n[COMPLETE] Demo scan complete!")
        print(f"Report saved to: {report_filename}")
        
        print(f"\n[SUMMARY] Results:")
        print(f"  Status: {metrics.status}")
        print(f"  Success Rate: {metrics.success_rate:.1f}%")
        print(f"  Average Ping: {metrics.average_ping_time:.1f}ms")
        print(f"  Open Ports: {len(metrics.open_ports)}")
        print(f"  Services: {len(metrics.detected_services)}")
        
        print(f"\n[INFO] Full report available at: {report_filename}")
        
    except Exception as e:
        print(f"\n[ERROR] Demo failed: {e}")


if __name__ == "__main__":
    demo_targeted_scan()