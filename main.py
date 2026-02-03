#!/usr/bin/env python3
"""
ICS Network Discovery Tool - Main Entry Point
A comprehensive network discovery tool specifically designed for Industrial Control System (ICS) environments.
"""

import argparse
import sys
import logging
import time
import platform
import os
from datetime import datetime
from typing import Optional, List

# Add core module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from core.config import Config
from core.scanner import NetworkDiscovery, LANScanner, NetworkDiagnostics, TargetScanner
from core.reporter import MarkdownReporter
from core.utils import (
    setup_logging, get_icon, print_header, print_section, 
    validate_subnet, validate_ip, ensure_directory, get_local_networks
)


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="ICS Network Discovery Tool - Discover and analyze industrial control systems on your network",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --mode ics --subnet 192.168.1.0/24
  %(prog)s --mode lan --threads 50
  %(prog)s --mode diagnostics
  %(prog)s --mode targeted
  %(prog)s  # Interactive mode

Modes:
  ics         - Comprehensive ICS device discovery
  lan         - Basic LAN device discovery  
  diagnostics - Network connectivity diagnostics
  targeted    - Targeted device analysis
  interactive - Interactive menu (default)
        """
    )

    # Mode selection
    parser.add_argument(
        '--mode',
        choices=['ics', 'lan', 'diagnostics', 'targeted', 'interactive'],
        default='interactive',
        help='Operation mode (default: interactive)'
    )

    # Network configuration
    parser.add_argument(
        '--subnet',
        help='Target subnet for scanning (e.g., 192.168.1.0/24)'
    )

    parser.add_argument(
        '--snmp-community',
        default='public',
        help='SNMP community string (default: public)'
    )

    # Scan configuration
    parser.add_argument(
        '--timeout',
        type=int,
        default=3,
        help='Timeout for network probes in seconds (default: 3)'
    )

    parser.add_argument(
        '--threads',
        type=int,
        default=50,
        help='Maximum number of concurrent threads (default: 50)'
    )

    # Scan modes
    parser.add_argument(
        '--safe-mode',
        action='store_true',
        help='Enable safe mode (non-intrusive scanning only)'
    )

    parser.add_argument(
        '--intensive-mode',
        action='store_true',
        help='Enable intensive mode (comprehensive port scanning)'
    )

    parser.add_argument(
        '--scan-unreachable',
        action='store_true',
        help='Scan devices even if they don\'t respond to ping (standard mode only)'
    )

    parser.add_argument(
        '--disable-smart-discovery',
        action='store_true',
        help='Disable smart protocol discovery (try all protocols on all devices)'
    )

    # Logging
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    # Output
    parser.add_argument(
        '--output',
        help='Output file path for reports'
    )

    return parser.parse_args()


def run_ics_discovery(config: Config, output_path: str):
    """Run comprehensive ICS network discovery."""
    print_header("🏭 ICS NETWORK DISCOVERY STARTING")
    
    # Display configuration
    print(f"📍 Target subnet: {config.subnet}")
    print(f"🔢 IP addresses to scan: {len(config.get_ip_range())}")
    print(f"🧵 Max threads: {config.MAX_THREADS}")
    print(f"⏱️  Timeout per probe: {config.timeout}s")
    print(f"🛡️  Safe mode: {'✅ Enabled' if config.safe_mode else '❌ Disabled'}")
    print(f"🔥 Intensive mode: {'✅ Enabled' if config.intensive_mode else '❌ Disabled'}")
    print(f"🔍 Scan unreachable: {'✅ Yes' if config.scan_unreachable else '❌ No'}")
    print("=" * 60)
    
    start_time = time.time()
    
    try:
        # Initialize discovery engine
        discovery = NetworkDiscovery(config)
        
        # Run discovery
        devices = discovery.discover_network()
        
        # Calculate statistics
        scan_duration = time.time() - start_time
        scan_rate = len(config.get_ip_range()) / scan_duration if scan_duration > 0 else 0
        
        # Generate report
        print(f"\n📄 Generating comprehensive report...")
        logger = logging.getLogger(__name__)
        logger.info(f"Generating comprehensive report: {output_path}")
        
        reporter = MarkdownReporter(config)
        reporter.generate_report(list(devices.values()), output_path)
        
        # Display results
        print_header("🎉 ICS DISCOVERY COMPLETE")
        print(f"⏱️  Scan duration: {scan_duration:.1f} seconds")
        print(f"🏃 Scan rate: {scan_rate:.1f} IPs/second")
        print(f"📊 Total devices found: {len(devices)}")
        
        # Count device types
        industrial_count = sum(1 for d in devices.values() if 'Industrial' in d.device_type)
        network_count = sum(1 for d in devices.values() if 'Network' in d.device_type)
        snmp_count = sum(1 for d in devices.values() if d.snmp_info)
        modbus_count = sum(1 for d in devices.values() if d.modbus_info)
        ethernet_ip_count = sum(1 for d in devices.values() if d.ethernet_ip_info)
        
        print(f"🏭 Industrial devices: {industrial_count}")
        print(f"🌐 Network infrastructure: {network_count}")
        print(f"📡 SNMP-enabled devices: {snmp_count}")
        print(f"🔧 Modbus devices: {modbus_count}")
        print(f"⚡ EtherNet/IP devices: {ethernet_ip_count}")
        print(f"📄 Report generated: {output_path}")
        print("=" * 60)
        
        # Quick device summary
        responsive_devices = [d for d in devices.values() if d.reachable]
        if responsive_devices:
            print(f"\n🔍 Quick Device Summary:")
            print("IP Address      Hostname             Device Type               Vendor          Open Ports")
            print("-" * 95)
            
            for device in sorted(responsive_devices, key=lambda x: x.ip)[:10]:  # Show first 10
                hostname = (device.hostname[:15] + '...') if len(device.hostname) > 18 else device.hostname
                hostname = hostname or "N/A"
                device_type = (device.device_type[:20] + '...') if len(device.device_type) > 23 else device.device_type
                vendor = (device.vendor[:10] + '...') if len(device.vendor) > 13 else device.vendor
                vendor = vendor or "N/A"
                ports = ', '.join(map(str, device.open_ports[:3]))  # Show first 3 ports
                if len(device.open_ports) > 3:
                    ports += '...'
                ports = ports or "None"
                
                print(f"{device.ip:<15} {hostname:<20} {device_type:<25} {vendor:<15} {ports}")
            
            if len(responsive_devices) > 10:
                print(f"\n... and {len(responsive_devices) - 10} more devices (see full report)")
        
    except KeyboardInterrupt:
        print(f"\n🛑 Scan interrupted by user")
        logger = logging.getLogger(__name__)
        logger.info("Scan interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger = logging.getLogger(__name__)
        logger.error(f"ICS discovery failed: {e}")
        raise


def run_lan_discovery(max_threads: int = 50, auto_select: bool = False):
    """Run basic LAN discovery."""
    print_header("🌐 LAN DISCOVERY")

    scanner = LANScanner()

    # Get network interfaces
    interfaces = scanner.get_network_interfaces()

    if not interfaces:
        print("❌ No network interfaces found.")
        return []

    # Auto-select interface if requested or if only one available
    if auto_select or len(interfaces) == 1:
        # Use the first non-loopback interface
        selected_interface = None
        for interface in interfaces:
            if not interface.network.startswith("127.") and not interface.network.startswith("169.254."):
                selected_interface = interface
                break

        if not selected_interface:
            selected_interface = interfaces[0]  # Fallback to first interface

        print(f"Using network interface: {selected_interface.name} ({selected_interface.network})")
    else:
        # Let user choose interface
        selected_interface = scanner.choose_interface(interfaces)

    if not selected_interface:
        error_icon = get_icon("❌", "[ERROR]")
        print(f"{error_icon} No network selected.")
        return []

    network = selected_interface.network

    # Scan the network
    devices = scanner.scan_network_range(network, max_threads=max_threads)

    # Display results
    print_header("🌐 LAN DISCOVERY COMPLETE")
    print(f"📊 Total devices found: {len(devices)}")

    if devices:
        print(f"\n📋 Device Summary:")
        print("IP Address      Hostname                       Response Time")
        print("-" * 60)

        for device in devices:
            hostname = (device.hostname[:25] + '...') if len(device.hostname) > 28 else device.hostname
            hostname = hostname or "N/A"
            print(f"{device.ip:<15} {hostname:<30} {device.response_time:.2f}s")

    print("=" * 60)
    return devices


def run_network_diagnostics():
    """Run network connectivity diagnostics."""
    print_header("🔧 NETWORK DIAGNOSTICS")
    
    diagnostics = NetworkDiagnostics()
    results = diagnostics.run_comprehensive_diagnostics()
    
    print_header("📊 DIAGNOSTIC RESULTS")
    
    passed_tests = sum(1 for r in results if r.status)
    total_tests = len(results)
    
    print(f"📈 Tests passed: {passed_tests}/{total_tests}")
    print()
    
    for result in results:
        status_icon = "✅" if result.status else "❌"
        status_text = "PASS" if result.status else "FAIL"
        
        print(f"{status_icon} {result.test_name}: {status_text}")
        if result.details:
            print(f"   Details: {result.details}")
        if result.response_time > 0:
            print(f"   Response time: {result.response_time:.2f}s")
        print()
    
    return results


def run_targeted_scan(target: str = None, duration: int = 5, update_interval: int = 2, snmp_community: str = "public"):
    """Run targeted device analysis."""
    print_header("🎯 TARGETED SCAN")

    # Get target from user if not provided
    if not target:
        target = input("Enter target IP address or hostname: ").strip()

        if not target:
            print("❌ No target specified.")
            return

        # Get scan parameters interactively
        try:
            duration = int(input("Enter scan duration in minutes [5]: ").strip() or "5")
            update_interval = int(input("Enter update interval in seconds [2]: ").strip() or "2")
            snmp_community = input("Enter SNMP community string [public]: ").strip() or "public"
        except ValueError:
            print("❌ Invalid input. Using default values.")
            duration = 5
            update_interval = 2
            snmp_community = "public"

    # Validate target
    if not (validate_ip(target) or target):
        print("❌ Invalid target specified.")
        return
    
    print(f"\n{get_icon('⚙️', '[SETTINGS]')} Scan Configuration:")
    print(f"Target: {target}")
    print(f"Duration: {duration} minutes")
    print(f"Update Interval: {update_interval} seconds")
    print(f"SNMP Community: {snmp_community}")
    
    try:
        print(f"\n{get_icon('🚀', '[START]')} Starting targeted scan...")
        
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
        
        check_icon = get_icon("✅", "[COMPLETE]")
        print(f"\n{check_icon} Targeted scan complete!")
        print(f"Report saved to: {report_filename}")
        
        print(f"\n{get_icon('📊', '[SUMMARY]')} Quick Summary:")
        print(f"  Status: {metrics.status}")
        print(f"  Success Rate: {metrics.success_rate:.1f}%")
        print(f"  Average Ping: {metrics.average_ping_time:.1f}ms")
        print(f"  Open Ports: {len(metrics.open_ports)}")
        print(f"  Services: {len(metrics.detected_services)}")
        
    except KeyboardInterrupt:
        print(f"\n\n{get_icon('⏹️', '[STOPPED]')} Scan stopped by user")
    except Exception as e:
        print(f"\n❌ Error during targeted scan: {e}")


def run_interactive_mode():
    """Run interactive menu-driven interface."""
    print_header("🎯 ICS NETWORK DISCOVERY TOOL")
    
    target_icon = get_icon("🎯", "[TARGET]")
    print(f"\n{target_icon} Welcome! This tool helps you discover industrial devices on your network.")
    print("   Choose from the options below to get started:\n")
    
    while True:
        print("1. 🏭 ICS Discovery - Comprehensive industrial device discovery")
        print("2. 🌐 LAN Discovery - Basic network device discovery")
        print("3. 🔧 Network Diagnostics - Test network connectivity")
        print("4. 🎯 Targeted Scan - Analyze a specific device")
        print("5. ❓ Help & Examples - Show usage examples")
        print("6. 🚪 Exit")
        
        try:
            choice = input("\nSelect an option (1-6): ").strip()
            
            if choice == "1":
                # ICS Discovery
                subnet = input("\nEnter target subnet (e.g., 192.168.1.0/24): ").strip()
                
                if not subnet:
                    # Try to detect local networks
                    networks = get_local_networks()
                    if networks:
                        print(f"\nDetected local networks: {', '.join(networks[:3])}")
                        subnet = input(f"Use detected network [{networks[0]}] or enter custom: ").strip() or networks[0]
                    else:
                        print("❌ No subnet specified and none detected.")
                        continue
                
                if not validate_subnet(subnet):
                    print("❌ Invalid subnet format.")
                    continue
                
                # Get additional parameters
                snmp_community = input("SNMP community string [public]: ").strip() or "public"
                timeout = int(input("Timeout in seconds [3]: ").strip() or "3")
                threads = int(input("Max threads [50]: ").strip() or "50")
                
                # Scan mode selection
                print("\nSelect scan mode:")
                print("1. Standard (recommended)")
                print("2. Intensive (comprehensive)")
                print("3. Safe (non-intrusive)")
                
                mode_choice = input("Select scan mode [1]: ").strip() or "1"
                safe_mode = mode_choice == "3"
                intensive_mode = mode_choice == "2"
                
                try:
                    config = Config(
                        subnet=subnet,
                        snmp_community=snmp_community,
                        timeout=timeout,
                        MAX_THREADS=threads,
                        safe_mode=safe_mode,
                        intensive_mode=intensive_mode,
                        smart_protocol_discovery=True
                    )
                    
                    output_path = f"./reports/ics_discovery_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
                    run_ics_discovery(config, output_path)
                    
                except Exception as e:
                    print(f"❌ Error: {e}")
            
            elif choice == "2":
                # LAN Discovery
                threads = int(input("\nMax threads [50]: ").strip() or "50")
                run_lan_discovery(threads)
            
            elif choice == "3":
                # Network Diagnostics
                run_network_diagnostics()
            
            elif choice == "4":
                # Targeted Scan
                run_targeted_scan()
            
            elif choice == "5":
                # Help & Examples
                show_help_and_examples()
            
            elif choice == "6":
                # Exit
                print("\n👋 Thank you for using ICS Network Discovery Tool!")
                break
            
            else:
                print("❌ Invalid choice. Please select 1-6.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except ValueError:
            print("❌ Invalid input. Please enter a number.")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")


def show_help_and_examples():
    """Show help and usage examples."""
    print_header("❓ HELP & EXAMPLES")
    
    print("""
