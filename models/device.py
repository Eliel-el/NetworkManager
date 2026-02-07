class Device:
    def __init__(self, ip, mac, hostname="Unknown", device_type="unknown", status="offline"):
        self.ip = ip
        self.mac = mac
        self.hostname = hostname
        self.device_type = device_type
        self.status = status
        self.bandwidth_usage = 0  # current usage in kbps
        self.open_ports = []
        self.blocked = False
        
        # Enhanced fields
        self.manufacturer = "Unknown"  # Device manufacturer from MAC OUI
        self.vendor = "Unknown"  # Vendor information
        self.detailed_type = device_type  # More specific type (router, switch, printer, etc.)
        self.os_info = None  # Operating system information
        self.snmp_info = None  # SNMP query results (dict)
        self.mdns_services = []  # mDNS/Bonjour services discovered
        self.hostname_method = None  # Method used to resolve hostname (DNS, SNMP, mDNS, NetBIOS)

    def get_display_name(self):
        """
        Get an intelligent display name based on available info.
        Follows user's heuristic: hostname > vendor device > unknown.
        """
        if self.hostname and self.hostname not in ["Inconnu", "Unknown", self.ip]:
            return self.hostname
        
        # If no hostname, try vendor
        if self.vendor and self.vendor not in ["Unknown", "Inconnu", "Generic"]:
            return f"{self.vendor} Device"
        
        # If no vendor, try manufacturer
        if hasattr(self, 'manufacturer') and self.manufacturer and self.manufacturer not in ["Unknown", "Inconnu"]:
            return f"{self.manufacturer} Device"
            
        # Specific for hotspots or unidentified devices
        if self.device_type == "mobile":
            return "Smartphone"
            
        return "Appareil inconnu"

    def __repr__(self):
        return f"<Device {self.ip} ({self.mac}) - {self.hostname} [{self.detailed_type}] - {self.status}>"
    
    def to_dict(self):
        """Convert device to dictionary for serialization."""
        return {
            'ip': self.ip,
            'mac': self.mac,
            'hostname': self.hostname,
            'device_type': self.device_type,
            'status': self.status,
            'bandwidth_usage': self.bandwidth_usage,
            'open_ports': self.open_ports,
            'blocked': self.blocked,
            'manufacturer': self.manufacturer,
            'vendor': self.vendor,
            'detailed_type': self.detailed_type,
            'os_info': self.os_info,
            'snmp_info': self.snmp_info,
            'mdns_services': self.mdns_services,
            'hostname_method': self.hostname_method
        }

