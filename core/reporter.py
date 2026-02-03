"""
Enhanced report generation module for ICS Network Discovery Tool.
Generates comprehensive markdown reports with detailed device information.
"""

import logging
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from .config import Config
from .scanner import Device
from .utils import ensure_directory, format_duration


class MarkdownReporter:
    """Enhanced markdown report generator for network discovery results."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def generate_report(self, devices: List[Device], output_path: str):
        """Generate comprehensive markdown report."""
        self.logger.info(f"Generating enhanced report with {len(devices)} devices")
        
        # Ensure output directory exists
        ensure_directory(Path(output_path).parent)
        
        report_content = self._build_report_content(devices)
        
        # Write report to file
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            self.logger.info(f"Report written to {output_path}")
        except Exception as e:
            self.logger.error(f"Failed to write report: {e}")
            raise
    
    def _build_report_content(self, devices: List[Device]) -> str:
        """Build the complete report content."""
        # Filter devices by type
        responsive_devices = [d for d in devices if d.reachable]
        industrial_devices = [d for d in devices if self._is_industrial_device(d)]
        protocol_stats = self._calculate_protocol_statistics(devices)
        vendor_stats = self._calculate_vendor_statistics(devices)
        
        # Build report sections
        content = []
        content.append(self._build_header())
        content.append(self._build_executive_summary(devices, responsive_devices, industrial_devices))
        content.append(self._build_network_overview(devices))
        content.append(self._build_industrial_devices_section(industrial_devices))
        content.append(self._build_all_devices_section(devices))
        content.append(self._build_protocol_analysis(protocol_stats))
        content.append(self._build_vendor_analysis(vendor_stats))
        content.append(self._build_security_recommendations())
        content.append(self._build_appendix())
        
        return '\n\n'.join(content)
    
    def _build_header(self) -> str:
        """Build report header."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        return f"""# ICS Network Discovery Report

**Generated:** {timestamp}  
**Target Network:** {self.config.subnet}  
**Scan Mode:** {'Safe Mode' if self.config.safe_mode else 'Standard Mode'}  
**Tool:** ICS Network Discovery Tool v2.0

---"""
    
    def _build_executive_summary(self, all_devices: List[Device], responsive_devices: List[Device], industrial_devices: List[Device]) -> str:
        """Build executive summary section."""
        total_scanned = len(self.config.get_ip_range())
        total_found = len(all_devices)
        total_responsive = len(responsive_devices)
        total_industrial = len(industrial_devices)
        
        # Calculate percentages
        response_rate = (total_responsive / total_scanned * 100) if total_scanned > 0 else 0
        industrial_rate = (total_industrial / total_responsive * 100) if total_responsive > 0 else 0
        
        return f"""## Executive Summary

### Key Findings
- **Total IP addresses scanned:** {total_scanned:,}
- **Total devices discovered:** {total_found}
- **Responsive devices:** {total_responsive} ({response_rate:.1f}% response rate)
- **Industrial devices identified:** {total_industrial} ({industrial_rate:.1f}% of responsive devices)

### Network Health
- **Network responsiveness:** {'Good' if response_rate > 80 else 'Moderate' if response_rate > 50 else 'Poor'}
- **Industrial device presence:** {'High' if industrial_rate > 20 else 'Moderate' if industrial_rate > 5 else 'Low'}

