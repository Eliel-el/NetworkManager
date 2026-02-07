"""
Event Feed Component
Real-time feed of network events.
"""
from PyQt5.QtWidgets import QFrame, QVBoxLayout, QLabel, QScrollArea, QWidget
from PyQt5.QtCore import Qt
from ui.theme import Theme

class EventFeed(QFrame):
    """Real-time event feed component."""
    
    def __init__(self, parent=None):
        """Initialize event feed."""
        super().__init__(parent)
        self.events = []
        self.max_events = 50
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI."""
        colors = Theme.get_colors()
        
        self.setProperty("class", "card")
        self.setMaximumWidth(350)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QLabel("📡 Événements Récents")
        header.setStyleSheet(f"""
            font-size: {Theme.FONT_SIZE_LG}px;
            font-weight: 600;
            color: {colors['TEXT_PRIMARY']};
            padding: {Theme.SPACE_LG}px;
            border-bottom: 1px solid {colors['BORDER']};
        """)
        layout.addWidget(header)
        
        # Scroll area for events
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("border: none;")
        
        self.events_container = QWidget()
        self.events_layout = QVBoxLayout(self.events_container)
        self.events_layout.setContentsMargins(0, 0, 0, 0)
        self.events_layout.setSpacing(0)
        self.events_layout.addStretch()
        
        scroll.setWidget(self.events_container)
        layout.addWidget(scroll)
    
    def add_event(self, event):
        """
        Add an event to the feed.
        
        Args:
            event: Event dictionary with type, message, timestamp, etc.
        """
        colors = Theme.get_colors()
        
        # Event icons and colors
        event_styles = {
            'DEVICE_CONNECTED': {'icon': '🟢', 'color': colors['SUCCESS']},
            'DEVICE_DISCONNECTED': {'icon': '🔴', 'color': colors['DANGER']},
            'DEVICE_BLOCKED': {'icon': '🔒', 'color': colors['WARNING']},
            'DEVICE_UNBLOCKED': {'icon': '🔓', 'color': colors['SUCCESS']},
            'SCAN_STARTED': {'icon': '🔍', 'color': colors['INFO']},
            'SCAN_COMPLETED': {'icon': '✓', 'color': colors['SUCCESS']},
            'DHCP_DETECTED': {'icon': '📡', 'color': colors['INFO']},
        }
        
        style = event_styles.get(event['type'], {'icon': 'ℹ', 'color': colors['TEXT_SECONDARY']})
        
        # Create event item
        event_item = QFrame()
        event_item.setStyleSheet(f"""
            QFrame {{
                background-color: {colors['BG_HOVER']};
                border-bottom: 1px solid {colors['DIVIDER']};
                padding: {Theme.SPACE_MD}px;
            }}
            QFrame:hover {{
                background-color: {colors['BG_CARD']};
            }}
        """)
        
        item_layout = QVBoxLayout(event_item)
        item_layout.setContentsMargins(0, 0, 0, 0)
        item_layout.setSpacing(Theme.SPACE_XS)
        
        # Event header (icon + device name)
        header_layout = QHBoxLayout()
        header_layout.setSpacing(Theme.SPACE_SM)
        
        icon_label = QLabel(style['icon'])
        icon_label.setStyleSheet(f"font-size: {Theme.FONT_SIZE_LG}px;")
        header_layout.addWidget(icon_label)
        
        device_name = event.get('device_name', 'Unknown')
        name_label = QLabel(device_name)
        name_label.setStyleSheet(f"""
            color: {colors['TEXT_PRIMARY']};
            font-weight: 600;
            font-size: {Theme.FONT_SIZE_BASE}px;
        """)
        header_layout.addWidget(name_label, 1)
        
        item_layout.addLayout(header_layout)
        
        # Event message
        if event.get('message'):
            msg_label = QLabel(event['message'])
            msg_label.setProperty("class", "text-secondary")
            msg_label.setStyleSheet(f"font-size: {Theme.FONT_SIZE_SM}px;")
            msg_label.setWordWrap(True)
            item_layout.addWidget(msg_label)
        
        # Timestamp
        timestamp = event.get('timestamp')
        if timestamp:
            from datetime import datetime
            if isinstance(timestamp, str):
                try:
                    timestamp = datetime.fromisoformat(timestamp)
                except:
                    pass
            
            if isinstance(timestamp, datetime):
                time_ago = self._time_ago(timestamp)
                time_label = QLabel(time_ago)
                time_label.setProperty("class", "text-muted")
                time_label.setStyleSheet(f"font-size: {Theme.FONT_SIZE_XS}px;")
                item_layout.addWidget(time_label)
        
        # Add to layout (at top)
        self.events_layout.insertWidget(0, event_item)
        self.events.insert(0, event_item)
        
        # Remove old events
        if len(self.events) > self.max_events:
            old_event = self.events.pop()
            old_event.deleteLater()
    
    def _time_ago(self, timestamp):
        """Convert timestamp to 'time ago' string."""
        from datetime import datetime
        
        now = datetime.now()
        diff = now - timestamp
        
        seconds = diff.total_seconds()
        
        if seconds < 60:
            return "à l'instant"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"il y a {minutes} min"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"il y a {hours}h"
        else:
            days = int(seconds / 86400)
            return f"il y a {days}j"
    
    def clear(self):
        """Clear all events."""
        for event in self.events:
            event.deleteLater()
        self.events.clear()
