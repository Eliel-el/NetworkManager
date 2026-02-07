"""
Network Utilities
Helper functions for network operations and interface detection.
"""
import psutil
import ipaddress
import platform
import ctypes
from ctypes import wintypes
from utils.logger import setup_logger

logger = setup_logger("NetworkUtils")

def get_active_interfaces():
    """
    Get all active network interfaces with their IP addresses and netmasks.
    
    Returns:
        list: List of dicts with 'interface', 'ip', 'netmask', 'network' keys
    """
    active_interfaces = []
    
    try:
        # Get all network interfaces using psutil
        net_if_addrs = psutil.net_if_addrs()
        net_if_stats = psutil.net_if_stats()
        
        for iface_name, addrs in net_if_addrs.items():
            # Check if interface is up
            if iface_name in net_if_stats and net_if_stats[iface_name].isup:
                for addr in addrs:
                    # Only process IPv4 addresses
                    if addr.family == 2:  # AF_INET (IPv4)
                        ip = addr.address
                        netmask = addr.netmask
                        
                        # Skip loopback
                        if ip.startswith('127.'):
                            continue
                        
                        # Skip link-local
                        if ip.startswith('169.254.'):
                            continue
                        
                        if ip and netmask:
                            try:
                                # Calculate network address
                                network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
                                
                                active_interfaces.append({
                                    'interface': iface_name,
                                    'ip': ip,
                                    'netmask': netmask,
                                    'network': str(network),
                                    'cidr': network.prefixlen
                                })
                            except Exception as e:
                                logger.debug(f"Error processing interface {iface_name}: {e}")
                            
    except Exception as e:
        logger.error(f"Error getting active interfaces: {e}")
    
    return active_interfaces

def _get_windows_media_type(interface_name):
    """
    Use PowerShell to get the media type of an interface.
    Returns: '802.3' (Ethernet), '802.11' (WiFi), or None
    """
    import subprocess
    try:
        # Get-NetAdapter -Name "..." | Select-Object -ExpandProperty MediaType
        cmd = f'powershell -Command "Get-NetAdapter -Name \'{interface_name}\' | Select-Object -ExpandProperty MediaType"'
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=2, shell=True)
        if result.returncode == 0:
            media_type = result.stdout.strip()
            if "802.3" in media_type: return "802.3"
            if "802.11" in media_type: return "802.11"
    except:
        pass
    return None

def get_connection_type():
    """
    Determine the current connection type (WIFI, LAN, or UNKNOWN).
    Based on the interface that holds the default gateway.
    """
    try:
        gateway = get_default_gateway()
        if not gateway:
            return "UNKNOWN"
            
        interfaces = get_active_interfaces()
        # Find which local interface is in the same subnet as the gateway
        active_iface = None
        for iface in interfaces:
            ip = iface['ip']
            netmask = iface['netmask']
            network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
            if ipaddress.IPv4Address(gateway) in network:
                active_iface = iface
                break
        
        if not active_iface:
            return "UNKNOWN"
            
        name = active_iface['interface']
        
        # 1. Try robust check for Windows via PowerShell
        if platform.system() == "Windows":
            mtype = _get_windows_media_type(name)
            if mtype == "802.11": return "WIFI"
            if mtype == "802.3": return "LAN"
                
        # 2. Fallback to name matching
        name_lower = name.lower()
        if "wi-fi" in name_lower or "wlan" in name_lower or "wireless" in name_lower or "802.11" in name_lower:
            return "WIFI"
        if "ethernet" in name_lower or "eth" in name_lower or "lan" in name_lower or "local area" in name_lower:
            return "LAN"
                            
    except Exception as e:
        logger.error(f"Error getting connection type: {e}")
        
    return "UNKNOWN"

def get_interface_type(interface_name):
    """
    Determine if an interface is WiFi or Ethernet.
    
    Args:
        interface_name (str): Interface name
        
    Returns:
        str: 'wifi', 'ethernet', or 'unknown'
    """
    iface_lower = interface_name.lower()
    
    # Common WiFi interface patterns
    wifi_patterns = ['wi-fi', 'wifi', 'wlan', 'wireless', '802.11']
    if any(pattern in iface_lower for pattern in wifi_patterns):
        return 'wifi'
    
    # Common Ethernet interface patterns
    ethernet_patterns = ['ethernet', 'eth', 'lan', 'local area']
    if any(pattern in iface_lower for pattern in ethernet_patterns):
        return 'ethernet'
    
    return 'unknown'

