"""
MAC Address Vendor Lookup Utility
Uses the OUI (Organizationally Unique Identifier) database to identify device manufacturers.
"""
from netaddr import EUI, NotRegisteredError
from utils.logger import setup_logger

logger = setup_logger("MACVendor")

class MACVendorLookup:
    """Lookup device manufacturer from MAC address."""
    
    def __init__(self):
        self.cache = {}
    
    def get_vendor(self, mac_address):
        """
        Get the vendor/manufacturer name from a MAC address.
        
        Args:
            mac_address (str): MAC address in any standard format
            
        Returns:
            str: Vendor name or "Unknown" if not found
        """
        if not mac_address:
            return "Unknown"
        
        # Normalize MAC address
        mac_normalized = mac_address.upper().replace("-", ":").replace(".", ":")
        
        # Check cache first
        if mac_normalized in self.cache:
            return self.cache[mac_normalized]
        
        try:
            # Use netaddr to lookup OUI
            mac_obj = EUI(mac_normalized)
            vendor = mac_obj.oui.registration().org
            
            # Clean up vendor name (remove extra info)
            if vendor:
                vendor = vendor.split('\n')[0].strip()
                self.cache[mac_normalized] = vendor
                return vendor
            else:
                self.cache[mac_normalized] = "Unknown"
                return "Unknown"
                
        except (NotRegisteredError, ValueError, AttributeError) as e:
            logger.debug(f"Could not resolve vendor for {mac_address}: {e}")
            self.cache[mac_normalized] = "Unknown"
            return "Unknown"
        except Exception as e:
            logger.error(f"Error looking up vendor for {mac_address}: {e}")
            return "Unknown"
    
    def is_known_router_vendor(self, vendor):
        """Check if vendor is a known router/networking equipment manufacturer."""
        router_vendors = [
            'cisco', 'netgear', 'tp-link', 'linksys', 'd-link', 'asus',
            'ubiquiti', 'mikrotik', 'juniper', 'huawei', 'zte', 'aruba',
            'fortinet', 'palo alto', 'watchguard', 'sonicwall'
        ]
        vendor_lower = vendor.lower()
        return any(rv in vendor_lower for rv in router_vendors)
    
    def is_known_printer_vendor(self, vendor):
        """Check if vendor is a known printer manufacturer."""
        printer_vendors = [
            'hp', 'hewlett', 'canon', 'epson', 'brother', 'samsung',
            'xerox', 'lexmark', 'ricoh', 'kyocera'
        ]
        vendor_lower = vendor.lower()
        return any(pv in vendor_lower for pv in printer_vendors)
    
    def is_known_mobile_vendor(self, vendor):
        """Check if vendor is a known mobile device manufacturer."""
        mobile_vendors = [
            'apple', 'samsung', 'huawei', 'xiaomi', 'oppo', 'vivo',
            'oneplus', 'google', 'motorola', 'nokia', 'lg', 'sony'
        ]
        vendor_lower = vendor.lower()
        return any(mv in vendor_lower for mv in mobile_vendors)