### Risk Assessment
{self._assess_security_risks(all_devices)}"""
    
    def _build_network_overview(self, devices: List[Device]) -> str:
        """Build network overview section."""
        device_types = {}
        os_distribution = {}
        port_stats = {}
        
        for device in devices:
            # Count device types
            device_type = device.device_type or "Unknown"
            device_types[device_type] = device_types.get(device_type, 0) + 1
            
            # Count OS distribution
            os_guess = device.os_guess or "Unknown"
            os_distribution[os_guess] = os_distribution.get(os_guess, 0) + 1
            
            # Count open ports
            for port in device.open_ports:
                port_stats[port] = port_stats.get(port, 0) + 1
        
        # Build device types table
        device_types_table = "| Device Type | Count |\n|-------------|-------|\n"
        for device_type, count in sorted(device_types.items(), key=lambda x: x[1], reverse=True):
            device_types_table += f"| {device_type} | {count} |\n"
        
        # Build OS distribution table
        os_table = "| Operating System | Count |\n|------------------|-------|\n"
        for os_name, count in sorted(os_distribution.items(), key=lambda x: x[1], reverse=True):
            os_table += f"| {os_name} | {count} |\n"
        
        # Build top ports table
        top_ports = sorted(port_stats.items(), key=lambda x: x[1], reverse=True)[:10]
        ports_table = "| Port | Service | Count |\n|------|---------|-------|\n"
        for port, count in top_ports:
            service = self._get_service_name(port)
            ports_table += f"| {port} | {service} | {count} |\n"
        
        return f"""## Network Overview

### Device Type Distribution
{device_types_table}

### Operating System Distribution
{os_table}

### Most Common Open Ports
{ports_table}"""
    
    def _build_industrial_devices_section(self, industrial_devices: List[Device]) -> str:
        """Build industrial devices section."""
        if not industrial_devices:
            return """## Industrial Devices

No industrial devices were identified in this scan."""
        
        # Group by protocol
        protocol_groups = {}
        for device in industrial_devices:
            for protocol in device.protocols:
                if protocol not in protocol_groups:
                    protocol_groups[protocol] = []
                protocol_groups[protocol].append(device)
        
        content = ["## Industrial Devices"]
        content.append(f"**Total Industrial Devices:** {len(industrial_devices)}")
        content.append("")
        
        # Protocol-specific sections
        for protocol, devices in protocol_groups.items():
            content.append(f"### {protocol} Devices ({len(devices)})")
            content.append("")
            
            # Build table for this protocol
            table_header = "| IP Address | Hostname | Device Type | Vendor | Open Ports |"
            table_separator = "|------------|----------|-------------|--------|------------|"
            content.append(table_header)
            content.append(table_separator)
            
            for device in devices:
                hostname = device.hostname or "N/A"
                device_type = device.device_type or "Unknown"
                vendor = device.vendor or "Unknown"
                ports = ", ".join(map(str, device.open_ports[:5]))  # Show first 5 ports
                if len(device.open_ports) > 5:
                    ports += "..."
                
                content.append(f"| {device.ip} | {hostname} | {device_type} | {vendor} | {ports} |")
            
            content.append("")
        
        return "\n".join(content)
    
    def _build_all_devices_section(self, devices: List[Device]) -> str:
        """Build complete device inventory section."""
        if not devices:
            return """## Complete Device Inventory

No devices were discovered in this scan."""
        
        content = ["## Complete Device Inventory"]
        content.append(f"**Total Devices:** {len(devices)}")
        content.append("")
        
        # Build comprehensive table
        table_header = "| IP Address | Hostname | MAC Address | Vendor | Device Type | OS | Open Ports | Protocols |"
        table_separator = "|------------|----------|-------------|--------|-------------|----|-----------|-----------| "
        content.append(table_header)
        content.append(table_separator)
        
        for device in sorted(devices, key=lambda d: d.ip):
            hostname = device.hostname or "N/A"
            mac = device.mac or "N/A"
            vendor = device.vendor or "Unknown"
            device_type = device.device_type or "Unknown"
            os_guess = device.os_guess or "Unknown"
            
            # Format open ports (show first 5)
            ports = ", ".join(map(str, device.open_ports[:5]))
            if len(device.open_ports) > 5:
                ports += f" (+{len(device.open_ports) - 5} more)"
            ports = ports or "None"
            
            # Format protocols
            protocols = ", ".join(device.protocols) or "None"
            
            content.append(f"| {device.ip} | {hostname} | {mac} | {vendor} | {device_type} | {os_guess} | {ports} | {protocols} |")
        
        return "\n".join(content)
    
    def _build_protocol_analysis(self, protocol_stats: Dict[str, int]) -> str:
        """Build protocol analysis section."""
        if not protocol_stats:
            return """## Protocol Analysis

