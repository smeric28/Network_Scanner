# OT/ICS Network Discovery - Command Line Examples

This document provides comprehensive examples of all available command line options for the OT/ICS Network Discovery Tool.

## 🚀 Quick Start

```bash
# Interactive mode (default)
python main.py

# Basic ICS discovery
python main.py --mode ics --subnet 192.168.1.0/24

# Quick scan using provided scripts
./quick-scan.sh          # Linux/Mac
quick-scan.bat           # Windows
```

## 📋 Command Line Reference

### Basic Syntax
```bash
python main.py [OPTIONS]
```

### Required Parameters for ICS Mode
- `--mode ics` - Specifies ICS/OT discovery mode
- `--subnet SUBNET` - Target network (e.g., `192.168.1.0/24`)

## 🏭 ICS Discovery Examples

### 1. Basic ICS Discovery
```bash
python main.py --mode ics --subnet 192.168.1.0/24
```
- Scans the specified subnet for industrial devices
- Uses default settings (50 threads, 3s timeout, "public" SNMP community)

### 2. Custom Performance Settings
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --threads 100 --timeout 5
```
- Uses 100 concurrent threads for faster scanning
- Sets 5-second timeout per probe

### 3. Safe Mode (Production Environments)
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --safe-mode
```
- Non-intrusive scanning only
- Minimal impact on production systems
- Recommended for live industrial networks

### 4. Intensive Mode (Comprehensive Scanning)
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --intensive-mode
```
- Comprehensive port scanning
- Extended protocol discovery
- More thorough but slower

### 5. Scan Unreachable Devices
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --scan-unreachable
```
- Scans devices even if they don't respond to ping
- Useful for devices with ICMP disabled

### 6. Custom SNMP Community
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --snmp-community private
```
- Uses custom SNMP community string
- Replace "private" with your network's community string

### 7. Full Protocol Discovery
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --disable-smart-discovery
```
- Tests all protocols on all devices
- More thorough but significantly slower

### 8. Verbose Logging
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --verbose
```
- Enables detailed logging output
- Useful for troubleshooting

### 9. Custom Output File
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --output ./my_scan_report.md
```
- Saves report to specified file
- Default: `./reports/ics_discovery_TIMESTAMP.md`

## 🔧 Combined Options Examples

### Production-Safe Comprehensive Scan
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --safe-mode --threads 25 --timeout 2 --snmp-community public
```

### Maximum Thoroughness Scan
```bash
python main.py --mode ics --subnet 192.168.1.0/24 --intensive-mode --scan-unreachable --disable-smart-discovery --verbose
```

### Fast Network Survey
```bash
python main.py --mode ics --subnet 192.168.0.0/16 --threads 200 --timeout 1 --safe-mode
```

### Custom Enterprise Scan
```bash
python main.py --mode ics --subnet 10.0.0.0/8 --threads 150 --timeout 3 --snmp-community enterprise --output ./enterprise_scan.md
```

## 🌐 Other Scanning Modes

### LAN Discovery
```bash
python main.py --mode lan --threads 50
```
- Basic network device discovery
- Automatically selects network interface

### Network Diagnostics
```bash
python main.py --mode diagnostics
```
- Tests network connectivity
- Diagnoses common network issues

### Interactive Mode
```bash
python main.py
# or
python main.py --mode interactive
```
- Menu-driven interface
- Guided scanning options

## 📊 Common Network Ranges

### Private Network Ranges
```bash
# Class A Private
python main.py --mode ics --subnet 10.0.0.0/8

# Class B Private
python main.py --mode ics --subnet 172.16.0.0/12

# Class C Private
python main.py --mode ics --subnet 192.168.0.0/16
```

### Typical Industrial Networks
```bash
# Small facility
python main.py --mode ics --subnet 192.168.1.0/24

# Medium facility
python main.py --mode ics --subnet 10.10.0.0/16

# Large facility
python main.py --mode ics --subnet 172.20.0.0/12
```

## ⚠️ Error Handling Examples

### Missing Required Parameter
```bash
python main.py --mode ics
# Error: ICS discovery mode requires --subnet parameter
```

### Invalid Subnet Format
```bash
python main.py --mode ics --subnet invalid.subnet
# Error: Invalid subnet format
```

## 🧪 Testing Commands

Run the test suite to verify all command examples:

```bash
# Python test suite
python tests/test_commands.py

# Interactive test scripts
tests/test_commands.bat    # Windows
./tests/test_commands.sh   # Linux/Mac
```

## 📁 Output Files

All scans generate reports in the `./reports/` directory:
- `ics_discovery_YYYYMMDD_HHMMSS.md` - ICS discovery reports
- `lan_discovery_YYYYMMDD_HHMMSS.md` - LAN discovery reports
- Custom filename if `--output` is specified

## 🔍 Report Contents

Each report includes:
- ✅ Discovered devices with IP addresses and hostnames
- ✅ Device types and vendors
- ✅ Open ports and running services
- ✅ Industrial protocol support (Modbus, EtherNet/IP, BACnet, etc.)
- ✅ SNMP information
- ✅ Network topology insights
- ✅ Security recommendations

## 💡 Best Practices

1. **Start with Safe Mode** in production environments
2. **Use appropriate thread counts** (25-50 for production, 100+ for testing)
3. **Set reasonable timeouts** (1-2s for fast networks, 3-5s for slow networks)
4. **Test with small subnets first** before scanning large ranges
5. **Use verbose logging** when troubleshooting
6. **Save reports with descriptive names** using `--output`

## 🆘 Getting Help

```bash
# Display help
python main.py --help

# Interactive mode with guided options
python main.py

# View examples within the tool
python main.py
# Then select "5. Help & Examples"
```