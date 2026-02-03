# 🚀 Quick Start Guide

## Super Easy Setup (Windows)

1. **Double-click `run.bat`** - That's it! 
   - First time: Automatically installs everything
   - Every time after: Just runs the tool

2. **Optional**: Double-click `create-shortcut.bat` to add a desktop shortcut

## Super Easy Setup (Linux/Mac)

1. **Run `./run.sh`** - That's it!
   - First time: Automatically installs everything  
   - Every time after: Just runs the tool

## What You Get

- 🏭 **Industrial Device Discovery**: Find PLCs, HMIs, SCADA systems
- 🌐 **Network Scanning**: Discover all devices on your network
- 🔧 **Network Diagnostics**: Test connectivity and performance
- 🔍 **Targeted Device Analysis**: Deep dive into single device with real-time monitoring
- 📊 **Detailed Reports**: Automatic timestamped reports in Markdown

## Quick Scans

- **Windows**: Double-click `quick-scan.bat` for auto-detected network scan
- **Linux/Mac**: Run `./quick-scan.sh` for auto-detected network scan

## Examples

```bash
# Interactive mode (easiest)
./run.sh

# Direct scan of specific network
./run.sh --mode ics --subnet 192.168.1.0/24

# Safe mode for production networks
./run.sh --mode ics --subnet 10.0.0.0/16 --safe-mode
```

## New Features

### 🔍 Targeted Device Analysis
- **Real-time monitoring** with live performance metrics
- **Comprehensive port scanning** and service detection
- **Link performance analysis** including jitter and packet loss
- **Detailed reports** with recommendations
- **Perfect for** analyzing specific industrial devices or troubleshooting connectivity

## Need Help?

Run the tool and select "Help & Examples" from the menu for detailed guidance.

---

*That's it! No complex setup, no configuration files, just run and go!*