🎯 USAGE EXAMPLES:

1. Basic ICS Discovery:
   python main.py --mode ics --subnet 192.168.1.0/24

2. Fast LAN Scan:
   python main.py --mode lan --threads 100

3. Safe Mode Scanning:
   python main.py --mode ics --subnet 10.0.0.0/24 --safe-mode

4. Intensive Industrial Scan:
   python main.py --mode ics --subnet 192.168.0.0/16 --intensive-mode --threads 200

5. Custom SNMP Community:
   python main.py --mode ics --subnet 172.16.0.0/24 --snmp-community private

6. Network Diagnostics:
   python main.py --mode diagnostics

7. Targeted Device Analysis:
   python main.py --mode targeted

8. Scan Unreachable Devices:
   python main.py --mode ics --subnet 192.168.1.0/24 --scan-unreachable

🔧 SCAN MODES:

• Standard Mode: Balanced scanning with smart protocol detection
• Safe Mode: Non-intrusive scanning, minimal network impact
• Intensive Mode: Comprehensive scanning, maximum device discovery

📊 OUTPUT:

• Reports are saved to ./reports/ directory
• Logs are saved to ./logs/ directory
• All reports are in Markdown format for easy viewing

🛡️ SAFETY:

• All scans are read-only and non-intrusive by default
• Safe mode provides additional protection for production environments
• Tool respects network timeouts and rate limits

