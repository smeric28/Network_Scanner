"""
Consolidated scanner module for ICS Network Discovery Tool.
Contains all scanning functionality including network discovery, LAN scanning, and targeted scanning.
"""

import logging
import socket
import struct
import threading
import time
import re
import subprocess
import platform
import sys
import json
import ipaddress
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from .config import Config
from .utils import (
    ProgressTracker, ping_host, resolve_hostname, test_port, 
    get_icon, print_header, print_section, format_duration
)

# Optional imports with graceful fallback
try:
    from scapy.all import ARP, Ether, srp, ICMP, IP, sr1, TCP, UDP, Raw
    # Try to import LLDP and CDP, but don't fail if they're not available
    try:
        from scapy.all import LLDP, CDP
        LLDP_CDP_AVAILABLE = True
    except ImportError:
        LLDP_CDP_AVAILABLE = False
    SCAPY_AVAILABLE = True
except (ImportError, KeyboardInterrupt, Exception) as e:
    # Handle any scapy loading issues (including Windows WinPcap issues and user interrupts)
    print(f"Warning: Scapy failed to load ({type(e).__name__}: {e}). Some features will be limited.")
    SCAPY_AVAILABLE = False
    LLDP_CDP_AVAILABLE = False

try:
    from pysnmp.hlapi import *
    PYSNMP_AVAILABLE = True
except ImportError:
    PYSNMP_AVAILABLE = False

try:
    from pymodbus.client.sync import ModbusTcpClient
    from pymodbus.exceptions import ModbusException
    PYMODBUS_AVAILABLE = True
except ImportError:
    PYMODBUS_AVAILABLE = False


@dataclass
class Device:
    """Represents a discovered network device."""
    ip: str
    hostname: str = ""
    mac: str = ""
    vendor: str = ""
    device_type: str = "Unknown"
    os_guess: str = ""
    open_ports: List[int] = field(default_factory=list)
    services: Dict[int, str] = field(default_factory=dict)
    protocols: List[str] = field(default_factory=list)
    snmp_info: Dict[str, Any] = field(default_factory=dict)
    modbus_info: Dict[str, Any] = field(default_factory=dict)
    ethernet_ip_info: Dict[str, Any] = field(default_factory=dict)
    bacnet_info: Dict[str, Any] = field(default_factory=dict)
    s7_info: Dict[str, Any] = field(default_factory=dict)
    opc_ua_info: Dict[str, Any] = field(default_factory=dict)
    web_info: Dict[str, Any] = field(default_factory=dict)
    response_time: float = 0.0
    reachable: bool = False
    last_seen: str = ""


@dataclass
class NetworkInterface:
    """Represents a network interface."""
    name: str
    ip: str
    netmask: str
    network: str


@dataclass
class LANDevice:
    """Represents a discovered LAN device."""
    ip: str
    hostname: str = ""
    mac: str = ""
    vendor: str = ""
    response_time: float = 0.0


@dataclass
class DiagnosticResult:
    """Represents a diagnostic test result."""
    test_name: str
    status: bool
    details: str = ""
    response_time: float = 0.0


@dataclass
class PerformanceMetrics:
    """Performance metrics for targeted scanning."""
    target: str = ""
    status: str = "UNKNOWN"
    ping_success_count: int = 0
    ping_total_count: int = 0
    ping_times: List[float] = field(default_factory=list)
    open_ports: List[int] = field(default_factory=list)
    detected_services: Dict[int, str] = field(default_factory=dict)
    ttl: Optional[int] = None
    os_guess: str = ""
    snmp_info: Dict[str, Any] = field(default_factory=dict)
    scan_start_time: Optional[datetime] = None
    scan_end_time: Optional[datetime] = None
    
    @property
    def success_rate(self) -> float:
        """Calculate ping success rate as percentage."""
        if self.ping_total_count == 0:
            return 0.0
        return (self.ping_success_count / self.ping_total_count) * 100
    
    @property
    def average_ping_time(self) -> float:
        """Calculate average ping time."""
        if not self.ping_times:
            return 0.0
        return statistics.mean(self.ping_times)


