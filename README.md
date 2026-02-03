# ICS Network Discovery Tool

A comprehensive Python-based network discovery tool specifically designed for Industrial Control System (ICS) environments. This tool discovers devices on industrial networks, identifies their protocols, and generates detailed reports in Markdown format.

## 🎯 Overview

The ICS Network Discovery Tool performs comprehensive network scanning to identify and catalog industrial devices across various protocols commonly used in manufacturing, building automation, and process control environments. It provides detailed device information while maintaining a read-only, non-intrusive approach to ensure operational safety.

## ✨ Features

- **🏭 Industrial Protocol Support**: Discovers devices using multiple industrial protocols (Modbus, EtherNet/IP, BACnet, etc.)
- **🔍 Multi-Mode Scanning**: ICS discovery, LAN scanning, and network diagnostics
- **🛡️ Non-Intrusive Scanning**: Read-only operations with safe-mode option
- **📊 Detailed Reporting**: Generates comprehensive Markdown reports with device information
- **🧵 Multi-threaded**: Fast parallel scanning with configurable thread pools
- **🌐 Network Topology**: Discovers network infrastructure and device relationships
- **📡 SNMP Discovery**: Comprehensive SNMP querying for device information
- **🔧 Protocol Detection**: Automatic detection of industrial protocols and services
- **⚙️ Flexible Configuration**: Customizable timeouts, thread counts, and scanning modes

## 🚀 Quick Start

### Windows
```bash
# Run the installer
install.bat

# Start the tool
run.bat
```

### Linux/macOS
```bash
# Run the installer
chmod +x install.sh
./install.sh

# Start the tool
chmod +x run.sh
./run.sh
```

### Manual Installation
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the tool
python scan.py --mode interactive
```

## 🎮 Usage

### Interactive Mode (Recommended)
```bash
python scan.py --mode interactive
```

### Command Line Usage

**ICS Discovery (Comprehensive):**
```bash
# Basic ICS discovery
python scan.py --mode ics --subnet 192.168.1.0/24

# Advanced ICS discovery with custom settings
python scan.py --mode ics --subnet 10.0.0.0/16 --snmp-community private --timeout 5 --threads 100 --verbose

# Safe mode (non-intrusive scanning)
python scan.py --mode ics --subnet 192.168.1.0/24 --safe-mode
```

**LAN Discovery (Basic):**
```bash
python scan.py --mode lan
```

**Network Diagnostics:**
```bash
python scan.py --mode diagnostics
```

### Command Line Options
```
usage: scan.py [-h] [--mode {ics,lan,diagnostics,interactive}] [--subnet SUBNET]
               [--snmp-community SNMP_COMMUNITY] [--timeout TIMEOUT] [--output OUTPUT]
               [--safe-mode] [--intensive-mode] [--threads THREADS] [--scan-unreachable]
               [--disable-smart-discovery] [--verbose] [--quiet]

ICS Network Discovery Tool - Comprehensive network scanning for industrial environments

optional arguments:
  -h, --help            show this help message and exit
  --mode {ics,lan,diagnostics,interactive}
                        Operation mode (default: interactive)
  --subnet SUBNET       Target subnet in CIDR notation (e.g., 192.168.1.0/24)
  --snmp-community SNMP_COMMUNITY
                        SNMP community string (default: public)
  --timeout TIMEOUT     Timeout per probe in seconds (default: 3)
  --output OUTPUT       Output report file path (timestamp will be automatically added)
  --safe-mode           Enable safe mode (disable intrusive probes)
  --intensive-mode      Enable intensive mode (scan all devices regardless of ping response)
  --threads THREADS     Number of scanning threads (default: 50)
  --scan-unreachable    Scan devices even if they don't respond to ping (standard mode only)
  --disable-smart-discovery
                        Disable smart protocol discovery (try all protocols on all devices)
  --verbose             Enable verbose logging
  --quiet               Suppress output except errors
```

## 📁 Project Structure

```
ics-network-discovery/
├── scan.py                 # Main entry point
├── config.py               # Configuration management
├── discovery.py            # Core discovery engine
├── report.py               # Report generation
├── network_utils.py        # Network utilities and diagnostics
├── targeted_scan.py        # Targeted device scanning
├── requirements.txt        # Python dependencies
├── install.bat            # Windows installer
├── install.sh             # Linux/macOS installer
├── run.bat                # Windows runner
├── run.sh                 # Linux/macOS runner
├── quick-scan.bat         # Windows quick scan
├── quick-scan.sh          # Linux/macOS quick scan
├── logs/                  # Log files
└── reports/               # Generated reports
```

## 🔧 Supported Protocols

- **Modbus TCP** (Port 502)
- **EtherNet/IP** (Port 44818)
- **BACnet** (Port 47808)
- **Siemens S7** (Port 102)
- **OPC UA** (Port 4840)
- **DNP3** (Port 20000)
- **SNMP** (Port 161)
- **HTTP/HTTPS** (Ports 80/443)
- **Telnet** (Port 23)
- **SSH** (Port 22)
- **FTP** (Port 21)

## 🛡️ Safety Features

- **Safe Mode**: Disables potentially intrusive probes
- **Read-Only Operations**: No write operations to discovered devices
- **Configurable Timeouts**: Prevents hanging on unresponsive devices
- **Rate Limiting**: Controlled scanning pace to avoid overwhelming devices
- **Smart Discovery**: Only attempts protocols when relevant ports are detected

## 📊 Report Features

Generated reports include:
- **Executive Summary**: High-level findings and statistics
- **Network Topology**: Visual representation of discovered infrastructure
- **Device Inventory**: Detailed device information and capabilities
- **Security Assessment**: Potential security concerns and recommendations
- **Protocol Analysis**: Industrial protocol usage and distribution
- **Vendor Analysis**: Device manufacturer breakdown

## 🔍 Advanced Features

- **Targeted Scanning**: Deep analysis of individual devices
- **Network Diagnostics**: Connectivity and performance testing
- **SNMP Walking**: Comprehensive SNMP MIB exploration
- **Banner Grabbing**: Service identification and version detection
- **MAC Address Resolution**: Vendor identification via MAC addresses
- **Network Interface Detection**: Automatic network discovery