No industrial protocols were detected in this scan."""
        
        content = ["## Protocol Analysis"]
        content.append("")
        
        # Build protocol statistics table
        table_header = "| Protocol | Device Count | Description |"
        table_separator = "|----------|--------------|-------------|"
        content.append(table_header)
        content.append(table_separator)
        
        protocol_descriptions = {
            "SNMP": "Simple Network Management Protocol - Network management",
            "Modbus": "Modbus TCP - Industrial communication protocol",
            "EtherNet/IP": "EtherNet/IP - Industrial Ethernet protocol",
            "BACnet": "BACnet - Building automation protocol",
            "S7": "Siemens S7 - PLC communication protocol",
            "OPC UA": "OPC Unified Architecture - Industrial interoperability standard",
            "DNP3": "Distributed Network Protocol - SCADA communication",
            "HART-IP": "Highway Addressable Remote Transducer over IP"
        }
        
        for protocol, count in sorted(protocol_stats.items(), key=lambda x: x[1], reverse=True):
            description = protocol_descriptions.get(protocol, "Industrial protocol")
            content.append(f"| {protocol} | {count} | {description} |")
        
        return "\n".join(content)
    
    def _build_vendor_analysis(self, vendor_stats: Dict[str, int]) -> str:
        """Build vendor analysis section."""
        if not vendor_stats:
            return """## Vendor Analysis

No vendor information was available from the discovered devices."""
        
        content = ["## Vendor Analysis"]
        content.append("")
        
        # Build vendor statistics table
        table_header = "| Vendor | Device Count | Market Presence |"
        table_separator = "|--------|--------------|-----------------|"
        content.append(table_header)
        content.append(table_separator)
        
        total_devices = sum(vendor_stats.values())
        
        for vendor, count in sorted(vendor_stats.items(), key=lambda x: x[1], reverse=True):
            if vendor == "Unknown":
                continue
            percentage = (count / total_devices * 100) if total_devices > 0 else 0
            market_presence = "High" if percentage > 20 else "Medium" if percentage > 10 else "Low"
            content.append(f"| {vendor} | {count} | {market_presence} ({percentage:.1f}%) |")
        
        return "\n".join(content)
    
    def _build_security_recommendations(self) -> str:
        """Build security recommendations section."""
        return """## Security Recommendations

### Network Segmentation
- **Implement network segmentation** to isolate industrial devices from corporate networks
- **Use VLANs** to separate different types of industrial equipment
- **Deploy firewalls** between network segments with strict access control rules

### Access Control
- **Change default passwords** on all industrial devices
- **Implement strong authentication** mechanisms where possible
- **Use role-based access control** to limit user privileges
- **Regularly audit user accounts** and remove unused accounts

### Monitoring and Logging
- **Deploy network monitoring** tools to detect unusual traffic patterns
- **Enable logging** on all industrial devices that support it
- **Implement SIEM solutions** to correlate security events
- **Set up alerts** for unauthorized access attempts

### Patch Management
- **Maintain an inventory** of all industrial devices and their firmware versions
- **Establish a patch management process** for industrial systems
- **Test patches** in a non-production environment before deployment
- **Consider compensating controls** for devices that cannot be patched

### Protocol Security
- **Disable unnecessary services** and protocols on industrial devices
- **Use encrypted protocols** where available (e.g., secure versions of industrial protocols)
- **Implement protocol filtering** at network boundaries
- **Monitor for protocol anomalies** that might indicate attacks"""
    
    def _build_appendix(self) -> str:
        """Build appendix section."""
        return f"""## Appendix

### Scan Configuration
- **Target Network:** {self.config.subnet}
- **Scan Mode:** {'Safe Mode' if self.config.safe_mode else 'Standard Mode'}
- **Intensive Mode:** {'Enabled' if self.config.intensive_mode else 'Disabled'}
- **Smart Protocol Discovery:** {'Enabled' if self.config.smart_protocol_discovery else 'Disabled'}
- **Max Threads:** {self.config.MAX_THREADS}
- **Timeout:** {self.config.timeout} seconds
- **SNMP Community:** {self.config.snmp_community}

