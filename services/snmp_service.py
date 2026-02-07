"""
SNMP Service for querying network devices
Retrieves device information from routers, switches, and other SNMP-enabled devices.
"""
from pysnmp.hlapi import *
from utils.logger import setup_logger
import threading

logger = setup_logger("SNMPService")

class SNMPService:
    """Service for SNMP queries to network devices."""
    
    # Common SNMP OIDs
    OID_SYSNAME = '1.3.6.1.2.1.1.5.0'        # System name
    OID_SYSDESCR = '1.3.6.1.2.1.1.1.0'      # System description
    OID_SYSLOCATION = '1.3.6.1.2.1.1.6.0'   # System location
    OID_SYSCONTACT = '1.3.6.1.2.1.1.4.0'    # System contact
    OID_SYSUPTIME = '1.3.6.1.2.1.1.3.0'     # System uptime
    OID_SYSOBJECTID = '1.3.6.1.2.1.1.2.0'   # System object ID (device type)
    
    def __init__(self, community='public', timeout=1, retries=0):
        """
        Initialize SNMP service.
        
        Args:
            community (str): SNMP community string (default: 'public')
            timeout (int): Timeout in seconds
            retries (int): Number of retries
        """
        self.community = community
        self.timeout = timeout
        self.retries = retries
        self.cache = {}
    
    def query_device(self, ip_address):
        """
        Query a device for basic SNMP information.
        
        Args:
            ip_address (str): IP address of the device
            
        Returns:
            dict: Dictionary with SNMP information or None if failed
        """
        # Check cache
        if ip_address in self.cache:
            return self.cache[ip_address]
        
        try:
            info = {}
            
            # Query multiple OIDs
            oids_to_query = {
                'sysName': self.OID_SYSNAME,
                'sysDescr': self.OID_SYSDESCR,
                'sysLocation': self.OID_SYSLOCATION,
                'sysContact': self.OID_SYSCONTACT,
                'sysObjectID': self.OID_SYSOBJECTID
            }
            
            for key, oid in oids_to_query.items():
                value = self._get_snmp_value(ip_address, oid)
                if value:
                    info[key] = value
            
            # Only cache if we got at least one value
            if info:
                self.cache[ip_address] = info
                logger.info(f"SNMP query successful for {ip_address}: {info.get('sysName', 'Unknown')}")
                return info
            else:
                logger.debug(f"No SNMP response from {ip_address}")
                return None
                
        except Exception as e:
            logger.debug(f"SNMP query failed for {ip_address}: {e}")
            return None
    
    def _get_snmp_value(self, ip_address, oid):
        """
        Get a single SNMP value.
        
        Args:
            ip_address (str): IP address
            oid (str): OID to query
            
        Returns:
            str: Value or None
        """
        try:
            iterator = getCmd(
                SnmpEngine(),
                CommunityData(self.community),
                UdpTransportTarget((ip_address, 161), timeout=self.timeout, retries=self.retries),
                ContextData(),
                ObjectType(ObjectIdentity(oid))
            )
            
            errorIndication, errorStatus, errorIndex, varBinds = next(iterator)
            
            if errorIndication:
                logger.debug(f"SNMP error indication: {errorIndication}")
                return None
            elif errorStatus:
                logger.debug(f"SNMP error status: {errorStatus.prettyPrint()}")
                return None
            else:
                for varBind in varBinds:
                    value = varBind[1].prettyPrint()
                    return value if value else None
                    
        except Exception as e:
            logger.debug(f"Error getting SNMP value for {ip_address} OID {oid}: {e}")
            return None
    
    def get_hostname(self, ip_address):
        """
        Get hostname via SNMP sysName.
        
        Args:
            ip_address (str): IP address
            
        Returns:
            str: Hostname or None
        """
        info = self.query_device(ip_address)
        if info and 'sysName' in info:
            return info['sysName']
        return None
    
    def detect_device_type(self, ip_address):
        """
        Detect device type based on SNMP sysDescr and sysObjectID.
        
        Args:
            ip_address (str): IP address
            
        Returns:
            str: Device type ('router', 'switch', 'printer', etc.) or None
        """
        info = self.query_device(ip_address)
        if not info:
            return None
        
        descr = info.get('sysDescr', '').lower()
        obj_id = info.get('sysObjectID', '').lower()
        
        # Router detection
        if any(keyword in descr for keyword in ['router', 'gateway', 'cisco ios', 'junos']):
            return 'router'
        
        # Switch detection
        if any(keyword in descr for keyword in ['switch', 'catalyst', 'procurve']):
            return 'switch'
        
        # Printer detection
        if any(keyword in descr for keyword in ['printer', 'laserjet', 'deskjet', 'officejet']):
            return 'printer'
        
        # Access Point detection
        if any(keyword in descr for keyword in ['access point', 'ap', 'wireless']):
            return 'access_point'
        
        # NAS detection
        if any(keyword in descr for keyword in ['nas', 'storage', 'synology', 'qnap']):
            return 'nas'
        
        return 'network_device'
    
    def is_snmp_enabled(self, ip_address):
        """
        Quick check if device has SNMP enabled.
        
        Args:
            ip_address (str): IP address
            
        Returns:
            bool: True if SNMP is enabled
        """
        value = self._get_snmp_value(ip_address, self.OID_SYSNAME)
        return value is not None
