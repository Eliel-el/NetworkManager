"""
DHCP Listener Service
Real-time detection of network events through DHCP packet monitoring.
"""
import threading
from scapy.all import sniff, DHCP, Ether, IP
from utils.logger import setup_logger

logger = setup_logger("DHCPListener")

class DHCPListener:
    """
    Listens for DHCP packets to detect network events in real-time.
    
    This provides event-driven network detection instead of constant scanning.
    """
    
    # DHCP Message Types
    DHCP_DISCOVER = 1  # Client searching for DHCP server
    DHCP_OFFER = 2     # Server offering IP
    DHCP_REQUEST = 3   # Client requesting IP
    DHCP_ACK = 5       # Server acknowledging
    DHCP_RELEASE = 7   # Client releasing IP
    
    def __init__(self, on_device_connect=None, on_device_disconnect=None):
        """
        Initialize DHCP listener.
        
        Args:
            on_device_connect: Callback(mac, ip, hostname) when device connects
            on_device_disconnect: Callback(mac, ip) when device disconnects
        """
        self.on_device_connect = on_device_connect
        self.on_device_disconnect = on_device_disconnect
        self.running = False
        self.thread = None
        self.seen_devices = set()  # Track seen MAC addresses
    
    def start(self):
        """Start listening for DHCP packets in a separate thread."""
        if self.running:
            logger.warning("DHCP listener already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._listen, daemon=True)
        self.thread.start()
        logger.info("DHCP listener started")
    
    def stop(self):
        """Stop listening for DHCP packets."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("DHCP listener stopped")
    
    def _listen(self):
        """Listen for DHCP packets (runs in separate thread)."""
        try:
            logger.info("Starting DHCP packet sniffing...")
            
            # Sniff DHCP packets (UDP port 67 and 68)
            sniff(
                filter="udp and (port 67 or port 68)",
                prn=self._process_packet,
                store=0,
                stop_filter=lambda x: not self.running
            )
        except PermissionError:
            logger.error("Permission denied. Run as administrator to listen for DHCP packets.")
        except Exception as e:
            logger.error(f"Error in DHCP listener: {e}")
    
    def _process_packet(self, packet):
        """
        Process a captured DHCP packet.
        
        Args:
            packet: Scapy packet object
        """
        try:
            if not packet.haslayer(DHCP):
                return
            
            # Extract information
            mac = packet[Ether].src if packet.haslayer(Ether) else None
            ip = packet[IP].src if packet.haslayer(IP) else None
            
            # Get DHCP options
            dhcp_options = packet[DHCP].options
            message_type = None
            hostname = None
            requested_ip = None
            
            for option in dhcp_options:
                if isinstance(option, tuple):
                    if option[0] == 'message-type':
                        message_type = option[1]
                    elif option[0] == 'hostname':
                        hostname = option[1].decode('utf-8') if isinstance(option[1], bytes) else option[1]
                    elif option[0] == 'requested_addr':
                        requested_ip = option[1]
            
            if not mac:
                return
            
            # Handle different DHCP message types
            if message_type == self.DHCP_DISCOVER:
                logger.debug(f"DHCP DISCOVER from {mac}")
                # Device is looking for DHCP server (potential new connection)
                if mac not in self.seen_devices:
                    self.seen_devices.add(mac)
                    if self.on_device_connect:
                        self.on_device_connect(mac, requested_ip, hostname)
            
            elif message_type == self.DHCP_REQUEST:
                logger.debug(f"DHCP REQUEST from {mac} for {requested_ip}")
                # Device is requesting an IP (likely connecting)
                if mac not in self.seen_devices:
                    self.seen_devices.add(mac)
                    if self.on_device_connect:
                        self.on_device_connect(mac, requested_ip, hostname)
            
            elif message_type == self.DHCP_ACK:
                logger.debug(f"DHCP ACK to {mac}")
                # Server acknowledged, device is connected
                if mac not in self.seen_devices:
                    self.seen_devices.add(mac)
                    if self.on_device_connect:
                        self.on_device_connect(mac, requested_ip or ip, hostname)
            
            elif message_type == self.DHCP_RELEASE:
                logger.info(f"DHCP RELEASE from {mac}")
                # Device is disconnecting
                if mac in self.seen_devices:
                    self.seen_devices.remove(mac)
                if self.on_device_disconnect:
                    self.on_device_disconnect(mac, ip)
        
        except Exception as e:
            logger.error(f"Error processing DHCP packet: {e}")
    
    def is_running(self):
        """Check if listener is running."""
        return self.running
