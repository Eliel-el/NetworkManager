"""
Event Manager Service
Centralized event management and notification system.
"""
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger("EventManager")

class EventManager:
    """
    Manages application events and notifications.
    
    Event types:
    - DEVICE_CONNECTED: New device connected to network
    - DEVICE_DISCONNECTED: Device disconnected from network
    - DEVICE_BLOCKED: Device was blocked
    - DEVICE_UNBLOCKED: Device was unblocked
    - SCAN_STARTED: Network scan started
    - SCAN_COMPLETED: Network scan completed
    - DHCP_DETECTED: DHCP event detected
    """
    
    # Event types
    DEVICE_CONNECTED = "DEVICE_CONNECTED"
    DEVICE_DISCONNECTED = "DEVICE_DISCONNECTED"
    DEVICE_BLOCKED = "DEVICE_BLOCKED"
    DEVICE_UNBLOCKED = "DEVICE_UNBLOCKED"
    SCAN_STARTED = "SCAN_STARTED"
    SCAN_COMPLETED = "SCAN_COMPLETED"
    DHCP_DETECTED = "DHCP_DETECTED"
    
    def __init__(self, database=None):
        """
        Initialize event manager.
        
        Args:
            database: Database instance for logging events
        """
        self.database = database
        self.listeners = []
        self.event_history = []
    
    def emit(self, event_type, device=None, message="", user="System"):
        """
        Emit an event.
        
        Args:
            event_type: Type of event (use class constants)
            device: Device object (optional)
            message: Event message
            user: User who triggered the event
        """
        event = {
            'type': event_type,
            'device_mac': device.mac if device else None,
            'device_name': device.hostname if device else None,
            'message': message,
            'timestamp': datetime.now(),
            'user': user
        }
        
        # Add to history
        self.event_history.append(event)
        if len(self.event_history) > 100:  # Keep last 100 events
            self.event_history.pop(0)
        
        # Log to database
        if self.database:
            try:
                self.database.log_event(
                    event_type=event_type,
                    device_mac=event['device_mac'],
                    device_name=event['device_name'],
                    message=message,
                    user=user
                )
            except Exception as e:
                logger.error(f"Error logging event to database: {e}")
        
        # Notify listeners
        for listener in self.listeners:
            try:
                listener(event)
            except Exception as e:
                logger.error(f"Error notifying listener: {e}")
        
        logger.info(f"Event: {event_type} - {message}")
    
    def subscribe(self, listener):
        """
        Subscribe to events.
        
        Args:
            listener: Callback function(event_dict)
        """
        if listener not in self.listeners:
            self.listeners.append(listener)
            logger.debug(f"Listener subscribed (total: {len(self.listeners)})")
    
    def unsubscribe(self, listener):
        """
        Unsubscribe from events.
        
        Args:
            listener: Callback function to remove
        """
        if listener in self.listeners:
            self.listeners.remove(listener)
            logger.debug(f"Listener unsubscribed (total: {len(self.listeners)})")
    
    def get_recent_events(self, limit=20):
        """
        Get recent events from memory.
        
        Args:
            limit: Maximum number of events to return
            
        Returns:
            list: Recent events
        """
        return self.event_history[-limit:]
    
    def get_events_from_db(self, limit=50):
        """
        Get events from database.
        
        Args:
            limit: Maximum number of events to return
            
        Returns:
            list: Events from database
        """
        if self.database:
            return self.database.get_recent_events(limit)
        return []
    
    def clear_history(self):
        """Clear in-memory event history."""
        self.event_history.clear()
        logger.info("Event history cleared")