class NetworkDiscovery:
    """Enhanced network discovery for industrial control systems."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.devices: Dict[str, Device] = {}
        self.lock = threading.Lock()
        self.progress = None
        
    def discover_network(self) -> Dict[str, Device]:
        """Main discovery orchestration method."""
        self.logger.info("Starting enhanced OT network discovery")
        
        ip_range = self.config.get_ip_range()
        self.logger.info(f"Scanning {len(ip_range)} IP addresses")
        
        if not ip_range:
            self.logger.error("No valid IP range found")
            return {}
        
        # Initialize progress tracker
        self.progress = ProgressTracker(len(ip_range), "OT Discovery (standard)")
        
        # Phase 1: ARP scan for MAC addresses and live hosts
        if SCAPY_AVAILABLE:
            print("🔍 Performing ARP scan for MAC addresses and live hosts...")
            self._enhanced_arp_scan(ip_range)
            self.logger.info(f"ARP scan found {len([d for d in self.devices.values() if d.reachable])} live devices")
        
        # Phase 2: Network topology discovery
        if LLDP_CDP_AVAILABLE:
            print("🌐 Discovering network topology (LLDP/CDP)...")
            self._discover_network_topology()
            self.logger.info("Network topology discovery completed")
        
        # Phase 3: Standard device discovery
        print(f"🚀 Starting standard device discovery on {len(ip_range)} addresses...")
        self._discover_devices_parallel(ip_range)
        
        print(f"\n✅ Discovery completed - found {len(self.devices)} devices")
        return self.devices
    
    def _enhanced_arp_scan(self, ip_range: List[str]):
        """Enhanced ARP scan using Scapy."""
        if not SCAPY_AVAILABLE:
            return
        
        try:
            # Create ARP request for the entire subnet
            network = ipaddress.IPv4Network(self.config.subnet, strict=False)
            arp_request = ARP(pdst=str(network))
            broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
            arp_request_broadcast = broadcast / arp_request
            
            # Send ARP request and receive response
            answered_list = srp(arp_request_broadcast, timeout=2, verbose=False)[0]
            
            # Process responses
            for element in answered_list:
                ip = element[1].psrc
                mac = element[1].hwsrc
                
                if ip not in self.devices:
                    self.devices[ip] = Device(ip=ip)
                
                self.devices[ip].mac = mac
                self.devices[ip].vendor = self.config.get_vendor_from_mac(mac)
                self.devices[ip].reachable = True
                self.devices[ip].last_seen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
        except Exception as e:
            self.logger.error(f"ARP scan failed: {e}")
    
    def _discover_network_topology(self):
        """Discover network topology using LLDP and CDP."""
        if not LLDP_CDP_AVAILABLE:
            return
        
        # This is a placeholder for LLDP/CDP discovery
        # Implementation would depend on specific network requirements
        pass
    
    def _discover_devices_parallel(self, ip_range: List[str]):
        """Discover devices using parallel processing."""
        with ThreadPoolExecutor(max_workers=self.config.MAX_THREADS) as executor:
            # Submit discovery tasks
            future_to_ip = {
                executor.submit(self._discover_single_device, ip): ip
                for ip in ip_range
            }
            
            # Process results as they complete
            for future in as_completed(future_to_ip):
                ip = future_to_ip[future]
                try:
                    device = future.result()
                    if device:
                        with self.lock:
                            self.devices[ip] = device
                except Exception as e:
                    self.logger.error(f"Error discovering device {ip}: {e}")
                finally:
                    self.progress.update(1)
    
    def _discover_single_device(self, ip: str) -> Optional[Device]:
        """Discover a single device comprehensively."""
        device = self.devices.get(ip, Device(ip=ip))
        
        # Test basic connectivity
        is_reachable, response_time = ping_host(ip, self.config.timeout)
        device.reachable = is_reachable
        device.response_time = response_time
        
        if not device.reachable and not self.config.scan_unreachable:
            return device
        
        # Resolve hostname
        if not device.hostname:
            device.hostname = resolve_hostname(ip)
        
        # Port scanning
        device.open_ports = self._scan_ports(ip)
        
        # Service detection
        device.services = self._detect_services(ip, device.open_ports)
        
        # Protocol-specific discovery
        if self.config.smart_protocol_discovery:
            self._smart_protocol_discovery(device)
        else:
            self._full_protocol_discovery(device)
        
        # Device classification
        device.device_type = self._classify_device_type(device)
        device.os_guess = self._fingerprint_os(device)
        
        device.last_seen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return device
    
    def _scan_ports(self, ip: str) -> List[int]:
        """Scan ports on a device."""
        open_ports = []
        ports_to_scan = self.config.COMMON_PORTS + self.config.INDUSTRIAL_PORTS
        
        if self.config.intensive_mode:
            ports_to_scan = self.config.get_all_ports()
        
        for port in ports_to_scan:
            if test_port(ip, port, self.config.PORT_SCAN_TIMEOUT):
                open_ports.append(port)
        
        return sorted(open_ports)
    
    def _detect_services(self, ip: str, ports: List[int]) -> Dict[int, str]:
        """Detect services running on open ports."""
        services = {}
        
        for port in ports:
            try:
                service = self._identify_service(ip, port)
                if service:
                    services[port] = service
            except Exception as e:
                self.logger.debug(f"Service detection failed for {ip}:{port}: {e}")
        
        return services
    
    def _identify_service(self, ip: str, port: int) -> str:
        """Identify service running on a specific port."""
        # Common service mappings
        service_map = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
            80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP",
            443: "HTTPS", 993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1521: "Oracle",
            3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 8080: "HTTP-Alt",
            # Industrial services
            102: "S7/IEC61850", 161: "SNMP", 502: "Modbus", 1089: "Foundation Fieldbus",
            4840: "OPC UA", 5094: "HART-IP", 20000: "DNP3", 44818: "EtherNet/IP", 47808: "BACnet"
        }
        
        if port in service_map:
            return service_map[port]
        
        # Try banner grabbing for unknown services
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(self.config.BANNER_GRAB_TIMEOUT)
                sock.connect((ip, port))
                
                # Send HTTP request for web services
                if port in [80, 443, 8080, 8443]:
                    sock.send(b"GET / HTTP/1.1\r\nHost: " + ip.encode() + b"\r\n\r\n")

                banner = sock.recv(1024).decode('utf-8', errors='ignore')

                # Analyze banner for service identification
                if 'HTTP' in banner:
                    return "HTTP"
                elif 'SSH' in banner:
                    return "SSH"
                elif 'FTP' in banner:
                    return "FTP"
                elif 'SMTP' in banner:
                    return "SMTP"
                else:
                    return "Unknown"

        except Exception:
            return "Unknown"

    def choose_interface(self, interfaces: List[NetworkInterface]) -> Optional[NetworkInterface]:
        """Allow user to choose from available network interfaces."""
        if not interfaces:
            print("No network interfaces found.")
            return None

        # If only one interface, use it automatically
        if len(interfaces) == 1:
            selected = interfaces[0]
            print(f"Using network interface: {selected.name} ({selected.network})")
            return selected

        print_header("NETWORK INTERFACE SELECTION")
        print(f"{get_icon('📡', '[ANTENNA]')} Available Network Interfaces:\n")

        for idx, interface in enumerate(interfaces):
            print(f"{idx + 1}: {interface.name}")
            print(f"   {get_icon('🌐', '[IP]')} IP Address: {interface.ip}")
            print(f"   {get_icon('🔗', '[NET]')} Network: {interface.network}")
            print(f"   {get_icon('🎭', '[MASK]')} Subnet Mask: {interface.netmask}\n")

        try:
            choice = input(f"Select interface (1-{len(interfaces)}) or 'q' to quit: ").strip()

            if choice.lower() == 'q':
                return None

            idx = int(choice) - 1

            if 0 <= idx < len(interfaces):
                selected = interfaces[idx]
                print(f"{get_icon('✅', '[SELECTED]')} Selected: {selected.name} ({selected.network})")
                return selected
            else:
                print("Invalid selection.")
                return None

        except (ValueError, KeyboardInterrupt):
            return None
            return "Unknown"
    
    def _smart_protocol_discovery(self, device: Device):
        """Smart protocol discovery based on open ports."""
        # Only test protocols when relevant ports are open
        if self.config.SNMP_PORT in device.open_ports and PYSNMP_AVAILABLE:
            device.snmp_info = self._discover_snmp(device.ip)
            if device.snmp_info:
                device.protocols.append("SNMP")
        
        if self.config.MODBUS_PORT in device.open_ports and PYMODBUS_AVAILABLE:
            device.modbus_info = self._discover_modbus(device.ip)
            if device.modbus_info:
                device.protocols.append("Modbus")
        
        if self.config.ETHERNET_IP_PORT in device.open_ports:
            device.ethernet_ip_info = self._discover_ethernet_ip(device.ip)
            if device.ethernet_ip_info:
                device.protocols.append("EtherNet/IP")
        
        if self.config.BACNET_PORT in device.open_ports:
            device.bacnet_info = self._discover_bacnet(device.ip)
            if device.bacnet_info:
                device.protocols.append("BACnet")
        
        if self.config.S7_PORT in device.open_ports:
            device.s7_info = self._discover_s7(device.ip)
            if device.s7_info:
                device.protocols.append("S7")
        
        if self.config.OPC_UA_PORT in device.open_ports:
            device.opc_ua_info = self._discover_opc_ua(device.ip)
            if device.opc_ua_info:
                device.protocols.append("OPC UA")
        
        # Web services discovery
        web_ports = [80, 443, 8080, 8443]
        if any(port in device.open_ports for port in web_ports):
            device.web_info = self._discover_web_services(device.ip, device.open_ports)
    
    def _full_protocol_discovery(self, device: Device):
        """Full protocol discovery regardless of open ports."""
        # Test all protocols regardless of port status
        if PYSNMP_AVAILABLE:
            device.snmp_info = self._discover_snmp(device.ip)
            if device.snmp_info:
                device.protocols.append("SNMP")
        
        if PYMODBUS_AVAILABLE:
            device.modbus_info = self._discover_modbus(device.ip)
            if device.modbus_info:
                device.protocols.append("Modbus")
        
        device.ethernet_ip_info = self._discover_ethernet_ip(device.ip)
        if device.ethernet_ip_info:
            device.protocols.append("EtherNet/IP")
        
        device.bacnet_info = self._discover_bacnet(device.ip)
        if device.bacnet_info:
            device.protocols.append("BACnet")
        
        device.s7_info = self._discover_s7(device.ip)
        if device.s7_info:
            device.protocols.append("S7")
        
        device.opc_ua_info = self._discover_opc_ua(device.ip)
        if device.opc_ua_info:
            device.protocols.append("OPC UA")
        
        device.web_info = self._discover_web_services(device.ip, device.open_ports)
    
    def _discover_snmp(self, ip: str) -> Dict[str, Any]:
        """Discover SNMP information."""
        if not PYSNMP_AVAILABLE:
            return {}
        
        snmp_info = {}
        
        for community in self.config.SNMP_COMMUNITIES:
            try:
                # System description
                for (errorIndication, errorStatus, errorIndex, varBinds) in nextCmd(
                    SnmpEngine(),
                    CommunityData(community),
                    UdpTransportTarget((ip, self.config.SNMP_PORT)),
                    ContextData(),
                    ObjectType(ObjectIdentity('1.3.6.1.2.1.1.1.0')),  # sysDescr
                    lexicographicMode=False,
                    maxRows=1):
                    
                    if errorIndication or errorStatus:
                        break
                    
                    for varBind in varBinds:
                        snmp_info['sysDescr'] = str(varBind[1])
                        snmp_info['community'] = community
                        return snmp_info
                        
            except Exception as e:
                self.logger.debug(f"SNMP discovery failed for {ip} with community {community}: {e}")
        
        return snmp_info
    
    def _discover_modbus(self, ip: str) -> Dict[str, Any]:
        """Discover Modbus information."""
        if not PYMODBUS_AVAILABLE:
            return {}
        
        modbus_info = {}
        
        try:
            client = ModbusTcpClient(ip, port=self.config.MODBUS_PORT, timeout=self.config.PROTOCOL_TIMEOUTS['modbus'])
            
            if client.connect():
                # Try to read device identification
                try:
                    result = client.read_device_information(0)
                    if hasattr(result, 'information'):
                        modbus_info['device_info'] = result.information
                except:
                    pass
                
                # Try to read holding registers
                try:
                    result = client.read_holding_registers(0, 10, unit=1)
                    if not result.isError():
                        modbus_info['holding_registers'] = result.registers
                except:
                    pass
                
                modbus_info['connected'] = True
                client.close()
            
        except Exception as e:
            self.logger.debug(f"Modbus discovery failed for {ip}: {e}")
        
        return modbus_info
    
    def _discover_ethernet_ip(self, ip: str) -> Dict[str, Any]:
        """Discover EtherNet/IP information."""
        # Placeholder for EtherNet/IP discovery
        # Would require specialized EtherNet/IP library
        return {}
    
    def _discover_bacnet(self, ip: str) -> Dict[str, Any]:
        """Discover BACnet information."""
        # Placeholder for BACnet discovery
        # Would require specialized BACnet library
        return {}
    
    def _discover_s7(self, ip: str) -> Dict[str, Any]:
        """Discover Siemens S7 information."""
        # Placeholder for S7 discovery
        # Would require specialized S7 library
        return {}
    
    def _discover_opc_ua(self, ip: str) -> Dict[str, Any]:
        """Discover OPC UA information."""
        # Placeholder for OPC UA discovery
        # Would require specialized OPC UA library
        return {}
    
    def _discover_web_services(self, ip: str, open_ports: List[int]) -> Dict[str, Any]:
        """Discover web services and extract information."""
        web_info = {}
        web_ports = [80, 443, 8080, 8443]
        
        for port in web_ports:
            if port in open_ports:
                try:
                    protocol = "https" if port in [443, 8443] else "http"
                    # This would typically use requests library for HTTP discovery
                    web_info[f'port_{port}'] = f"{protocol}://{ip}:{port}"
                except Exception as e:
                    self.logger.debug(f"Web service discovery failed for {ip}:{port}: {e}")
        
        return web_info
    
    def _classify_device_type(self, device: Device) -> str:
        """Classify device type based on discovered information."""
        # Industrial device classification
        if device.protocols:
            if any(proto in device.protocols for proto in ["Modbus", "EtherNet/IP", "BACnet", "S7", "OPC UA"]):
                return "Industrial Device"
        
        # Check for industrial ports
        industrial_ports = set(device.open_ports) & set(self.config.INDUSTRIAL_PORTS)
        if industrial_ports:
            return "Industrial Device"
        
        # Network infrastructure
        if 161 in device.open_ports or "SNMP" in device.protocols:
            return "Network Infrastructure"
        
        # Server classification
        server_ports = [80, 443, 22, 3389, 1433, 3306, 5432]
        if any(port in device.open_ports for port in server_ports):
            return "Server"
        
        # Workstation classification
        workstation_ports = [135, 139, 445, 3389]
        if any(port in device.open_ports for port in workstation_ports):
            return "Workstation"
        
        return "Network Device"
    
    def _fingerprint_os(self, device: Device) -> str:
        """Fingerprint operating system based on various indicators."""
        # Windows indicators
        windows_ports = [135, 139, 445, 3389]
        if any(port in device.open_ports for port in windows_ports):
            return "Windows"
        
        # Linux indicators
        if 22 in device.open_ports:
            return "Linux/Unix"
        
        # Industrial OS indicators
        if device.protocols:
            if "S7" in device.protocols:
                return "Siemens PLC"
            elif "Modbus" in device.protocols:
                return "Industrial Controller"
        
        return "Unknown"


class LANScanner:
    """Basic LAN device discovery using ping and hostname resolution."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def get_network_interfaces(self) -> List[NetworkInterface]:
        """Get available network interfaces."""
        interfaces = []
        
        try:
            if platform.system().lower() == "windows":
                cmd = [
                    "powershell",
                    "-Command",
                    "Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.PrefixOrigin -ne 'WellKnown'} | Select-Object InterfaceAlias,IPAddress,PrefixLength | ConvertTo-Json"
                ]
                output = subprocess.check_output(cmd, encoding="utf-8")
                data = json.loads(output)

                if isinstance(data, dict):
                    data = [data]

                for item in data:
                    name = item["InterfaceAlias"]
                    ip = item["IPAddress"]
                    prefix = item["PrefixLength"]
                    netmask = str(ipaddress.IPv4Network(f"0.0.0.0/{prefix}").netmask)
                    network = str(ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False))
                    
                    interfaces.append(NetworkInterface(name, ip, netmask, network))
                    
            else:
                output = subprocess.check_output("ip -o -f inet addr show", shell=True, encoding="utf-8")
                for line in output.splitlines():
                    if "inet " in line:
                        parts = line.split()
                        name = parts[1]
                        ip_cidr = parts[3]
                        ip, cidr = ip_cidr.split("/")
                        netmask = str(ipaddress.IPv4Network(f"0.0.0.0/{cidr}").netmask)
                        network = str(ipaddress.IPv4Network(f"{ip}/{cidr}", strict=False))
                        
                        interfaces.append(NetworkInterface(name, ip, netmask, network))
                        
        except Exception as e:
            self.logger.error(f"Failed to get network interfaces: {e}")
        
        return interfaces
    
    def choose_interface(self, interfaces: List[NetworkInterface]) -> Optional[NetworkInterface]:
        """Allow user to choose from available network interfaces."""
        if not interfaces:
            print("No network interfaces found.")
            return None
        
        print_header("NETWORK INTERFACE SELECTION")
        print(f"{get_icon('📡', '[ANTENNA]')} Available Network Interfaces:\n")
        
        for idx, interface in enumerate(interfaces):
            print(f"{idx + 1}: {interface.name}")
            print(f"   {get_icon('🌐', '[IP]')} IP Address: {interface.ip}")
            print(f"   {get_icon('🔗', '[NET]')} Network: {interface.network}")
            print(f"   {get_icon('🎭', '[MASK]')} Subnet Mask: {interface.netmask}\n")
        
        try:
            choice = input(f"Select interface (1-{len(interfaces)}) or 'q' to quit: ").strip()
            
            if choice.lower() == 'q':
                return None
            
            idx = int(choice) - 1
            
            if 0 <= idx < len(interfaces):
                selected = interfaces[idx]
                print(f"{get_icon('✅', '[SELECTED]')} Selected: {selected.name} ({selected.network})")
                return selected
            else:
                print("Invalid selection.")
                return None
                
        except (ValueError, KeyboardInterrupt):
            return None
    
    def scan_network_range(self, network: str, max_threads: int = 50) -> List[LANDevice]:
        """Scan a network range for active devices."""
        try:
            net = ipaddress.IPv4Network(network, strict=False)
            hosts = list(net.hosts())

            if len(hosts) > 254:
                print(f"Warning: Large network ({len(hosts)} hosts). This may take a while...")

            print(f"\nScanning {len(hosts)} hosts in {network}...")

            # Initialize progress tracker
            progress = ProgressTracker(len(hosts), "LAN Discovery")

            devices = []
            completed = 0

            with ThreadPoolExecutor(max_workers=max_threads) as executor:
                # Submit ping tasks with shorter timeout for faster scanning
                future_to_ip = {
                    executor.submit(ping_host, str(ip), timeout=1): str(ip)
                    for ip in hosts
                }

                # Process results as they complete but store them
                results = {}
                for future in as_completed(future_to_ip):
                    ip = future_to_ip[future]
                    completed += 1

                    try:
                        is_alive, response_time = future.result()
                        if is_alive:
                            results[ip] = response_time

                        # Update progress
                        progress.update(1)

                    except Exception as e:
                        self.logger.debug(f"Error scanning {ip}: {e}")
                        progress.update(1)

                # Now process results in IP order and resolve hostnames
                for ip in sorted(hosts, key=lambda x: ipaddress.IPv4Address(str(x))):
                    ip_str = str(ip)
                    if ip_str in results:
                        response_time = results[ip_str]

                        # Simple hostname resolution
                        hostname = resolve_hostname(ip_str)

                        device = LANDevice(
                            ip=ip_str,
                            hostname=hostname,
                            response_time=response_time
                        )
                        devices.append(device)
                        print(f"  Found: {ip_str} ({hostname if hostname else 'no hostname'}) - {response_time:.2f}s")

            return devices

        except Exception as e:
            self.logger.error(f"Network scan failed: {e}")
            return []


