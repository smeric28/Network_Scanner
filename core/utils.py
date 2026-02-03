"""
Common utilities and helper functions for the ICS Network Discovery Tool.
Contains shared functionality used across multiple modules.
"""

import os
import sys
import time
import logging
import platform
import ipaddress
import socket
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple


def add_timestamp_to_filename(filepath: str) -> str:
    """Add timestamp to filename before extension."""
    path, ext = os.path.splitext(filepath)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f"{path}_{timestamp}{ext}"


def is_windows_terminal() -> bool:
    """Check if running in Windows terminal that supports Unicode."""
    return platform.system() == "Windows" and os.environ.get('WT_SESSION')


def get_icon(emoji: str, ascii_fallback: str) -> str:
    """Get emoji icon or ASCII fallback based on terminal capabilities."""
    if is_windows_terminal():
        return emoji
    return ascii_fallback


def setup_logging(verbose: bool = False) -> logging.Logger:
    """Setup logging configuration."""
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    
    # Setup logging
    log_level = logging.DEBUG if verbose else logging.INFO
    log_filename = f"logs/ics_discovery_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler(sys.stdout) if verbose else logging.NullHandler()
        ]
    )
    
    return logging.getLogger(__name__)


def validate_subnet(subnet: str) -> bool:
    """Validate if subnet string is a valid network."""
    try:
        ipaddress.IPv4Network(subnet, strict=False)
        return True
    except (ipaddress.AddressValueError, ValueError):
        return False


def validate_ip(ip: str) -> bool:
    """Validate if string is a valid IP address."""
    try:
        ipaddress.IPv4Address(ip)
        return True
    except ipaddress.AddressValueError:
        return False


def ping_host(ip: str, timeout: int = 3) -> Tuple[bool, float]:
    """Ping a single host and return success status and response time."""
    import subprocess
    
    try:
        param = "-n" if platform.system().lower() == "windows" else "-c"
        start_time = time.time()
        
        result = subprocess.run(
            ["ping", param, "1", ip], 
            capture_output=True, 
            text=True, 
            timeout=timeout
        )
        
        response_time = time.time() - start_time
        return result.returncode == 0, response_time
        
    except subprocess.TimeoutExpired:
        return False, timeout
    except Exception:
        return False, 0.0


def resolve_hostname(ip: str) -> str:
    """Resolve hostname for IP address."""
    try:
        return socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror):
        return ""


def test_port(ip: str, port: int, timeout: int = 3) -> bool:
    """Test if a port is open on a host."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            result = sock.connect_ex((ip, port))
            return result == 0
    except Exception:
        return False


def get_local_networks() -> List[str]:
    """Get local network ranges from system interfaces."""
    networks = []
    
    try:
        if platform.system().lower() == "windows":
            import subprocess
            import json
            
            cmd = [
                "powershell",
                "-Command",
                "Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.PrefixOrigin -ne 'WellKnown'} | Select-Object IPAddress,PrefixLength | ConvertTo-Json"
            ]
            output = subprocess.check_output(cmd, encoding="utf-8")
            data = json.loads(output)
            
            if isinstance(data, dict):
                data = [data]
            
            for item in data:
                ip = item["IPAddress"]
                prefix = item["PrefixLength"]
                try:
                    network = str(ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False))
                    if not network.startswith("127.") and not network.startswith("169.254."):
                        networks.append(network)
                except:
                    continue
                    
        else:
            import subprocess
            
            output = subprocess.check_output("ip -o -f inet addr show", shell=True, encoding="utf-8")
            for line in output.splitlines():
                if "inet " in line:
                    parts = line.split()
                    ip_cidr = parts[3]
                    try:
                        network = str(ipaddress.IPv4Network(ip_cidr, strict=False))
                        if not network.startswith("127.") and not network.startswith("169.254."):
                            networks.append(network)
                    except:
                        continue
                        
    except Exception as e:
        logging.getLogger(__name__).error(f"Failed to get local networks: {e}")
    
    return networks


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m{secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h{minutes}m"


def create_progress_bar(current: int, total: int, width: int = 40) -> str:
    """Create a visual progress bar."""
    if total == 0:
        return "░" * width
    
    filled_length = int(width * current // total)
    bar = '█' * filled_length + '░' * (width - filled_length)
    return bar


def print_header(title: str, width: int = 60) -> None:
    """Print a formatted header."""
    print("\n" + "=" * width)
    print(f" {title}")
    print("=" * width)


def print_section(title: str, icon: str = "", width: int = 60) -> None:
    """Print a formatted section header."""
    if icon:
        title = f"{icon} {title}"
    print(f"\n{title}")
    print("-" * len(title))


def ensure_directory(path: str) -> None:
    """Ensure directory exists, create if it doesn't."""
    os.makedirs(path, exist_ok=True)


class ProgressTracker:
    """Thread-safe progress tracker with rate limiting."""
    
    def __init__(self, total: int, description: str = "Progress", update_interval: float = 0.1):
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = time.time()
        self.last_update = 0
        self.update_interval = update_interval
        
        import threading
        self.lock = threading.Lock()
    
    def update(self, increment: int = 1):
        """Update progress and display status with rate limiting."""
        with self.lock:
            self.current += increment
            current_time = time.time()
            
            # Rate limit display updates for better performance
            if current_time - self.last_update >= self.update_interval or self.current >= self.total:
                self._display_progress()
                self.last_update = current_time
    
    def _display_progress(self):
        """Display the current progress with performance metrics."""
        elapsed = time.time() - self.start_time
        percentage = (self.current / self.total) * 100 if self.total > 0 else 0
        
        # Calculate performance metrics
        rate_str, eta_str = self._calculate_performance_metrics(elapsed)
        
        # Create progress bar
        bar = create_progress_bar(self.current, self.total)
        
        # Build progress line
        progress_line = f'{self.description}: [{bar}] {self.current}/{self.total} ({percentage:.1f}%) | {rate_str} | {eta_str}'
        
        # Clear the line and write progress
        sys.stdout.write('\r' + progress_line)
        sys.stdout.flush()
        
        if self.current >= self.total:
            elapsed_str = format_duration(elapsed)
            sys.stdout.write(f" | Completed in {elapsed_str}\n")
            sys.stdout.flush()
    
    def _calculate_performance_metrics(self, elapsed: float) -> Tuple[str, str]:
        """Calculate performance metrics for display."""
        if self.current > 0 and elapsed > 0:
            rate = self.current / elapsed
            eta = (self.total - self.current) / rate if rate > 0 else 0
            eta_str = f"ETA: {int(eta)}s" if eta < 3600 else f"ETA: {int(eta/60)}m"
            rate_str = f"{rate:.1f}/s"
        else:
            eta_str = "ETA: --"
            rate_str = "--/s"
        return rate_str, eta_str