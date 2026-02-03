"""
Configuration module for ICS Network Discovery Tool.
Contains all configurable parameters and settings.
"""

import ipaddress
from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class Config:
    """Enhanced configuration class for network discovery parameters."""
    
    # Network settings
    subnet: str
    snmp_community: str = "public"
    timeout: int = 3
    safe_mode: bool = False
    scan_unreachable: bool = False  # Scan devices even if they don't respond to ping (must be explicitly enabled)
    intensive_mode: bool = False  # New: intensive mode scans everything regardless of ping
    smart_protocol_discovery: bool = True  # Only try protocols when relevant ports are open

    # Protocol-specific ports
    MODBUS_PORT: int = 502
    ETHERNET_IP_PORT: int = 44818
    BACNET_PORT: int = 47808
    PROFINET_PORT: int = 34964
    SNMP_PORT: int = 161
    S7_PORT: int = 102
    OPC_UA_PORT: int = 4840
    DNP3_PORT: int = 20000
    IEC61850_MMS_PORT: int = 102
    HART_IP_PORT: int = 5094
    FOUNDATION_FIELDBUS_PORT: int = 1089
    
    # Discovery settings - Optimized for better performance
    MAX_THREADS: int = 100  # Restored for better performance
    PING_COUNT: int = 1
    PORT_SCAN_TIMEOUT: int = 1  # Reduced from 2 to 1 second
    BANNER_GRAB_TIMEOUT: int = 3
    
    # Enhanced protocol timeouts (in seconds)
    PROTOCOL_TIMEOUTS: Dict[str, int] = field(default_factory=lambda: {
        'modbus': 3,
        'ethernet_ip': 5,
        'bacnet': 3,
        's7': 3,
        'opc_ua': 5,
        'snmp': 2,
        'profinet': 3,
        'dnp3': 3,
        'hart_ip': 3,
        'foundation_fieldbus': 3
    })
    
    # Additional SNMP communities to try
    SNMP_COMMUNITIES: List[str] = field(default_factory=lambda: [
        "public", "private", "community", "snmp", "admin", "manager",
        "default", "guest", "read", "write", "cisco", "switch", "router"
    ])

    # Enhanced port lists - Full lists restored
    COMMON_PORTS: List[int] = field(default_factory=lambda: [
        21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 993, 995, 1433, 1521, 3306, 3389, 5432, 5900, 8080
    ])
    
    INDUSTRIAL_PORTS: List[int] = field(default_factory=lambda: [
        102, 161, 502, 1089, 1911, 2222, 4840, 5094, 9600, 20000, 34962, 34963, 34964, 44818, 47808, 55000, 55003
    ])

    # Web service ports for industrial devices
    WEB_PORTS: List[int] = field(default_factory=lambda: [
        80, 443, 8080, 8443, 8000, 8888, 9000, 9080, 9443, 10000
    ])

    # Database ports commonly found in industrial environments
    DATABASE_PORTS: List[int] = field(default_factory=lambda: [
        1433, 1521, 3306, 5432, 1883, 8883, 27017
    ])

    # Remote access ports
    REMOTE_ACCESS_PORTS: List[int] = field(default_factory=lambda: [
        22, 23, 3389, 5900, 5901, 5902, 4899, 1723, 1701
    ])

    # File transfer ports
    FILE_TRANSFER_PORTS: List[int] = field(default_factory=lambda: [
        20, 21, 69, 115, 989, 990
    ])

    # Email and messaging ports
    EMAIL_PORTS: List[int] = field(default_factory=lambda: [
        25, 110, 143, 465, 587, 993, 995
    ])

    # Network infrastructure ports
    NETWORK_PORTS: List[int] = field(default_factory=lambda: [
        53, 67, 68, 123, 161, 162, 514, 520, 546, 547
    ])

    # Additional industrial protocol ports
    EXTENDED_INDUSTRIAL_PORTS: List[int] = field(default_factory=lambda: [
        # Additional Modbus variants
        503, 504, 505,
        # Additional EtherNet/IP variants  
        44819, 44820,
        # Additional BACnet variants
        47809, 47810,
        # Additional S7 variants
        103, 104,
        # Additional OPC variants
        4841, 4842, 135, 1024, 1025, 1026, 1027, 1028, 1029, 1030,
        # Additional SNMP variants
        162, 163,
        # Additional DNP3 variants
        20001, 20002,
        # Additional HART-IP variants
        5095, 5096,
        # Additional Foundation Fieldbus variants
        1090, 1091,
        # Additional Profinet variants
        34965, 34966,
        # IEC 61850 variants
        102, 103, 104, 2404,
        # Wonderware and other SCADA
        1433, 1024, 4322, 12401,
        # Rockwell/Allen-Bradley
        44818, 2222, 5555, 44819,
        # Schneider Electric
        502, 1740, 1741, 1742,
        # Siemens
        102, 135, 161, 4840, 5432,
        # GE Fanuc
        18245, 18246,
        # Honeywell
        4911, 4912, 4913,
        # Yokogawa
        10001, 10002, 10003,
        # Emerson/Fisher
        1089, 1090, 1091,
        # ABB
        2404, 2405, 2406,
        # Mitsubishi
        5007, 5008, 5009,
        # Omron
        9600, 9601, 9602
    ])

    # Vendor-specific OUI prefixes for MAC address identification
    VENDOR_OUI_DATABASE: Dict[str, str] = field(default_factory=lambda: {
        "00:50:C2": "IEEE Registration Authority",
        "00:1B:1B": "Siemens AG",
        "00:0E:8C": "Siemens AG", 
        "00:50:56": "VMware",
        "08:00:27": "Oracle VirtualBox",
        "00:15:5D": "Microsoft Corporation",
        "00:0C:29": "VMware",
        "00:1C:42": "Parallels",
        "00:03:FF": "Microsoft Corporation",
        "00:12:3F": "Dell Inc",
        "00:15:17": "Dell Inc",
        "00:1A:A0": "Dell Inc",
        "00:21:9B": "Dell Inc",
        "00:26:B9": "Dell Inc",
        "B8:2A:72": "Dell Inc",
        "D0:67:E5": "Dell Inc",
        "F0:1F:AF": "Dell Inc",
        "00:14:22": "Dell Inc",
        "00:1E:C9": "Cisco Systems",
        "00:40:96": "Cisco Systems",
        "00:D0:D3": "Cisco Systems",
        "00:E0:1E": "Cisco Systems",
        "04:FE:7F": "Cisco Systems",
        "70:CA:9B": "Cisco Systems",
        "00:30:48": "Supermicro",
        "00:25:90": "Supermicro",
        "AC:1F:6B": "Supermicro",
        "00:07:E9": "Intel Corporation",
        "00:15:17": "Intel Corporation",
        "00:1B:21": "Intel Corporation",
        "00:1E:67": "Intel Corporation",
        "00:21:70": "Intel Corporation",
        "00:24:D7": "Intel Corporation",
        "00:26:55": "Intel Corporation",
        "3C:97:0E": "Intel Corporation",
        "00:0A:E4": "Wago Kontakttechnik GmbH",
        "00:30:DE": "Wago Kontakttechnik GmbH",
        "00:0F:64": "Wago Kontakttechnik GmbH",
        "00:1C:06": "Honeywell",
        "00:A0:45": "Honeywell",
        "00:04:A3": "Microchip Technology Inc",
        "00:1E:C0": "Microchip Technology Inc",
        "00:04:25": "Schneider Electric",
        "00:80:F4": "Schneider Electric",
        "00:C0:F2": "Schneider Electric",
        "00:06:29": "Rockwell Automation",
        "00:00:BC": "Allen-Bradley",
        "00:A0:83": "Lantronix",
        "00:20:4A": "Lantronix",
        "00:80:A3": "Lantronix",
        "00:0D:29": "Smar International",
        "00:E0:63": "Yokogawa Electric Corporation",
        "00:02:A5": "Yokogawa Electric Corporation",
        "00:1F:C6": "Foxconn",
        "00:15:B7": "Foxconn",
        "00:01:C0": "Compaq Computer Corporation",
        "00:50:8B": "Compaq Computer Corporation",
        "00:08:02": "Hewlett Packard",
        "00:10:83": "Hewlett Packard",
        "00:11:85": "Hewlett Packard",
        "00:13:21": "Hewlett Packard",
        "00:14:C2": "Hewlett Packard",
        "00:15:60": "Hewlett Packard",
        "00:16:35": "Hewlett Packard",
        "00:17:08": "Hewlett Packard",
        "00:17:A4": "Hewlett Packard",
        "00:18:71": "Hewlett Packard",
        "00:19:BB": "Hewlett Packard",
        "00:1A:4B": "Hewlett Packard",
        "00:1B:78": "Hewlett Packard",
        "00:1C:C4": "Hewlett Packard",
        "00:1E:0B": "Hewlett Packard",
        "00:1F:29": "Hewlett Packard",
        "00:21:5A": "Hewlett Packard",
        "00:22:64": "Hewlett Packard",
        "00:23:7D": "Hewlett Packard",
        "00:24:81": "Hewlett Packard",
        "00:25:B3": "Hewlett Packard",
        "00:26:55": "Hewlett Packard",
        "00:30:6E": "Hewlett Packard",
        "00:60:B0": "Hewlett Packard",
        "00:80:64": "Addtron Technology Co., Ltd.",
        "00:A0:D1": "Inventec Corporation",
        "00:E0:81": "Tyan Computer",
        "00:C0:9F": "Quanta Computer Inc",
        "00:1B:FC": "AMBIT Microsystems Corp.",
        "00:1D:60": "AMBIT Microsystems Corp.",
        "00:21:04": "AMBIT Microsystems Corp.",
        "00:26:62": "AMBIT Microsystems Corp."
    })

    def __post_init__(self):
        """Post-initialization processing."""
        # Validate subnet
        try:
            ipaddress.IPv4Network(self.subnet, strict=False)
        except (ipaddress.AddressValueError, ValueError) as e:
            raise ValueError(f"Invalid subnet '{self.subnet}': {e}")

    def get_ip_range(self) -> List[str]:
        """Get list of IP addresses from subnet."""
        try:
            network = ipaddress.IPv4Network(self.subnet, strict=False)
            return [str(ip) for ip in network.hosts()]
        except (ipaddress.AddressValueError, ValueError):
            return []

    def get_all_ports(self) -> List[int]:
        """Get combined list of all ports to scan."""
        all_ports = set()
        all_ports.update(self.COMMON_PORTS)
        all_ports.update(self.INDUSTRIAL_PORTS)
        all_ports.update(self.WEB_PORTS)
        all_ports.update(self.DATABASE_PORTS)
        all_ports.update(self.REMOTE_ACCESS_PORTS)
        all_ports.update(self.FILE_TRANSFER_PORTS)
        all_ports.update(self.EMAIL_PORTS)
        all_ports.update(self.NETWORK_PORTS)
        all_ports.update(self.EXTENDED_INDUSTRIAL_PORTS)
        return sorted(list(all_ports))

    def get_protocol_ports(self) -> Dict[str, int]:
        """Get mapping of protocols to their default ports."""
        return {
            'modbus': self.MODBUS_PORT,
            'ethernet_ip': self.ETHERNET_IP_PORT,
            'bacnet': self.BACNET_PORT,
            'profinet': self.PROFINET_PORT,
            'snmp': self.SNMP_PORT,
            's7': self.S7_PORT,
            'opc_ua': self.OPC_UA_PORT,
            'dnp3': self.DNP3_PORT,
            'iec61850_mms': self.IEC61850_MMS_PORT,
            'hart_ip': self.HART_IP_PORT,
            'foundation_fieldbus': self.FOUNDATION_FIELDBUS_PORT
        }

    def is_industrial_port(self, port: int) -> bool:
        """Check if a port is considered an industrial protocol port."""
        industrial_ports = set(self.INDUSTRIAL_PORTS + self.EXTENDED_INDUSTRIAL_PORTS)
        return port in industrial_ports

    def get_vendor_from_mac(self, mac: str) -> str:
        """Get vendor name from MAC address OUI."""
        if not mac or len(mac) < 8:
            return "Unknown"
        
        oui = mac[:8].upper()
        return self.VENDOR_OUI_DATABASE.get(oui, "Unknown")