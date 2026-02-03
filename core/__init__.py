"""
ICS Network Discovery Tool - Core Module
Contains the main functionality for network discovery, scanning, and reporting.
"""

from .config import Config
from .scanner import (
    NetworkDiscovery, LANScanner, NetworkDiagnostics, TargetScanner,
    Device, NetworkInterface, LANDevice, DiagnosticResult, PerformanceMetrics
)
from .reporter import MarkdownReporter
from .utils import (
    setup_logging, get_icon, print_header, print_section,
    validate_subnet, validate_ip, ping_host, resolve_hostname, test_port,
    get_local_networks, format_duration, create_progress_bar,
    ensure_directory, ProgressTracker
)

__version__ = "2.0.0"
__author__ = "ICS Security Team"
__description__ = "Industrial Control System Network Discovery Tool"

__all__ = [
    # Configuration
    'Config',
    
    # Scanners
    'NetworkDiscovery',
    'LANScanner', 
    'NetworkDiagnostics',
    'TargetScanner',
    
    # Data structures
    'Device',
    'NetworkInterface',
    'LANDevice',
    'DiagnosticResult',
    'PerformanceMetrics',
    
    # Reporting
    'MarkdownReporter',
    
    # Utilities
    'setup_logging',
    'get_icon',
    'print_header',
    'print_section',
    'validate_subnet',
    'validate_ip',
    'ping_host',
    'resolve_hostname',
    'test_port',
    'get_local_networks',
    'format_duration',
    'create_progress_bar',
    'ensure_directory',
    'ProgressTracker'
]