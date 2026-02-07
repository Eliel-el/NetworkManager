"""
Enhanced Device Manager with Database and Event Support
Manages devices with SQLite persistence, connection tracking, and event notifications.
"""
import json
import os
from models.device import Device
from models.database import Database
from controllers.router_api import RouterAPI
from services.qos_service import QoSService
from services.event_manager import EventManager
from config.constants import STATUS_ONLINE, STATUS_OFFLINE
from utils.logger import setup_logger, log_audit

logger = setup_logger("DeviceManager")
CACHE_FILE = "data/devices_cache.json"

class DeviceManager:
    """Enhanced device manager with database and event support."""
    
    def __init__(self, use_database=True):
        self.router_api = RouterAPI()
        self.qos_service = QoSService(self.router_api)
        self.known_devices = {}  # Map MAC -> Device (in-memory cache)
        
        # Initialize database and event manager
        self.use_database = use_database
        if use_database:
            self.db = Database()
            self.event_manager = EventManager(self.db)
            self._migrate_from_json_if_needed()
            self.load_from_database()
        else:
            self.db = None
            self.event_manager = EventManager()
            self.load_cache()
    
    def load_cache(self):
        """Load devices from JSON cache (legacy support)."""
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    for d in data:
                        dev = Device(
                            d['ip'], 
                            d['mac'], 
                            d.get('hostname', 'Unknown'), 
                            device_type=d.get('device_type', 'unknown'),
                            status=d.get('status', STATUS_OFFLINE)
                        )
                        
                        # Restore all fields
                        dev.blocked = d.get('blocked', False)
                        dev.bandwidth_usage = d.get('bandwidth_usage', 0)
                        dev.open_ports = d.get('open_ports', [])
                        dev.manufacturer = d.get('manufacturer', 'Unknown')
                        dev.vendor = d.get('vendor', 'Unknown')
                        dev.detailed_type = d.get('detailed_type', d.get('device_type', 'unknown'))
                        dev.os_info = d.get('os_info')
                        dev.snmp_info = d.get('snmp_info')
                        dev.mdns_services = d.get('mdns_services', [])
                        dev.hostname_method = d.get('hostname_method')
                        
                        self.known_devices[dev.mac] = dev
                        
                logger.info(f"Loaded {len(self.known_devices)} devices from cache.")
            except Exception as e:
                logger.error(f"Failed to load cache: {e}")
    
    def load_from_database(self):
        """Load devices from SQLite database."""
        if not self.db:
            return
        
        try:
            devices = self.db.get_all_devices()
            for dev in devices:
                self.known_devices[dev.mac] = dev
            logger.info(f"Loaded {len(self.known_devices)} devices from database.")
        except Exception as e:
            logger.error(f"Failed to load from database: {e}")
    
    def _migrate_from_json_if_needed(self):
        """Migrate from JSON cache to database if needed."""
        if not self.db:
            return
        
        # Check if database is empty and JSON exists
        stats = self.db.get_statistics()
        if stats['total'] == 0 and os.path.exists(CACHE_FILE):
            logger.info("Migrating devices from JSON to SQLite...")
            migrated = self.db.migrate_from_json(CACHE_FILE)
            logger.info(f"Migration complete: {migrated} devices migrated")
            
            # Backup JSON file
            backup_file = CACHE_FILE + ".backup"
            try:
                import shutil
                shutil.copy2(CACHE_FILE, backup_file)
                logger.info(f"JSON cache backed up to {backup_file}")
            except Exception as e:
                logger.error(f"Failed to backup JSON: {e}")
    
    def save_to_database(self, device):
        """Save a device to database."""
        if self.db:
            return self.db.save_device(device)
        return False
    
    def track_connection(self, device):
        """Track device connection."""
        if self.db:
            connection_id = self.db.log_connection(device.mac)
            logger.info(f"Tracked connection for {device.hostname} ({device.mac})")
            
            # Emit event
            if self.event_manager:
                self.event_manager.emit(
                    EventManager.DEVICE_CONNECTED,
                    device=device,
                    message=f"{device.hostname} s'est connecté au réseau"
                )
            return connection_id
        return None
    
    def track_disconnection(self, device):
        """Track device disconnection."""
        if self.db:
            success = self.db.log_disconnection(device.mac)
            if success:
                logger.info(f"Tracked disconnection for {device.hostname} ({device.mac})")
                
                # Emit event
                if self.event_manager:
                    self.event_manager.emit(
                        EventManager.DEVICE_DISCONNECTED,
                        device=device,
                        message=f"{device.hostname} s'est déconnecté du réseau"
                    )
            return success
        return False
    
    def get_device_history(self, mac):
        """Get connection history for a device."""
        if self.db:
            return self.db.get_device_history(mac)
        return []
    
    def update_devices(self, devices_list, full_scan=False):
        """Update devices with intelligent merging and database persistence."""
        if full_scan:
            # Mark all as offline first
            for mac in self.known_devices:
                old_status = self.known_devices[mac].status.lower()
                self.known_devices[mac].status = STATUS_OFFLINE
                
                # Track disconnection if was online
                if old_status == STATUS_ONLINE and self.use_database:
                    self.track_disconnection(self.known_devices[mac])
        
        for dev in devices_list:
            if dev.mac in self.known_devices:
                # Update existing device
                existing = self.known_devices[dev.mac]
                
                # Track status changes
                was_online = existing.status.lower() == STATUS_ONLINE
                is_online = dev.status.lower() == STATUS_ONLINE
                
                # Always update these fields (normalize to lowercase)
                existing.status = dev.status.lower()
                existing.ip = dev.ip
                
                # Update hostname if new one is better
                if dev.hostname and dev.hostname not in ["Unknown", "Inconnu"]:
                    existing.hostname = dev.hostname
                    if hasattr(dev, 'hostname_method') and dev.hostname_method:
                        existing.hostname_method = dev.hostname_method
                
                # Update enriched fields if available
                if hasattr(dev, 'manufacturer') and dev.manufacturer and dev.manufacturer != "Unknown":
                    existing.manufacturer = dev.manufacturer
                    existing.vendor = dev.manufacturer
                
                if hasattr(dev, 'detailed_type') and dev.detailed_type and dev.detailed_type != "unknown":
                    existing.detailed_type = dev.detailed_type
                    existing.device_type = dev.detailed_type
                
                if hasattr(dev, 'snmp_info') and dev.snmp_info:
                    existing.snmp_info = dev.snmp_info
                
                if hasattr(dev, 'mdns_services') and dev.mdns_services:
                    existing.mdns_services = dev.mdns_services
                
                if hasattr(dev, 'os_info') and dev.os_info:
                    existing.os_info = dev.os_info
                
                # Track connection/disconnection
                if self.use_database:
                    if not was_online and is_online:
                        self.track_connection(existing)
                    elif was_online and not is_online:
                        self.track_disconnection(existing)
                    
                    # Save to database
                    self.save_to_database(existing)
                    
            else:
                # New device - add it
                self.known_devices[dev.mac] = dev
                logger.info(f"New device detected: {dev.hostname} ({dev.ip})")
                
                # Save to database and track connection
                if self.use_database:
                    self.save_to_database(dev)
                    if dev.status.lower() == STATUS_ONLINE:
                        self.track_connection(dev)
        
        logger.info(f"Updated {len(devices_list)} devices in manager.")
    
    def get_all_devices(self):
        """Get all known devices."""
        return list(self.known_devices.values())
    
    def get_device_by_mac(self, mac_address):
        """Get a specific device by MAC address."""
        return self.known_devices.get(mac_address)
    
    def get_device_by_ip(self, ip_address):
        """Get a specific device by IP address."""
        for dev in self.known_devices.values():
            if dev.ip == ip_address:
                return dev
        return None
    
    def block_device(self, mac_address, user="System"):
        """Block a device from network access."""
        logger.info(f"Blocking device: {mac_address}")
        log_audit(user, "BLOCK", mac_address, "Blocked via DeviceManager")
        
        # Command to block logic here
        cmd = f"iptables -I FORWARD -m mac --mac-source {mac_address} -j DROP"
        self.router_api.execute_command(cmd)
        
        if mac_address in self.known_devices:
            device = self.known_devices[mac_address]
            device.blocked = True
            
            # Save and emit event
            if self.use_database:
                self.save_to_database(device)
                if self.event_manager:
                    self.event_manager.emit(
                        EventManager.DEVICE_BLOCKED,
                        device=device,
                        message=f"{device.hostname} a été bloqué",
                        user=user
                    )
    
    def unblock_device(self, mac_address, user="System"):
        """Unblock a device from network access."""
        logger.info(f"Unblocking device: {mac_address}")
        log_audit(user, "UNBLOCK", mac_address, "Unblocked via DeviceManager")
        
        cmd = f"iptables -D FORWARD -m mac --mac-source {mac_address} -j DROP"
        self.router_api.execute_command(cmd)
        
        if mac_address in self.known_devices:
            device = self.known_devices[mac_address]
            device.blocked = False
            
            # Save and emit event
            if self.use_database:
                self.save_to_database(device)
                if self.event_manager:
                    self.event_manager.emit(
                        EventManager.DEVICE_UNBLOCKED,
                        device=device,
                        message=f"{device.hostname} a été débloqué",
                        user=user
                    )
    
    def set_bandwidth_limit(self, mac_address, limit_kbps):
        """Set bandwidth limit for a device."""
        return self.qos_service.limit_bandwidth(mac_address, limit_kbps)
    
    def get_statistics(self):
        """Get statistics about managed devices."""
        if self.use_database and self.db:
            return self.db.get_statistics()
        
        # Fallback to in-memory calculation
        total = len(self.known_devices)
        online = len([d for d in self.known_devices.values() if d.status.lower() == STATUS_ONLINE])
        offline = total - online
        blocked = len([d for d in self.known_devices.values() if d.blocked])
        
        # Statistics by type
        types = {}
        for dev in self.known_devices.values():
            dtype = getattr(dev, 'detailed_type', dev.device_type)
            types[dtype] = types.get(dtype, 0) + 1
        
        return {
            'total': total,
            'online': online,
            'offline': offline,
            'blocked': blocked,
            'by_type': types
        }
    def clear_database(self):
        """Clear the database and in-memory cache."""
        if self.db:
            success = self.db.clear_all_data()
            if success:
                self.known_devices = {}
                return True
        return False

    def cleanup_database(self, days=30):
        """Remove old inactive devices."""
        if self.db:
            success, count = self.db.remove_inactive_devices(days)
            if success:
                # Refresh cache
                self.known_devices = {}
                self.load_from_database()
                return True, count
        return False, 0
