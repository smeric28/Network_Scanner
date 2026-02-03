#!/usr/bin/env python3
"""
Test script to verify the unified network interface selection
"""

import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import select_network_interface

def test_network_selection():
    """Test the unified network interface selection."""
    print("Testing unified network interface selection...")
    print("=" * 60)
    
    network = select_network_interface()
    
    if network:
        print(f"\n✅ Selected network: {network}")
    else:
        print("\n❌ No network selected")
    
    return network

if __name__ == "__main__":
    test_network_selection()