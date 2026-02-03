#!/usr/bin/env python3
"""
Test suite for the ICS Network Discovery Tool.
Tests core functionality including targeted scanning, network utilities, and configuration.
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add core module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'core'))

from core.scanner import TargetScanner, LANScanner, NetworkDiagnostics
from core.config import Config
from core.utils import validate_ip, validate_subnet, ping_host


class TestTargetedScan(unittest.TestCase):
    """Test targeted scanning functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.target = "8.8.8.8"
        self.scanner = TargetScanner(self.target)
    
    def test_scanner_initialization(self):
        """Test scanner initialization."""
        self.assertEqual(self.scanner.target, self.target)
        self.assertEqual(self.scanner.snmp_community, "public")
    
    def test_invalid_target(self):
        """Test invalid target handling."""
        with self.assertRaises(ValueError):
            TargetScanner("invalid.target.address")
    
    def test_ping_test(self):
        """Test ping functionality."""
        is_reachable, response_time = self.scanner._ping_test()
        self.assertIsInstance(is_reachable, bool)
        self.assertIsInstance(response_time, float)
        self.assertGreaterEqual(response_time, 0)
    
    def test_port_test(self):
        """Test port scanning functionality."""
        # Test DNS port (should be open on 8.8.8.8)
        is_open = self.scanner._test_port(53)
        self.assertTrue(is_open)
        
        # Test unlikely port (should be closed)
        is_open = self.scanner._test_port(12345)
        self.assertFalse(is_open)


class TestNetworkUtils(unittest.TestCase):
    """Test network utility functions."""
    
    def test_validate_ip(self):
        """Test IP address validation."""
        self.assertTrue(validate_ip("192.168.1.1"))
        self.assertTrue(validate_ip("8.8.8.8"))
        self.assertFalse(validate_ip("256.256.256.256"))
        self.assertFalse(validate_ip("not.an.ip"))
        self.assertFalse(validate_ip(""))
    
    def test_validate_subnet(self):
        """Test subnet validation."""
        self.assertTrue(validate_subnet("192.168.1.0/24"))
        self.assertTrue(validate_subnet("10.0.0.0/8"))
        self.assertFalse(validate_subnet("192.168.1.0/33"))
        self.assertFalse(validate_subnet("not.a.subnet"))
        self.assertFalse(validate_subnet(""))
    
    def test_ping_host(self):
        """Test ping functionality."""
        # Test reachable host
        is_reachable, response_time = ping_host("8.8.8.8", timeout=3)
        self.assertIsInstance(is_reachable, bool)
        self.assertIsInstance(response_time, float)
        
        # Test unreachable host
        is_reachable, response_time = ping_host("192.0.2.1", timeout=1)  # RFC5737 test address
        self.assertIsInstance(is_reachable, bool)
        self.assertIsInstance(response_time, float)


class TestConfig(unittest.TestCase):
    """Test configuration functionality."""
    
    def test_config_creation(self):
        """Test config creation."""
        config = Config(subnet="192.168.1.0/24")
        self.assertEqual(config.subnet, "192.168.1.0/24")
        self.assertEqual(config.snmp_community, "public")
        self.assertEqual(config.timeout, 3)
        self.assertFalse(config.safe_mode)
    
    def test_invalid_subnet(self):
        """Test invalid subnet handling."""
        with self.assertRaises(ValueError):
            Config(subnet="invalid.subnet")
    
    def test_get_ip_range(self):
        """Test IP range generation."""
        config = Config(subnet="192.168.1.0/30")  # Small subnet for testing
        ip_range = config.get_ip_range()
        self.assertEqual(len(ip_range), 2)  # .1 and .2
        self.assertIn("192.168.1.1", ip_range)
        self.assertIn("192.168.1.2", ip_range)
    
    def test_get_all_ports(self):
        """Test port list generation."""
        config = Config(subnet="192.168.1.0/24")
        all_ports = config.get_all_ports()
        self.assertIsInstance(all_ports, list)
        self.assertGreater(len(all_ports), 0)
        self.assertIn(80, all_ports)  # HTTP
        self.assertIn(502, all_ports)  # Modbus
    
    def test_is_industrial_port(self):
        """Test industrial port identification."""
        config = Config(subnet="192.168.1.0/24")
        self.assertTrue(config.is_industrial_port(502))  # Modbus
        self.assertTrue(config.is_industrial_port(44818))  # EtherNet/IP
        self.assertFalse(config.is_industrial_port(80))  # HTTP


class TestLANScanner(unittest.TestCase):
    """Test LAN scanning functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.scanner = LANScanner()
    
    def test_scanner_initialization(self):
        """Test scanner initialization."""
        self.assertIsNotNone(self.scanner.logger)
    
    @patch('subprocess.check_output')
    def test_get_network_interfaces_windows(self, mock_subprocess):
        """Test network interface detection on Windows."""
        # Mock Windows PowerShell output
        mock_subprocess.return_value = '''[
            {
                "InterfaceAlias": "Ethernet",
                "IPAddress": "192.168.1.100",
                "PrefixLength": 24
            }
        ]'''
        
        with patch('platform.system', return_value='Windows'):
            interfaces = self.scanner.get_network_interfaces()
            self.assertGreater(len(interfaces), 0)


class TestNetworkDiagnostics(unittest.TestCase):
    """Test network diagnostics functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.diagnostics = NetworkDiagnostics()
    
    def test_diagnostics_initialization(self):
        """Test diagnostics initialization."""
        self.assertIsNotNone(self.diagnostics.logger)
    
    def test_dns_resolution(self):
        """Test DNS resolution test."""
        result = self.diagnostics._test_dns_resolution()
        self.assertIsInstance(result.status, bool)
        self.assertEqual(result.test_name, "DNS Resolution")
    
    def test_internet_connectivity(self):
        """Test internet connectivity test."""
        result = self.diagnostics._test_internet_connectivity()
        self.assertIsInstance(result.status, bool)
        self.assertEqual(result.test_name, "Internet Connectivity")


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print(" RUNNING ICS NETWORK DISCOVERY TOOL TESTS")
    print("=" * 60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestTargetedScan))
    suite.addTests(loader.loadTestsFromTestCase(TestNetworkUtils))
    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestLANScanner))
    suite.addTests(loader.loadTestsFromTestCase(TestNetworkDiagnostics))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print(f" TEST SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\nOverall result: {'✅ PASSED' if success else '❌ FAILED'}")
    
    return success


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)