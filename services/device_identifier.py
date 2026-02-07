"""
Device Identifier Service
Centralized service for identifying device types and gathering comprehensive information.
"""
from utils.logger import setup_logger
import socket
import platform

logger = setup_logger("DeviceIdentifier")

# Safe imports for optional dependencies
try:
    from services.snmp_service import SNMPService
    SNMP_AVAILABLE = True
except ImportError:
    logger.warning("SNMP service not available. Install 'pysnmp' for SNMP support.")
    SNMP_AVAILABLE = False
    SNMPService = None

try:
    from services.mdns_service import mDNSService
    MDNS_AVAILABLE = True
except ImportError:
    logger.warning("mDNS service not available. Install 'zeroconf' for mDNS support.")
    MDNS_AVAILABLE = False
    mDNSService = None

try:
    from utils.mac_vendor import MACVendorLookup
    MAC_VENDOR_AVAILABLE = True
except ImportError:
    logger.warning("MAC vendor lookup not available. Install 'netaddr' for vendor identification.")
    MAC_VENDOR_AVAILABLE = False
    MACVendorLookup = None

class DeviceIdentifier:
    """Centralized service for device identification and information gathering."""
    
    def __init__(self):
        self.snmp_service = SNMPService() if SNMP_AVAILABLE and SNMPService else None
        self.mdns_service = mDNSService() if MDNS_AVAILABLE and mDNSService else None
        self.mac_vendor = MACVendorLookup() if MAC_VENDOR_AVAILABLE and MACVendorLookup else None
        self.hostname_cache = {}
        
        # Log available services
        if not self.snmp_service:
            logger.info("SNMP service disabled (library not available)")
        if not self.mdns_service:
            logger.info("mDNS service disabled (library not available)")
        if not self.mac_vendor:
            logger.info("MAC vendor lookup disabled (library not available)")
    
    def resolve_hostname(self, ip, mac=None):
        """
        Resolve hostname using multiple methods.
        
        Methods tried in order:
        1. DNS reverse lookup
        2. SNMP sysName
        3. mDNS/Bonjour
        4. NetBIOS (Windows)
        
        Args:
            ip (str): IP address
            mac (str): MAC address (optional, for better identification)
            
        Returns:
            tuple: (hostname, method_used)
        """
        # Check cache
        if ip in self.hostname_cache:
            return self.hostname_cache[ip]
        
        hostname = None
        method = None
        
        # Method 1: DNS reverse lookup
        try:
            socket.setdefaulttimeout(0.5)
            hostname = socket.gethostbyaddr(ip)[0]
            socket.setdefaulttimeout(None)
            if hostname and hostname != ip:
                method = 'DNS'
                logger.debug(f"Resolved {ip} via DNS: {hostname}")
        except:
            pass
        
        # Method 2: SNMP sysName
        if not hostname and self.snmp_service:
            try:
                snmp_name = self.snmp_service.get_hostname(ip)
                if snmp_name:
                    hostname = snmp_name
                    method = 'SNMP'
                    logger.debug(f"Resolved {ip} via SNMP: {hostname}")
            except:
                pass
        
        # Method 3: mDNS/Bonjour
        if not hostname and self.mdns_service:
            try:
                mdns_name = self.mdns_service.get_hostname(ip, timeout=1)
                if mdns_name:
                    hostname = mdns_name
                    method = 'mDNS'
                    logger.debug(f"Resolved {ip} via mDNS: {hostname}")
            except:
                pass
        
        # Method 4: NetBIOS (Windows only)
        if not hostname and platform.system() == 'Windows':
            try:
                # Try NetBIOS name resolution
                import subprocess
                result = subprocess.run(
                    ['nbtstat', '-A', ip],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if '<00>' in line and 'UNIQUE' in line:
                            parts = line.split()
                            if parts:
                                hostname = parts[0].strip()
                                method = 'NetBIOS'
                                logger.debug(f"Resolved {ip} via NetBIOS: {hostname}")
                                break
            except:
                pass
        
        # Fallback
        if not hostname:
            hostname = "Inconnu"
            method = 'None'
        
        # Cache result
        result = (hostname, method)
        self.hostname_cache[ip] = result
        
        return result
    
    def identify_device_type(self, ip, mac, hostname=None):
        """
        Identify device type using multiple heuristics.
        
        Args:
            ip (str): IP address
            mac (str): MAC address
            hostname (str): Hostname (optional)
            
        Returns:
            str: Device type
        """
        device_type = 'unknown'
        
        # Get vendor from MAC
        vendor = self.mac_vendor.get_vendor(mac) if self.mac_vendor else "Unknown"
        
        # Check if it's the default gateway (likely a router)
        try:
            from utils.network_utils import get_default_gateway
            gateway = get_default_gateway()
            if gateway and ip == gateway:
                return 'router'
        except:
            pass
        
        # Try SNMP detection
        if self.snmp_service:
            try:
                snmp_type = self.snmp_service.detect_device_type(ip)
                if snmp_type:
                    device_type = snmp_type
                    logger.debug(f"Detected {ip} as {device_type} via SNMP")
                    return device_type
            except:
                pass
        
        # Try mDNS detection
        if self.mdns_service:
            try:
                mdns_type = self.mdns_service.detect_device_type(ip)
                if mdns_type:
                    device_type = mdns_type
                    logger.debug(f"Detected {ip} as {device_type} via mDNS")
                    return device_type
            except:
                pass
        
        # Vendor-based detection
        if vendor != "Unknown" and self.mac_vendor:
            if self.mac_vendor.is_known_router_vendor(vendor):
                device_type = 'router'
            elif self.mac_vendor.is_known_printer_vendor(vendor):
                device_type = 'printer'
            elif self.mac_vendor.is_known_mobile_vendor(vendor):
                device_type = 'mobile'
            elif any(v in vendor.lower() for v in ['apple', 'samsung', 'xiaomi', 'huawei', 'oppo', 'vivo']):
                device_type = 'mobile'
            else:
                device_type = 'computer'
        
        # Hostname-based heuristics
        if hostname and hostname not in ["Inconnu", "Unknown"]:
            hostname_lower = hostname.lower()
            if any(keyword in hostname_lower for keyword in ['router', 'gateway', 'gw', 'linksys', 'tplink', 'dlink', 'asus']):
                device_type = 'router'
            elif any(keyword in hostname_lower for keyword in ['switch', 'sw', 'ubiquity', 'unifi']):
                device_type = 'switch'
            elif any(keyword in hostname_lower for keyword in ['printer', 'print', 'hp', 'canon', 'epson', 'brother']):
                device_type = 'printer'
            elif any(keyword in hostname_lower for keyword in ['iphone', 'ipad', 'android', 'phone', 'galaxy', 'pixel', 'redmi']):
                device_type = 'mobile'
            elif any(keyword in hostname_lower for keyword in ['desktop', 'laptop', 'pc', 'workstation', 'macbook', 'surface']):
                device_type = 'computer'
            elif any(keyword in hostname_lower for keyword in ['nas', 'synology', 'qnap', 'server']):
                device_type = 'nas'
        
        logger.debug(f"Identified {ip} as {device_type}")
        return device_type
    
    @staticmethod
    def get_local_hostname():
        """
        Get the hostname of the local device.
        
        Returns:
            str: Local hostname
        """
        try:
            return socket.gethostname()
        except Exception as e:
            logger.error(f"Error getting local hostname: {e}")
            return "PC-Local"

    def get_device_info(self, ip, mac):
        """
        Get comprehensive device information.
        
        Args:
            ip (str): IP address
            mac (str): MAC address
            
        Returns:
            dict: Device information
        """
        info = {
            'ip': ip,
            'mac': mac,
            'hostname': 'Inconnu',
            'hostname_method': 'None',
            'vendor': 'Unknown',
            'device_type': 'unknown',
            'snmp_info': None,
            'mdns_services': []
        }
        
        # Resolve hostname
        hostname, method = self.resolve_hostname(ip, mac)
        info['hostname'] = hostname
        info['hostname_method'] = method
        
        # Get vendor
        vendor = self.mac_vendor.get_vendor(mac) if self.mac_vendor else 'Unknown'
        info['vendor'] = vendor
        
        # Identify device type
        device_type = self.identify_device_type(ip, mac, hostname)
        info['device_type'] = device_type
        
        # Try to get SNMP info
        if self.snmp_service:
            try:
                snmp_info = self.snmp_service.query_device(ip)
                if snmp_info:
                    info['snmp_info'] = snmp_info
            except:
                pass
        
        return info