class NetworkDiagnostics:
    """Network connectivity and performance diagnostics."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def run_comprehensive_diagnostics(self) -> List[DiagnosticResult]:
        """Run comprehensive network diagnostics."""
        self.logger.info("Starting comprehensive network diagnostics")
        
        results = []
        
        print_header("NETWORK DIAGNOSTICS")
        
        # Test 1: Default Gateway
        print("\nChecking default gateway...")
        gateway_result = self._test_default_gateway()
        results.append(gateway_result)
        
        # Test 2: DNS Resolution
        print("Testing DNS resolution...")
        dns_result = self._test_dns_resolution()
        results.append(dns_result)
        
        # Test 3: Internet Connectivity
        print("Testing internet connectivity...")
        internet_result = self._test_internet_connectivity()
        results.append(internet_result)
        
        # Test 4: Local Network Connectivity
        print("Testing local network connectivity...")
        local_result = self._test_local_connectivity()
        results.append(local_result)
        
        # Test 5: Network Performance
        print("Testing network performance...")
        performance_result = self._test_network_performance()
        results.append(performance_result)
        
        return results
    
    def _test_default_gateway(self) -> DiagnosticResult:
        """Test connectivity to default gateway."""
        try:
            if platform.system().lower() == "windows":
                result = subprocess.run(
                    ["route", "print", "0.0.0.0"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    # Parse gateway from route output
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if '0.0.0.0' in line and 'Gateway' not in line:
                            parts = line.split()
                            if len(parts) >= 3:
                                gateway = parts[2]
                                if gateway != '0.0.0.0':
                                    # Test ping to gateway
                                    is_reachable, response_time = ping_host(gateway, 5)
                                    return DiagnosticResult(
                                        test_name="Default Gateway",
                                        status=is_reachable,
                                        details=f"Gateway: {gateway}",
                                        response_time=response_time
                                    )
            else:
                result = subprocess.run(
                    ["ip", "route", "show", "default"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    # Parse gateway from ip route output
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if 'default via' in line:
                            parts = line.split()
                            gateway = parts[2]
                            # Test ping to gateway
                            is_reachable, response_time = ping_host(gateway, 5)
                            return DiagnosticResult(
                                test_name="Default Gateway",
                                status=is_reachable,
                                details=f"Gateway: {gateway}",
                                response_time=response_time
                            )
            
            return DiagnosticResult(
                test_name="Default Gateway",
                status=False,
                details="Could not determine default gateway"
            )
            
        except Exception as e:
            return DiagnosticResult(
                test_name="Default Gateway",
                status=False,
                details=f"Error: {e}"
            )
    
    def _test_dns_resolution(self) -> DiagnosticResult:
        """Test DNS resolution."""
        try:
            start_time = time.time()
            socket.gethostbyname("google.com")
            response_time = time.time() - start_time
            
            return DiagnosticResult(
                test_name="DNS Resolution",
                status=True,
                details="Successfully resolved google.com",
                response_time=response_time
            )
            
        except Exception as e:
            return DiagnosticResult(
                test_name="DNS Resolution",
                status=False,
                details=f"DNS resolution failed: {e}"
            )
    
    def _test_internet_connectivity(self) -> DiagnosticResult:
        """Test internet connectivity."""
        try:
            is_reachable, response_time = ping_host("8.8.8.8", 5)
            
            return DiagnosticResult(
                test_name="Internet Connectivity",
                status=is_reachable,
                details="Ping to 8.8.8.8 (Google DNS)",
                response_time=response_time
            )
            
        except Exception as e:
            return DiagnosticResult(
                test_name="Internet Connectivity",
                status=False,
                details=f"Error: {e}"
            )
    
    def _test_local_connectivity(self) -> DiagnosticResult:
        """Test local network connectivity."""
        try:
            # Get local network and test a few hosts
            networks = get_local_networks()
            
            if not networks:
                return DiagnosticResult(
                    test_name="Local Network",
                    status=False,
                    details="No local networks found"
                )
            
            # Test first available network
            network = networks[0]
            net = ipaddress.IPv4Network(network, strict=False)
            hosts = list(net.hosts())[:5]  # Test first 5 hosts
            
            reachable_count = 0
            total_time = 0
            
            for host in hosts:
                is_reachable, response_time = ping_host(str(host), 2)
                if is_reachable:
                    reachable_count += 1
                    total_time += response_time
            
            if reachable_count > 0:
                avg_time = total_time / reachable_count
                return DiagnosticResult(
                    test_name="Local Network",
                    status=True,
                    details=f"Found {reachable_count} reachable hosts in {network}",
                    response_time=avg_time
                )
            else:
                return DiagnosticResult(
                    test_name="Local Network",
                    status=False,
                    details=f"No reachable hosts found in {network}"
                )
                
        except Exception as e:
            return DiagnosticResult(
                test_name="Local Network",
                status=False,
                details=f"Error: {e}"
            )
    
    def _test_network_performance(self) -> DiagnosticResult:
        """Test network performance with multiple pings."""
        try:
            target = "8.8.8.8"
            ping_times = []
            successful_pings = 0
            
            for _ in range(5):
                is_reachable, response_time = ping_host(target, 3)
                if is_reachable:
                    ping_times.append(response_time)
                    successful_pings += 1
            
            if successful_pings > 0:
                avg_time = sum(ping_times) / len(ping_times)
                min_time = min(ping_times)
                max_time = max(ping_times)
                
                return DiagnosticResult(
                    test_name="Network Performance",
                    status=True,
                    details=f"Avg: {avg_time:.2f}s, Min: {min_time:.2f}s, Max: {max_time:.2f}s ({successful_pings}/5 successful)",
                    response_time=avg_time
                )
            else:
                return DiagnosticResult(
                    test_name="Network Performance",
                    status=False,
                    details="All ping attempts failed"
                )
                
        except Exception as e:
            return DiagnosticResult(
                test_name="Network Performance",
                status=False,
                details=f"Error: {e}"
            )


class TargetScanner:
    """Comprehensive targeted scanning and monitoring."""
    
    def __init__(self, target: str, snmp_community: str = "public"):
        self.target = target
        self.snmp_community = snmp_community
        self.logger = logging.getLogger(__name__)
        self.metrics = PerformanceMetrics(target=target)
        self.stop_monitoring = False
        
        # Validate target
        if not (self._is_valid_ip(target) or self._is_valid_hostname(target)):
            raise ValueError(f"Invalid target: {target}")
    
    def _is_valid_ip(self, ip: str) -> bool:
        """Check if string is a valid IP address."""
        try:
            ipaddress.IPv4Address(ip)
            return True
        except ipaddress.AddressValueError:
            return False
    
    def _is_valid_hostname(self, hostname: str) -> bool:
        """Check if string is a valid hostname."""
        try:
            socket.gethostbyname(hostname)
            return True
        except socket.gaierror:
            return False
    
    def start_targeted_scan(self, duration_minutes: int = 5, update_interval: int = 2) -> PerformanceMetrics:
        """Start targeted scan with continuous monitoring."""
        print_header("TARGETED DEVICE ANALYSIS")
        print(f"Target: {self.target}")
        print(f"Duration: {duration_minutes} minutes")
        print(f"Update Interval: {update_interval} seconds")
        print("=" * 70)
        
        self.metrics.scan_start_time = datetime.now()
        
        # Initial discovery
        print(f"\n[DISCOVERY] Starting initial target discovery...")
        self._initial_discovery()
        
        # Continuous monitoring
        print(f"\n[MONITOR] Starting continuous monitoring...")
        self._continuous_monitoring(duration_minutes, update_interval)
        
        self.metrics.scan_end_time = datetime.now()
        print(f"\n[MONITOR] Monitoring complete")
        
        return self.metrics
    
    def _initial_discovery(self):
        """Perform initial comprehensive discovery of the target."""
        print("Time         Status   Ping (ms)    Success Rate Avg Ping")
        
        # Test basic connectivity
        print("[TEST] Testing basic connectivity...")
        print("-" * 70)
        is_reachable, response_time = self._ping_test()
        
        if is_reachable:
            print(f"[OK] Target is reachable ({response_time:.1f}ms)")
            self.metrics.status = "ONLINE"
        else:
            print(f"[WARN] Target not responding to ping")
            self.metrics.status = "OFFLINE"
        
        # Port scanning
        print("[SCAN] Scanning common ports...")
        self.metrics.open_ports = self._scan_common_ports()
        
        if self.metrics.open_ports:
            print(f"[SCAN] Found {len(self.metrics.open_ports)} open ports")
            for port in self.metrics.open_ports:
                print(f"[OPEN] Port {port}")
        else:
            print("[SCAN] No open ports found")
        
        # Service detection
        print("[SERVICES] Detecting services...")
        self.metrics.detected_services = self._detect_services()
        
        for port, service in self.metrics.detected_services.items():
            print(f"[SERVICE] Port {port}: {service}")
        
        # SNMP discovery
        print("[SNMP] Testing SNMP connectivity...")
        if PYSNMP_AVAILABLE:
            snmp_info = self._snmp_discovery()
            if snmp_info:
                self.metrics.snmp_info = snmp_info
                print(f"[SNMP] SNMP accessible with community '{self.snmp_community}'")
            else:
                print("[SNMP] SNMP not accessible")
        else:
            print("[SNMP] SNMP library not available")
        
        # Network layer analysis
        print("[NETWORK] Analyzing network characteristics...")
        if SCAPY_AVAILABLE:
            self._network_layer_analysis()
            if self.metrics.ttl:
                print(f"[NETWORK] TTL: {self.metrics.ttl}")
                print(f"[NETWORK] OS Guess: {self.metrics.os_guess}")
        else:
            print("[NETWORK] Scapy not available for network analysis")
        
        print("[DISCOVERY] Initial discovery complete")
    
    def _continuous_monitoring(self, duration_minutes: int, update_interval: int):
        """Continuously monitor target performance."""
        end_time = time.time() + (duration_minutes * 60)
        
        while time.time() < end_time and not self.stop_monitoring:
            current_time = datetime.now().strftime("%H:%M:%S")
            
            # Perform ping test
            is_reachable, response_time = self._ping_test()
            
            if is_reachable:
                self.metrics.ping_success_count += 1
                self.metrics.ping_times.append(response_time)
                self.metrics.status = "ONLINE"
                status_display = "[ONLINE]"
            else:
                self.metrics.status = "OFFLINE"
                status_display = "[OFFLINE]"
            
            self.metrics.ping_total_count += 1
            
            # Display current status
            success_rate = self.metrics.success_rate
            avg_ping = self.metrics.average_ping_time
            
            print(f"{current_time}     {status_display} {response_time:.1f}         {success_rate:.1f}%        {avg_ping:.1f}ms       ", end='\r')
            
            time.sleep(update_interval)
        
        print()  # New line after monitoring
    
    def _ping_test(self) -> Tuple[bool, float]:
        """Perform a single ping test."""
        return ping_host(self.target, timeout=3)
    
    def _scan_common_ports(self) -> List[int]:
        """Scan common and industrial ports."""
        common_ports = [21, 22, 23, 25, 53, 80, 135, 139, 443, 445, 993, 995, 3389, 5900, 8080]
        industrial_ports = [102, 161, 502, 1089, 4840, 5094, 20000, 44818, 47808]
        
        all_ports = common_ports + industrial_ports
        open_ports = []
        
        for port in all_ports:
            if self._test_port(port):
                open_ports.append(port)
        
        return sorted(open_ports)
    
    def _test_port(self, port: int) -> bool:
        """Test if a port is open."""
        return test_port(self.target, port, timeout=2)
    
    def _detect_services(self) -> Dict[int, str]:
        """Detect services on open ports."""
        services = {}
        
        service_map = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
            80: "HTTP", 135: "RPC", 139: "NetBIOS", 443: "HTTPS", 445: "SMB",
            993: "IMAPS", 995: "POP3S", 3389: "RDP", 5900: "VNC", 8080: "HTTP-Alt",
            102: "S7", 161: "SNMP", 502: "Modbus", 1089: "Foundation Fieldbus",
            4840: "OPC UA", 5094: "HART-IP", 20000: "DNP3", 44818: "EtherNet/IP", 47808: "BACnet"
        }
        
        for port in self.metrics.open_ports:
            if port in service_map:
                services[port] = service_map[port]
            else:
                # Try banner grabbing
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                        sock.settimeout(3)
                        sock.connect((self.target, port))
                        
                        if port in [80, 443, 8080]:
                            sock.send(b"GET / HTTP/1.1\r\nHost: " + self.target.encode() + b"\r\n\r\n")
                        
                        banner = sock.recv(1024).decode('utf-8', errors='ignore')
                        
                        if 'HTTP' in banner:
                            services[port] = "HTTP"
                        elif 'SSH' in banner:
                            services[port] = "SSH"
                        elif 'FTP' in banner:
                            services[port] = "FTP"
                        else:
                            services[port] = "Unknown"
                            
                except Exception:
                    services[port] = "Unknown"
        
        return services
    
    def _snmp_discovery(self) -> Dict[str, Any]:
        """Discover SNMP information."""
        if not PYSNMP_AVAILABLE:
            return {}
        
        try:
            for (errorIndication, errorStatus, errorIndex, varBinds) in nextCmd(
                SnmpEngine(),
                CommunityData(self.snmp_community),
                UdpTransportTarget((self.target, 161)),
                ContextData(),
                ObjectType(ObjectIdentity('1.3.6.1.2.1.1.1.0')),  # sysDescr
                lexicographicMode=False,
                maxRows=1):
                
                if errorIndication or errorStatus:
                    break
                
                for varBind in varBinds:
                    return {
                        'sysDescr': str(varBind[1]),
                        'community': self.snmp_community
                    }
                    
        except Exception as e:
            self.logger.debug(f"SNMP discovery failed: {e}")
        
        return {}
    
    def _network_layer_analysis(self):
        """Analyze network layer characteristics."""
        if not SCAPY_AVAILABLE:
            return
        
        try:
            # Send ICMP ping and analyze response
            response = sr1(IP(dst=self.target)/ICMP(), timeout=3, verbose=False)
            
            if response:
                self.metrics.ttl = response.ttl
                
                # OS fingerprinting based on TTL
                if response.ttl <= 64:
                    self.metrics.os_guess = "Linux/Unix"
                elif response.ttl <= 128:
                    self.metrics.os_guess = "Windows"
                else:
                    self.metrics.os_guess = "Network Device"
                    
        except Exception as e:
            self.logger.debug(f"Network layer analysis failed: {e}")
    
    def generate_report(self) -> str:
        """Generate a comprehensive report of the scan results."""
        report_lines = []
        
        # Header
        report_lines.append("# Targeted Scan Report")
        report_lines.append(f"**Target:** {self.metrics.target}")
        report_lines.append(f"**Scan Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        if self.metrics.scan_start_time and self.metrics.scan_end_time:
            duration = self.metrics.scan_end_time - self.metrics.scan_start_time
            report_lines.append(f"**Duration:** {format_duration(duration.total_seconds())}")
        
        report_lines.append("")
        
        # Summary
        report_lines.append("## Summary")
        report_lines.append(f"- **Status:** {self.metrics.status}")
        report_lines.append(f"- **Success Rate:** {self.metrics.success_rate:.1f}%")
        report_lines.append(f"- **Average Ping Time:** {self.metrics.average_ping_time:.1f}ms")
        report_lines.append(f"- **Open Ports:** {len(self.metrics.open_ports)}")
        report_lines.append(f"- **Detected Services:** {len(self.metrics.detected_services)}")
        report_lines.append("")
        
        # Network Information
        if self.metrics.ttl or self.metrics.os_guess:
            report_lines.append("## Network Information")
            if self.metrics.ttl:
                report_lines.append(f"- **TTL:** {self.metrics.ttl}")
            if self.metrics.os_guess:
                report_lines.append(f"- **OS Guess:** {self.metrics.os_guess}")
            report_lines.append("")
        
        # Open Ports and Services
        if self.metrics.open_ports:
            report_lines.append("## Open Ports and Services")
            report_lines.append("| Port | Service |")
            report_lines.append("|------|---------|")
            
            for port in sorted(self.metrics.open_ports):
                service = self.metrics.detected_services.get(port, "Unknown")
                report_lines.append(f"| {port} | {service} |")
            
            report_lines.append("")
        
        # SNMP Information
        if self.metrics.snmp_info:
            report_lines.append("## SNMP Information")
            for key, value in self.metrics.snmp_info.items():
                report_lines.append(f"- **{key}:** {value}")
            report_lines.append("")
        
        # Performance Statistics
        if self.metrics.ping_times:
            report_lines.append("## Performance Statistics")
            report_lines.append(f"- **Total Pings:** {self.metrics.ping_total_count}")
            report_lines.append(f"- **Successful Pings:** {self.metrics.ping_success_count}")
            report_lines.append(f"- **Success Rate:** {self.metrics.success_rate:.1f}%")
            report_lines.append(f"- **Average Ping Time:** {self.metrics.average_ping_time:.1f}ms")
            report_lines.append(f"- **Min Ping Time:** {min(self.metrics.ping_times):.1f}ms")
            report_lines.append(f"- **Max Ping Time:** {max(self.metrics.ping_times):.1f}ms")
            report_lines.append("")
        
        return "\n".join(report_lines)
    
    def stop_scan(self):
        """Stop the continuous monitoring."""
        self.stop_monitoring = True