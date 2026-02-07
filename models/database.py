"""
Database Module
SQLite database for persistent storage of devices, connections, and events.
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from utils.logger import setup_logger

logger = setup_logger("Database")

class Database:
    """SQLite database manager."""
    
    def __init__(self, db_path="data/network_manager.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn = None
        self.ensure_database()
    
    def ensure_database(self):
        """Create database and tables if they don't exist."""
        # Ensure data directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Access columns by name
        
        self.create_tables()
        logger.info(f"Database initialized at {self.db_path}")
    
    def create_tables(self):
        """Create all required tables."""
        cursor = self.conn.cursor()
        
        # Devices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mac TEXT UNIQUE NOT NULL,
                ip TEXT,
                hostname TEXT,
                manufacturer TEXT,
                vendor TEXT,
                detailed_type TEXT,
                device_type TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'offline',
                blocked INTEGER DEFAULT 0,
                trusted INTEGER DEFAULT 0,
                bandwidth_usage INTEGER DEFAULT 0,
                snmp_info TEXT,
                mdns_services TEXT,
                hostname_method TEXT,
                os_info TEXT,
                open_ports TEXT
            )
        """)
        
        # Connection history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS connection_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_mac TEXT NOT NULL,
                connected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                disconnected_at TIMESTAMP,
                duration INTEGER,
                FOREIGN KEY (device_mac) REFERENCES devices(mac)
            )
        """)
        
        # Event logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS event_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                device_mac TEXT,
                device_name TEXT,
                message TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user TEXT
            )
        """)
        
        # Settings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        
        self.conn.commit()
        logger.info("Database tables created/verified")
    
    def save_device(self, device):
        """Save or update a device."""
        cursor = self.conn.cursor()
        
        # Serialize complex fields
        snmp_info = json.dumps(device.snmp_info) if device.snmp_info else None
        mdns_services = json.dumps(device.mdns_services) if hasattr(device, 'mdns_services') else None
        open_ports = json.dumps(device.open_ports) if device.open_ports else None
        
        try:
            cursor.execute("""
                INSERT INTO devices (
                    mac, ip, hostname, manufacturer, vendor, detailed_type, device_type,
                    last_seen, status, blocked, trusted, bandwidth_usage,
                    snmp_info, mdns_services, hostname_method, os_info, open_ports
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(mac) DO UPDATE SET
                    ip=excluded.ip,
                    hostname=excluded.hostname,
                    manufacturer=excluded.manufacturer,
                    vendor=excluded.vendor,
                    detailed_type=excluded.detailed_type,
                    device_type=excluded.device_type,
                    last_seen=excluded.last_seen,
                    status=excluded.status,
                    blocked=excluded.blocked,
                    trusted=excluded.trusted,
                    bandwidth_usage=excluded.bandwidth_usage,
                    snmp_info=excluded.snmp_info,
                    mdns_services=excluded.mdns_services,
                    hostname_method=excluded.hostname_method,
                    os_info=excluded.os_info,
                    open_ports=excluded.open_ports
            """, (
                device.mac, device.ip, device.hostname,
                getattr(device, 'manufacturer', 'Unknown'),
                getattr(device, 'vendor', 'Unknown'),
                getattr(device, 'detailed_type', device.device_type),
                device.device_type,
                datetime.now().isoformat(),
                device.status,
                int(device.blocked),
                getattr(device, 'trusted', 0),
                device.bandwidth_usage,
                snmp_info, mdns_services,
                getattr(device, 'hostname_method', None),
                getattr(device, 'os_info', None),
                open_ports
            ))
            
            self.conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error saving device {device.mac}: {e}")
            return False
    
    def get_device(self, mac):
        """Get a device by MAC address."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM devices WHERE mac = ?", (mac,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_device(row)
        return None
    
    def get_all_devices(self):
        """Get all devices."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM devices ORDER BY last_seen DESC")
        rows = cursor.fetchall()
        
        return [self._row_to_device(row) for row in rows]
    
    def _row_to_device(self, row):
        """Convert database row to Device object."""
        from models.device import Device
        
        device = Device(
            ip=row['ip'],
            mac=row['mac'],
            hostname=row['hostname'],
            device_type=row['device_type'],
            status=row['status']
        )
        
        device.blocked = bool(row['blocked'])
        device.trusted = bool(row['trusted'])
        device.bandwidth_usage = row['bandwidth_usage']
        device.manufacturer = row['manufacturer']
        device.vendor = row['vendor']
        device.detailed_type = row['detailed_type']
        device.hostname_method = row['hostname_method']
        device.os_info = row['os_info']
        
        # Deserialize JSON fields
        if row['snmp_info']:
            device.snmp_info = json.loads(row['snmp_info'])
        if row['mdns_services']:
            device.mdns_services = json.loads(row['mdns_services'])
        if row['open_ports']:
            device.open_ports = json.loads(row['open_ports'])
        
        return device
    
    def log_connection(self, device_mac):
        """Log a new connection."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO connection_history (device_mac, connected_at)
            VALUES (?, ?)
        """, (device_mac, datetime.now().isoformat()))
        self.conn.commit()
        return cursor.lastrowid
    
    def log_disconnection(self, device_mac):
        """Log a disconnection."""
        cursor = self.conn.cursor()
        
        # Find the most recent connection without disconnection
        cursor.execute("""
            SELECT id, connected_at FROM connection_history
            WHERE device_mac = ? AND disconnected_at IS NULL
            ORDER BY connected_at DESC LIMIT 1
        """, (device_mac,))
        
        row = cursor.fetchone()
        if row:
            connected_at = datetime.fromisoformat(row['connected_at'])
            disconnected_at = datetime.now()
            duration = int((disconnected_at - connected_at).total_seconds())
            
            cursor.execute("""
                UPDATE connection_history
                SET disconnected_at = ?, duration = ?
                WHERE id = ?
            """, (disconnected_at.isoformat(), duration, row['id']))
            
            self.conn.commit()
            return True
        return False
    
    def get_device_history(self, device_mac, limit=10):
        """Get connection history for a device."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM connection_history
            WHERE device_mac = ?
            ORDER BY connected_at DESC
            LIMIT ?
        """, (device_mac, limit))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def log_event(self, event_type, device_mac=None, device_name=None, message="", user="System"):
        """Log an event."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO event_logs (event_type, device_mac, device_name, message, user)
            VALUES (?, ?, ?, ?, ?)
        """, (event_type, device_mac, device_name, message, user))
        self.conn.commit()
    
    def get_recent_events(self, limit=20):
        """Get recent events."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM event_logs
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_statistics(self):
        """Get database statistics."""
        cursor = self.conn.cursor()
        
        stats = {}
        
        # Total devices
        cursor.execute("SELECT COUNT(*) as count FROM devices")
        stats['total'] = cursor.fetchone()['count']
        
        # Online devices (case-insensitive for legacy data)
        cursor.execute("SELECT COUNT(*) as count FROM devices WHERE LOWER(status) = 'online'")
        stats['online'] = cursor.fetchone()['count']
        
        # Offline devices
        stats['offline'] = stats['total'] - stats['online']
        
        # Blocked devices
        cursor.execute("SELECT COUNT(*) as count FROM devices WHERE blocked = 1")
        stats['blocked'] = cursor.fetchone()['count']
        
        # By type
        cursor.execute("""
            SELECT detailed_type, COUNT(*) as count
            FROM devices
            GROUP BY detailed_type
        """)
        stats['by_type'] = {row['detailed_type']: row['count'] for row in cursor.fetchall()}
        
        return stats
    
    def migrate_from_json(self, json_file):
        """Migrate devices from JSON cache to SQLite."""
        try:
            import json
            with open(json_file, 'r', encoding='utf-8') as f:
                devices_data = json.load(f)
            
            from models.device import Device
            migrated = 0
            
            for data in devices_data:
                device = Device(
                    ip=data.get('ip'),
                    mac=data.get('mac'),
                    hostname=data.get('hostname', 'Unknown'),
                    device_type=data.get('device_type', 'unknown'),
                    status=data.get('status', 'Offline')
                )
                
                device.blocked = data.get('blocked', False)
                device.manufacturer = data.get('manufacturer', 'Unknown')
                device.vendor = data.get('vendor', 'Unknown')
                device.detailed_type = data.get('detailed_type', device.device_type)
                device.snmp_info = data.get('snmp_info')
                device.mdns_services = data.get('mdns_services', [])
                device.hostname_method = data.get('hostname_method')
                
                if self.save_device(device):
                    migrated += 1
            
            logger.info(f"Migrated {migrated} devices from JSON to SQLite")
            return migrated
        except Exception as e:
            logger.error(f"Error migrating from JSON: {e}")
            return 0
    
    def clear_all_data(self):
        """Clear all data from the database."""
        cursor = self.conn.cursor()
        try:
            cursor.execute("DELETE FROM event_logs")
            cursor.execute("DELETE FROM connection_history")
            cursor.execute("DELETE FROM devices")
            self.conn.commit()
            logger.info("All database data cleared successfully")
            return True
        except Exception as e:
            logger.error(f"Error clearing database: {e}")
            return False

    def remove_inactive_devices(self, days=30):
        """Remove devices not seen for a certain number of days."""
        cursor = self.conn.cursor()
        try:
            # First seen/last seen are in ISO format
            # SQLite handles datetime comparisons if formatted correctly
            cursor.execute("""
                DELETE FROM devices 
                WHERE last_seen < datetime('now', '-' || ? || ' days')
                AND LOWER(status) != 'online'
            """, (days,))
            count = cursor.rowcount
            self.conn.commit()
            logger.info(f"Removed {count} inactive devices (older than {days} days)")
            return True, count
        except Exception as e:
            logger.error(f"Error removing inactive devices: {e}")
            return False, 0

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
