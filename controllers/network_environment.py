"""
Network Environment Discovery
Detects the type of network the application is currently running on.
"""
import socket
import platform
import subprocess
from utils.logger import setup_logger
from utils.network_utils import get_default_gateway, get_active_interfaces
from services.device_identifier import DeviceIdentifier

logger = setup_logger("NetworkEnvironment")

class NetworkEnvironment:
    # Network Types (Refined)
    LAN = "LAN"
    WIFI_STANDARD = "WIFI_STANDARD"
    PHONE_HOTSPOT = "PHONE_HOTSPOT"
    ROUTER_ADMIN = "ROUTER_ADMIN"
    PC_ROUTER = "PC_ROUTER"
    UNKNOWN = "UNKNOWN"

    def __init__(self):
        self.device_identifier = DeviceIdentifier()
        self.current_mode = self.UNKNOWN

    def detect(self):
        """
        Detect the current network environment using refined logic.
        Focuses on LAN, WIFI, and PHONE_HOTSPOT (Point d'accès).
        """
        from utils.network_utils import get_connection_type, get_default_gateway, get_network_name
        
        logger.info("Detecting network environment (Strict User Categories)...")
        
        connection = get_connection_type() # "LAN", "WIFI", or "UNKNOWN"
        gateway = get_default_gateway()
        ssid = get_network_name().lower()
        
        # 1. Check if this machine is acting as a Router/Hotspot Host
        if self._is_pc_router():
            self.current_mode = self.PC_ROUTER
            return self.current_mode

        # 2. Check for Mobile Hotspot (Point d'accès)
        # We check both the gateway IP range and the SSID name
        hotspot_ips = ["192.168.43.", "172.20.10.", "192.168.137."]
        is_hotspot_ip = gateway and any(gateway.startswith(prefix) for prefix in hotspot_ips)
        
        hotspot_keywords = ["hotspot", "point d'acc", "iphone", "samsung", "huawei", "pixel", "mobile", "partage"]
        is_hotspot_ssid = any(kw in ssid for kw in hotspot_keywords)

        if connection == "WIFI" and (is_hotspot_ip or is_hotspot_ssid):
            self.current_mode = self.PHONE_HOTSPOT
            logger.info(f"Detected POINT D'ACCÈS MOBILE (SSID: {ssid})")
            return self.current_mode

        # 3. Handle Standard WIFI
        if connection == "WIFI":
            self.current_mode = self.WIFI_STANDARD
            logger.info("Detected WIFI STANDARD")
            return self.current_mode
            
        # 4. Handle LAN
        if connection == "LAN":
            self.current_mode = self.LAN
            logger.info("Detected LAN (FILAIRE)")
            return self.current_mode
            
        # Default fallback
        self.current_mode = self.WIFI_STANDARD if connection == "WIFI" else self.LAN if connection == "LAN" else self.UNKNOWN
        return self.current_mode

    def _is_pc_router(self):
        """Detect if the current machine is acting as a router."""
        try:
            if platform.system() == "Windows":
                # ICS detection via Registry or Service would be more precise
                # Simplified: check for multiple active interfaces with bridge/sharing indicators
                return False # Default for Windows unless confirmed
            else:
                # Linux check: /proc/sys/net/ipv4/ip_forward
                result = subprocess.run(['cat', '/proc/sys/net/ipv4/ip_forward'], 
                                     capture_output=True, text=True)
                return result.stdout.strip() == "1"
        except:
            return False

    def get_mode_label(self, mode=None):
        """Get a human-readable label for the mode."""
        m = mode or self.current_mode
        labels = {
            self.LAN: "Connexion Filaire (LAN)",
            self.WIFI_STANDARD: "Wi-Fi Standard",
            self.PHONE_HOTSPOT: "Partage de Connexion (Mobile)",
            self.ROUTER_ADMIN: "Routeur Administrable (SSH)",
            self.PC_ROUTER: "PC en mode Routeur (Expert)",
            self.UNKNOWN: "Résea Inconnu"
        }
        return labels.get(m, "Inconnu")

    def get_available_features(self, mode=None):
        """Get capacities mapping based on mode."""
        m = mode or self.current_mode
        
        # Capacities: (Scan, Admin, History, Control)
        capacities = {
            self.LAN: {'level': 'Totales', 'caps': ['scan', 'admin', 'history', 'control']},
            self.ROUTER_ADMIN: {'level': 'Totales', 'caps': ['scan', 'admin', 'history', 'control']},
            self.PC_ROUTER: {'level': 'Avancé', 'caps': ['scan', 'admin', 'history', 'control']},
            self.WIFI_STANDARD: {'level': 'Partiel/Total', 'caps': ['scan', 'history']},
            self.PHONE_HOTSPOT: {'level': 'Lecture Seule', 'caps': ['scan']},
            self.UNKNOWN: {'level': 'Limitées', 'caps': []}
        }
        
        return capacities.get(m, {'level': 'Inconnu', 'caps': []})
