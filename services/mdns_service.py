"""
mDNS/Bonjour Service for device discovery
Discovers devices using multicast DNS (Zeroconf/Bonjour protocol).
"""
from zeroconf import ServiceBrowser, Zeroconf, ServiceListener
from utils.logger import setup_logger
import threading
import time

logger = setup_logger("mDNSService")

class mDNSListener(ServiceListener):
    """Listener for mDNS service discoveries."""
    
    def __init__(self):
        self.discovered_devices = {}
        self.lock = threading.Lock()
    
    def add_service(self, zeroconf, service_type, name):
        """Called when a service is discovered."""
        try:
            info = zeroconf.get_service_info(service_type, name)
            if info:
                with self.lock:
                    # Extract IP addresses
                    addresses = [addr for addr in info.parsed_addresses()]
                    
                    # Extract hostname
                    hostname = info.server.rstrip('.')
                    
                    # Store device info
                    for addr in addresses:
                        if addr not in self.discovered_devices:
                            self.discovered_devices[addr] = {
                                'hostname': hostname,
                                'services': [],
                                'properties': {}
                            }
                        
                        # Add service type
                        if service_type not in self.discovered_devices[addr]['services']:
                            self.discovered_devices[addr]['services'].append(service_type)
                        
                        # Add properties
                        if info.properties:
                            self.discovered_devices[addr]['properties'].update(info.properties)
                    
                    logger.debug(f"mDNS: Discovered {hostname} at {addresses} - {service_type}")
        except Exception as e:
            logger.debug(f"Error processing mDNS service: {e}")
    
    def remove_service(self, zeroconf, service_type, name):
        """Called when a service is removed."""
        pass
    
    def update_service(self, zeroconf, service_type, name):
        """Called when a service is updated."""
        pass

class mDNSService:
    """Service for mDNS/Bonjour device discovery."""
    
    # Common service types to browse
    SERVICE_TYPES = [
        "_http._tcp.local.",
        "_ssh._tcp.local.",
        "_smb._tcp.local.",
        "_afpovertcp._tcp.local.",  # Apple Filing Protocol
        "_airplay._tcp.local.",      # AirPlay
        "_printer._tcp.local.",      # Printers
        "_ipp._tcp.local.",          # Internet Printing Protocol
        "_device-info._tcp.local.",  # Device info
        "_workstation._tcp.local.",  # Workstations
    ]
    
    def __init__(self):
        self.zeroconf = None
        self.listener = None
        self.browsers = []
        self.running = False
    
    def start_discovery(self, duration=3):
        """
        Start mDNS discovery for a specified duration.
        
        Args:
            duration (int): How long to listen in seconds
            
        Returns:
            dict: Discovered devices {ip: {hostname, services, properties}}
        """
        try:
            logger.info("Starting mDNS discovery...")
            
            self.zeroconf = Zeroconf()
            self.listener = mDNSListener()
            self.browsers = []
            
            # Browse for each service type
            for service_type in self.SERVICE_TYPES:
                try:
                    browser = ServiceBrowser(self.zeroconf, service_type, self.listener)
                    self.browsers.append(browser)
                except Exception as e:
                    logger.debug(f"Could not browse {service_type}: {e}")
            
            # Wait for discoveries
            self.running = True
            time.sleep(duration)
            self.running = False
            
            # Get results
            devices = dict(self.listener.discovered_devices)
            
            logger.info(f"mDNS discovery complete. Found {len(devices)} devices.")
            
            # Cleanup
            self.stop_discovery()
            
            return devices
            
        except Exception as e:
            logger.error(f"mDNS discovery error: {e}")
            self.stop_discovery()
            return {}
    
    def stop_discovery(self):
        """Stop mDNS discovery and cleanup."""
        try:
            self.running = False
            if self.zeroconf:
                self.zeroconf.close()
                self.zeroconf = None
            self.browsers = []
        except Exception as e:
            logger.debug(f"Error stopping mDNS: {e}")
    
    def get_hostname(self, ip_address, timeout=2):
        """
        Try to get hostname for a specific IP via mDNS.
        
        Args:
            ip_address (str): IP address
            timeout (int): Timeout in seconds
            
        Returns:
            str: Hostname or None
        """
        devices = self.start_discovery(duration=timeout)
        if ip_address in devices:
            return devices[ip_address].get('hostname')
        return None
    
    def detect_device_type(self, ip_address, services=None):
        """
        Detect device type based on mDNS services.
        
        Args:
            ip_address (str): IP address
            services (list): List of service types (optional)
            
        Returns:
            str: Device type or None
        """
        if not services:
            devices = self.start_discovery(duration=2)
            if ip_address in devices:
                services = devices[ip_address].get('services', [])
            else:
                return None
        
        services_str = ' '.join(services).lower()
        
        # Printer detection
        if '_printer' in services_str or '_ipp' in services_str:
            return 'printer'
        
        # Apple device detection
        if '_airplay' in services_str or '_afpovertcp' in services_str:
            return 'apple_device'
        
        # Workstation/Computer
        if '_workstation' in services_str or '_smb' in services_str:
            return 'computer'
        
        return None