For more information, visit: https://github.com/your-repo/ics-discovery-tool
    """)


def detect_local_network():
    """Detect local network automatically."""
    try:
        networks = get_local_networks()
        return networks[0] if networks else None
    except Exception:
        return None


def main():
    """Main entry point."""
    try:
        args = parse_arguments()
        
        # Setup logging
        logger = setup_logging(args.verbose)
        logger.info("ICS Network Discovery Tool starting")
        
        if args.mode == 'interactive':
            run_interactive_mode()
        
        elif args.mode == 'ics':
            if not args.subnet:
                print("❌ Error: ICS discovery mode requires --subnet parameter")
                print("Example: python main.py --mode ics --subnet 192.168.1.0/24")
                sys.exit(1)
            
            # Create configuration
            config = Config(
                subnet=args.subnet,
                snmp_community=args.snmp_community,
                timeout=args.timeout,
                safe_mode=args.safe_mode,
                intensive_mode=args.intensive_mode,
                MAX_THREADS=args.threads,
                scan_unreachable=args.scan_unreachable,
                smart_protocol_discovery=not args.disable_smart_discovery
            )
            
            # Determine output path
            if args.output:
                output_path = args.output
            else:
                ensure_directory("./reports")
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_path = f"./reports/ics_discovery_{timestamp}.md"
            
            run_ics_discovery(config, output_path)
        
        elif args.mode == 'lan':
            run_lan_discovery(args.threads, auto_select=True)

        elif args.mode == 'diagnostics':
            logger.info("Starting network diagnostics")
            run_network_diagnostics()

        elif args.mode == 'targeted':
            # For targeted mode from command line, we need a target
            print("❌ Error: Targeted mode requires interactive input")
            print("Use interactive mode: python main.py")
            sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n🛑 Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        logger = logging.getLogger(__name__)
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()