### Port Ranges Scanned
- **Common Ports:** {', '.join(map(str, self.config.COMMON_PORTS[:10]))}{'...' if len(self.config.COMMON_PORTS) > 10 else ''}
- **Industrial Ports:** {', '.join(map(str, self.config.INDUSTRIAL_PORTS[:10]))}{'...' if len(self.config.INDUSTRIAL_PORTS) > 10 else ''}

### Disclaimer
This report is generated by an automated network discovery tool. The information provided should be verified manually and used in conjunction with other security assessment methods. The tool performs read-only operations and does not modify any device configurations."""
    
    def _is_industrial_device(self, device: Device) -> bool:
        """Determine if a device is an industrial device."""
        # Check for industrial protocols
        if device.protocols:
            industrial_protocols = ["Modbus", "EtherNet/IP", "BACnet", "S7", "OPC UA", "DNP3", "HART-IP"]
            if any(proto in device.protocols for proto in industrial_protocols):
                return True
        
        # Check for industrial ports
        industrial_ports = set(device.open_ports) & set(self.config.INDUSTRIAL_PORTS)
        if industrial_ports:
            return True
        
        # Check device type
        if device.device_type and "Industrial" in device.device_type:
            return True
        
        return False
    
    def _calculate_protocol_statistics(self, devices: List[Device]) -> Dict[str, int]:
        """Calculate protocol usage statistics."""
        protocol_stats = {}
        
        for device in devices:
            for protocol in device.protocols:
                protocol_stats[protocol] = protocol_stats.get(protocol, 0) + 1
        
        return protocol_stats
    
    def _calculate_vendor_statistics(self, devices: List[Device]) -> Dict[str, int]:
        """Calculate vendor distribution statistics."""
        vendor_stats = {}
        
        for device in devices:
            vendor = device.vendor or "Unknown"
            vendor_stats[vendor] = vendor_stats.get(vendor, 0) + 1
        
        return vendor_stats
    
    def _assess_security_risks(self, devices: List[Device]) -> str:
        """Assess security risks based on discovered devices."""
        risks = []
        
        # Check for devices with many open ports
        high_port_devices = [d for d in devices if len(d.open_ports) > 10]
        if high_port_devices:
            risks.append(f"**High Port Exposure:** {len(high_port_devices)} devices have more than 10 open ports")
        
        # Check for industrial devices on network
        industrial_devices = [d for d in devices if self._is_industrial_device(d)]
        if industrial_devices:
            risks.append(f"**Industrial Exposure:** {len(industrial_devices)} industrial devices detected")
        
        # Check for common vulnerable ports
        vulnerable_ports = [21, 23, 135, 139, 445]
        devices_with_vulnerable_ports = []
        for device in devices:
            if any(port in device.open_ports for port in vulnerable_ports):
                devices_with_vulnerable_ports.append(device)
        
        if devices_with_vulnerable_ports:
            risks.append(f"**Vulnerable Services:** {len(devices_with_vulnerable_ports)} devices have potentially vulnerable services")
        
        if not risks:
            return "- **Overall Risk Level:** Low - No significant security risks identified"
        
        risk_level = "High" if len(risks) > 2 else "Medium" if len(risks) > 1 else "Low"
        risk_summary = f"- **Overall Risk Level:** {risk_level}\n"
        
        for risk in risks:
            risk_summary += f"- {risk}\n"
        
        return risk_summary.strip()
    
    def _get_service_name(self, port: int) -> str:
        """Get service name for a port."""
        service_map = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
            80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP",
            443: "HTTPS", 993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1521: "Oracle",
            3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 8080: "HTTP-Alt",
            102: "S7/IEC61850", 161: "SNMP", 502: "Modbus", 1089: "Foundation Fieldbus",
            4840: "OPC UA", 5094: "HART-IP", 20000: "DNP3", 44818: "EtherNet/IP", 47808: "BACnet"
        }
        
        return service_map.get(port, "Unknown")