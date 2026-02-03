#!/bin/bash

echo "============================================================"
echo " ICS NETWORK DISCOVERY TOOL - INSTALLATION"
echo "============================================================"
echo

# Check if Python 3.7+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    echo "Please install Python 3.7 or later"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "✅ Found Python $PYTHON_VERSION"

# Verify Python version is 3.7+
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 7 ]); then
    echo "❌ Python 3.7 or later is required"
    echo "Current version: $PYTHON_VERSION"
    exit 1
fi

# Create virtual environment
echo
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists, removing old one..."
    rm -rf venv
fi

python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created"

# Activate virtual environment
echo
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo
echo "📚 Installing Python packages..."
pip install scapy pysnmp pymodbus ping3 requests psutil netifaces

# Install development dependencies
echo
echo "🧪 Installing development dependencies..."
pip install pytest pytest-cov

# Create directories
echo
echo "📁 Creating directories..."
mkdir -p reports
mkdir -p logs

# Make scripts executable
echo
echo "🔧 Setting script permissions..."
chmod +x run.sh
chmod +x quick-scan.sh

echo
echo "============================================================"
echo " INSTALLATION COMPLETE"
echo "============================================================"
echo
echo "✅ ICS Network Discovery Tool is ready to use!"
echo
echo "🚀 To get started:"
echo "   1. Activate the virtual environment: source venv/bin/activate"
echo "   2. Run the tool: python main.py"
echo
echo "📖 Usage examples:"
echo "   python main.py                                    # Interactive mode"
echo "   python main.py --mode ics --subnet 192.168.1.0/24 # ICS discovery"
echo "   python main.py --mode lan --threads 50            # LAN discovery"
echo "   python main.py --mode diagnostics                 # Network diagnostics"
echo
echo "🔧 For easier execution, you can also use: ./run.sh"
echo
echo "Note: On some systems, you may need to run with sudo for network scanning"