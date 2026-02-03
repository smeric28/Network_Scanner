# 🔧 Troubleshooting Guide

This guide helps resolve common issues with the ICS Network Discovery Tool.

## 🚨 Common Issues

### 1. Python Not Found
**Error**: `'python' is not recognized as an internal or external command`

**Solution**:
- Install Python 3.7+ from [python.org](https://python.org)
- Ensure Python is added to your system PATH
- Try using `python3` instead of `python` on Linux/macOS

### 2. Permission Denied (Linux/macOS)
**Error**: `Permission denied` when running scripts

**Solution**:
```bash
chmod +x install.sh
chmod +x run.sh
chmod +x quick-scan.sh
```

### 3. Virtual Environment Issues
**Error**: Virtual environment activation fails

**Solution**:
```bash
# Delete existing venv and recreate
rm -rf venv
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 4. Scapy Installation Issues
**Error**: `Failed building wheel for scapy`

**Solution**:
```bash
# Windows - Install Visual Studio Build Tools
# Or use pre-compiled wheels:
pip install --only-binary=all scapy

# Linux - Install development packages
sudo apt-get install python3-dev libpcap-dev

# macOS - Install Xcode command line tools
xcode-select --install
```

### 5. Network Interface Detection
**Error**: No network interfaces found

**Solution**:
- Run as administrator/root if needed
- Check if `netifaces` is installed: `pip install netifaces`
- Manually specify subnet: `--subnet 192.168.1.0/24`

### 6. SNMP Discovery Issues
**Error**: SNMP queries fail or timeout

**Solution**:
- Verify SNMP is enabled on target devices
- Check community string: `--snmp-community private`
- Increase timeout: `--timeout 10`
- Use safe mode: `--safe-mode`

### 7. Firewall Blocking Scans
**Error**: No devices found in known active network

**Solution**:
- Temporarily disable firewall for testing
- Add Python to firewall exceptions
- Use safe mode to reduce intrusive probes
- Check if antivirus is blocking network scans

## 🧪 Testing Your Installation

### Test 1: Basic Functionality
```bash
python scan.py --help
```
**Expected**: Help message displays without errors

### Test 2: Interactive Mode
```bash
python scan.py --mode interactive
```
**Expected**: Interactive menu appears with options

### Test 3: Quick Scan
```bash
python scan.py --subnet 127.0.0.1/32 --timeout 1
```
**Expected**: Successful scan of localhost with no warnings

## 📊 Current Installation Status

| Component | Status | Version | Notes |
|-----------|--------|---------|-------|
| Python | ✅ | 3.8+ | Required |
| Virtual Environment | ✅ | venv | Recommended |
| Scapy | ✅ | Latest | Network scanning |
| PySNMP | ✅ | Latest | SNMP queries |
| PyModbus | ✅ | Latest | Modbus protocol |
| Netifaces | ⚠️ | Latest | Optional - network interfaces |

## 🔍 Diagnostic Commands

### Check Python Installation
```bash
python --version
python -c "import sys; print(sys.executable)"
```

### Check Virtual Environment
```bash
# Should show venv path when activated
python -c "import sys; print(sys.prefix)"
```

### Check Package Installation
```bash
pip list | grep -E "(scapy|pysnmp|pymodbus)"
```

### Test Network Connectivity
```bash
python scan.py --mode diagnostics
```

## 🛠️ Advanced Troubleshooting

### Enable Debug Logging
```bash
python scan.py --verbose --mode ics --subnet 192.168.1.0/24
```

### Test Specific Protocols
```bash
# Test only safe protocols
python scan.py --subnet 192.168.1.0/24 --safe-mode

# Test all protocols (intensive)
python scan.py --subnet 192.168.1.0/24 --intensive-mode

# Test with custom settings
python scan.py --subnet 192.168.1.0/24 --timeout 10 --threads 20
```

### Manual Network Detection
```bash
# Use interactive mode for guided setup
python scan.py --mode interactive
```

## 🐛 Reporting Issues

When reporting issues, please include:

1. **System Information**:
   - Operating System and version
   - Python version (`python --version`)
   - Virtual environment status

2. **Error Details**:
   - Complete error message
   - Command that caused the error
   - Log files from `logs/` directory

3. **Network Environment**:
   - Network topology (if relevant)
   - Firewall/antivirus software
   - Target subnet information

4. **Reproduction Steps**:
   - Exact commands used
   - Expected vs actual behavior
   - Screenshots if applicable

## 📞 Getting Help

- **Documentation**: Check README.md for usage examples
- **Logs**: Review log files in `logs/` directory
- **Interactive Mode**: Use `--mode interactive` for guided operation
- **Safe Mode**: Use `--safe-mode` for non-intrusive scanning
- **Verbose Output**: Add `--verbose` flag for detailed information

## 🔄 Reset Installation

If all else fails, completely reset the installation:

```bash
# Remove virtual environment
rm -rf venv

# Remove logs and reports
rm -rf logs reports

# Reinstall
# Windows:
install.bat

# Linux/macOS:
./install.sh
```