def calculate_scan_range(ip, netmask):
    """
    Calculate the network range to scan based on IP and netmask.
    
    Args:
        ip (str): IP address
        netmask (str): Netmask
        
    Returns:
        str: Network range in CIDR notation (e.g., "192.168.1.0/24")
    """
    try:
        network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
        return str(network)
    except Exception as e:
        logger.error(f"Error calculating scan range: {e}")
        # Fallback to /24
        base_ip = ".".join(ip.split('.')[:3]) + ".0"
        return f"{base_ip}/24"

def is_private_ip(ip):
    """
    Check if an IP address is private (RFC 1918).
    
    Args:
        ip (str): IP address
        
    Returns:
        bool: True if private, False otherwise
    """
    try:
        ip_obj = ipaddress.IPv4Address(ip)
        return ip_obj.is_private
    except:
        return False

def get_network_name():
    """
    Get the name of the connected network (SSID for WiFi or generic name for LAN).
    
    Returns:
        str: Network name
    """
    import platform
    import subprocess
    
    system = platform.system()
    
    if system == "Windows":
        try:
            # Try to get WiFi SSID via netsh
            # Use capture_output=True but DON'T use text=True to avoid encoding crashes
            result = subprocess.run(['netsh', 'wlan', 'show', 'interfaces'], 
                                  capture_output=True, timeout=2)
            
            if result.returncode == 0:
                # Robust decoding attempt
                output = ""
                for enc in ['utf-8', 'cp850', 'cp1252']:
                    try:
                        output = result.stdout.decode(enc)
                        break
                    except UnicodeDecodeError:
                        continue
                
                if not output:
                    output = result.stdout.decode('utf-8', errors='replace')

                for line in output.split('\n'):
                    line = line.strip()
                    if ":" in line and ("SSID" in line or "Profil" in line) and "BSSID" not in line:
                        parts = line.split(":", 1)
                        if len(parts) > 1:
                            ssid = parts[1].strip()
                            if ssid:
                                return ssid
            
            # Fallback to interface name if not WiFi or no SSID
            interfaces = get_active_interfaces()
            if interfaces:
                # Prioritize ethernet/LAN looking names
                for iface in interfaces:
                    name = iface['interface'].lower()
                    if 'ethernet' in name or 'lan' in name or 'local' in name:
                        return f"Réseau Filaire ({iface['interface']})"
                return f"Connecté ({interfaces[0]['interface']})"
                
        except Exception as e:
            logger.debug(f"Error getting network name on Windows: {e}")
            
    elif system == "Linux":
        try:
            # Try nmcli for SSID
            result = subprocess.run(['nmcli', '-t', '-f', 'active,ssid', 'dev', 'wifi'], 
                                  capture_output=True, text=True, timeout=2)
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if line.startswith('oui:'):
                        return line.split(':')[1]
        except:
            pass
            
    return "Réseau Local"

def get_default_gateway():
    """
    Get the default gateway IP address.
    Robust implementation for Windows and Linux.
    """
    import platform
    import subprocess
    
    system = platform.system()
    
    if system == "Windows":
        try:
            # Use 'route print' and parse for the default gateway
            result = subprocess.run(['route', 'print', '0.0.0.0'], 
                                  capture_output=True, text=True, timeout=2)
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines:
                    if '0.0.0.0' in line and ('Masque' in line or 'Netmask' in line or '0.0.0.0' in line):
                        parts = line.split()
                        # Typical format: 0.0.0.0 0.0.0.0 192.168.1.1 192.168.1.100 25
                        if len(parts) >= 3:
                            gateway = parts[2]
                            if gateway != '0.0.0.0' and gateway.count('.') == 3:
                                return gateway
        except Exception as e:
            logger.debug(f"Error getting gateway via route print: {e}")
            
    elif system == "Linux":
        try:
            # User's suggested 'ip route' logic
            result = subprocess.run(['ip', 'route'], capture_output=True, text=True, timeout=2)
            if result.returncode == 0:
                for line in result.stdout.splitlines():
                    if "default" in line:
                        parts = line.split()
                        if len(parts) >= 3:
                            return parts[2]
        except:
            pass
            
    return None

def is_port_open(ip, port, timeout=1):
    """
    Check if a specific port is open on a target IP.
    
    Args:
        ip (str): Target IP address
        port (int): Port number
        timeout (float): Connection timeout
        
    Returns:
        bool: True if open, False otherwise
    """
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex((ip, port)) == 0
    except:
        return False
