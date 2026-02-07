import socket
import threading
from scapy.all import ARP, Ether, srp, sniff, DHCP
from models.device import Device
from utils.logger import setup_logger
from config.constants import STATUS_ONLINE
from services.device_identifier import DeviceIdentifier
from utils.network_utils import get_active_interfaces, calculate_scan_range, get_default_gateway
import concurrent.futures

logger = setup_logger("NetworkScanner")

class NetworkScanner:
    def __init__(self):
        self.dhcp_thread = None
        self.stop_dhcp = False
        self.detected_callback = None
        self.device_identifier = DeviceIdentifier()

    def get_local_ip_info(self):
        """Get the local IP address using robust fallbacks."""
        try:
            # 1. Try connecting to Google DNS (works if online)
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            try:
                # 2. Try hostname resolution (works on some LANs)
                return socket.gethostbyname(socket.gethostname())
            except:
                # 3. Use netifaces as fallback
                try:
                    interfaces = get_active_interfaces()
                    if interfaces:
                        return interfaces[0]['ip']
                except:
                    pass
                return "127.0.0.1"

    def resolve_hostname(self, ip):
        """
        Attempts to resolve hostname via Reverse DNS / NetBIOS (socket).
        DEPRECATED: Use DeviceIdentifier.resolve_hostname instead.
        """
        try:
            socket.setdefaulttimeout(0.5)
            name = socket.gethostbyaddr(ip)[0]
            socket.setdefaulttimeout(None)
            return name
        except (socket.herror, socket.gaierror, socket.timeout):
            return "Inconnu"
        except Exception:
            return "Inconnu"

    def _enrich_device(self, device):
        """
        Enrich device with additional information using DeviceIdentifier.
        
        Args:
            device (Device): Device object to enrich
        """
        try:
            # Get comprehensive device info
            info = self.device_identifier.get_device_info(device.ip, device.mac)
            
            # Update device with enriched information
            device.hostname = info['hostname']
            device.hostname_method = info['hostname_method']
            device.manufacturer = info['vendor']
            device.vendor = info['vendor']
            device.detailed_type = info['device_type']
            device.device_type = info['device_type']
            device.snmp_info = info['snmp_info']
            device.mdns_services = info.get('mdns_services', [])
            
            logger.info(f"Enriched device {device.ip}: {device.hostname} ({device.manufacturer}) - {device.detailed_type}")
            
        except Exception as e:
            logger.error(f"Error enriching device {device.ip}: {e}")

    def scan_network(self, enrich=True):
        """
        Active ARP scan using Scapy with optional device enrichment.
        
        Args:
            enrich (bool): Whether to enrich devices with additional info (SNMP, mDNS, etc.)
        
        Returns:
            list: List of Device objects
        """
        devices = []
        
        # Get all active network interfaces
        try:
            interfaces = get_active_interfaces()
            if not interfaces:
                logger.warning("No active network interfaces found.")
                return []
            
            logger.info(f"Found {len(interfaces)} active network interface(s)")
            
            # Scan each interface's network
            for iface_info in interfaces:
                network_range = iface_info['network']
                iface_name = iface_info['interface']
                
                logger.info(f"Scanning network {network_range} on interface {iface_name}...")
                
                try:
                    # Create ARP request packet
                    arp = ARP(pdst=network_range)
                    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
                    packet = ether/arp

                    # Send packet and capture response
                    result = srp(packet, timeout=3, verbose=0, iface=None)[0]

                    for sent, received in result:
                        ip = received.psrc
                        mac = received.hwsrc.upper()
                        
                        # Check if device already found (avoid duplicates)
                        if not any(d.ip == ip for d in devices):
                            # Create basic device
                            device = Device(ip, mac, hostname="Inconnu", status=STATUS_ONLINE)
                            devices.append(device)
                            logger.debug(f"Found device: {ip} - {mac}")

                except PermissionError:
                    logger.error(f"Scapy scan failed on {iface_name}: Permission denied. Run as Admin.")
                except Exception as e:
                    logger.error(f"Scapy scan failed on {iface_name}: {e}")
                    
        except Exception as e:
            logger.error(f"Error getting network interfaces: {e}")
            # Fallback to old method
            local_ip = self.get_local_ip_info()
            if local_ip != "127.0.0.1":
                target_ip = ".".join(local_ip.split('.')[:3]) + ".0/24"
                logger.info(f"Fallback: Scanning {target_ip}...")
                
                try:
                    arp = ARP(pdst=target_ip)
                    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
                    packet = ether/arp
                    result = srp(packet, timeout=3, verbose=0, iface=None)[0]
                    
                    for sent, received in result:
                        ip = received.psrc
                        mac = received.hwsrc.upper()
                        device = Device(ip, mac, hostname="Inconnu", status=STATUS_ONLINE)
                        devices.append(device)
                        
                except Exception as e:
                    logger.error(f"Fallback scan failed: {e}")
        
        logger.info(f"Active scan complete. Found {len(devices)} devices.")
        
        # Enrich devices with additional information
        if enrich and devices:
            logger.info("Enriching devices with additional information...")
            
            # Use thread pool for parallel enrichment (faster)
            with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                executor.map(self._enrich_device, devices)
            
            logger.info("Device enrichment complete.")
        
        return devices

    def _dhcp_handler(self, packet):
        if DHCP in packet:
            try:
                if packet.haslayer(Ether):
                    mac = packet[Ether].src.upper()
                else:
                    return

                ip = "0.0.0.0" 
                hostname = "Unknown"
                
                for opt in packet[DHCP].options:
                    if isinstance(opt, tuple) and opt[0] == 'hostname':
                        hostname = opt[1].decode() if isinstance(opt[1], bytes) else str(opt[1])

                logger.info(f"DHCP Packet detected from {mac} ({hostname})")
                
                if self.detected_callback:
                    dev = Device(ip, mac, hostname, status=STATUS_ONLINE)
                    self.detected_callback(dev)

            except Exception as e:
                logger.error(f"Error parsing DHCP: {e}")

    def start_dhcp_listener(self, callback=None):
        """Starts a background thread to listen for DHCP packets."""
        self.detected_callback = callback
        self.stop_dhcp = False
        
        def listen():
            logger.info("Starting DHCP listener...")
            sniff(filter="udp and (port 67 or 68)", prn=self._dhcp_handler, store=0)
        
        self.dhcp_thread = threading.Thread(target=listen, daemon=True)
        self.dhcp_thread.start()
