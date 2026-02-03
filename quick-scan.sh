3#!/bin/bash

echo "============================================================"
echo " ICS NETWORK DISCOVERY - QUICK SCAN"
echo "============================================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run ./install.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "Failed to activate virtual environment."
    exit 1
fi

echo "Detecting network automatically..."

# Try to detect network using ip command
if command -v ip &> /dev/null; then
    NETWORK=$(ip route | grep -E "192\.168\.|10\.|172\." | head -1 | awk '{print $1}' | grep -E "/[0-9]+$")
elif command -v route &> /dev/null; then
    # Fallback to route command on macOS
    NETWORK=$(route -n get default | grep interface | awk '{print $2}' | xargs ifconfig | grep "inet " | grep -v "127.0.0.1" | head -1 | awk '{print $2}' | sed 's/addr://')
    if [ ! -z "$NETWORK" ]; then
        NETWORK="${NETWORK}/24"  # Assume /24 subnet
    fi
fi

if [ ! -z "$NETWORK" ]; then
    echo "Detected network: $NETWORK"
    echo "Starting ICS discovery scan..."
    python main.py --mode ics --subnet "$NETWORK"
else
    echo "Could not auto-detect network."
    echo "Please specify the network manually:"
    echo "Example: python main.py --mode ics --subnet 192.168.1.0/24"
fi

echo
echo "Quick scan complete!"