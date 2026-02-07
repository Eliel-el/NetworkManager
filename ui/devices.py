"""
Professional Devices Page
Modern device management with advanced filtering and clean design.
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTableWidget, QTableWidgetItem, QHeaderView, 
                             QPushButton, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QCursor
from ui.device_details import DeviceDetailsDialog
from ui.theme import Theme
from ui.components.stat_card import StatCard
from ui.components.action_button import ActionButton
from ui.components.search_bar import SearchBar
from ui.components.status_badge import StatusBadge
from config.constants import STATUS_ONLINE, STATUS_OFFLINE

class DevicesWidget(QWidget):
    """Professional devices management widget."""
    
    def __init__(self, device_manager, scan_callback=None, mode="HOME_ROUTER"):
        super().__init__()
        self.device_manager = device_manager
        self.scan_callback = scan_callback
        self.mode = mode
        self.all_devices = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI."""
        colors = Theme.get_colors()
        
        layout = QVBoxLayout(self)
        layout.setSpacing(Theme.SPACE_2XL)
        
        # === HEADER ===
        header_layout = QHBoxLayout()
        
        # Title
        title_layout = QVBoxLayout()
        title_layout.setSpacing(Theme.SPACE_XS)
        
        title = QLabel("Gestion des Appareils")
        title.setProperty("class", "heading-1")
        title_layout.addWidget(title)
        
        subtitle = QLabel("Gérez tous les appareils connectés à votre réseau")
        subtitle.setProperty("class", "text-secondary")
        title_layout.addWidget(subtitle)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Actions
        if self.scan_callback:
            btn_scan = ActionButton("Nouveau Scan", "🔍", "primary")
            btn_scan.clicked.connect(self.scan_callback)
            header_layout.addWidget(btn_scan)
        
        layout.addLayout(header_layout)
        
        # === STATS CARDS ===
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(Theme.SPACE_LG)
        
        self.card_total = StatCard("Total", "0", "📱")
        self.card_online = StatCard("En Ligne", "0", "🟢")
        self.card_offline = StatCard("Hors Ligne", "0", "🔴")
        self.card_blocked = StatCard("Bloqués", "0", "🔒")
        
        stats_layout.addWidget(self.card_total)
        stats_layout.addWidget(self.card_online)
        stats_layout.addWidget(self.card_offline)
        stats_layout.addWidget(self.card_blocked)
        
        layout.addLayout(stats_layout)
        
        # === TOOLBAR ===
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setSpacing(Theme.SPACE_MD)
        
        # Search
        self.search_bar = SearchBar("Rechercher par nom, IP, MAC, fabricant...")
        self.search_bar.textChanged.connect(self.filter_devices)
        toolbar_layout.addWidget(self.search_bar, 1)
        
        # Filter buttons
        self.btn_filter_all = ActionButton("Tous", "", "secondary")
        self.btn_filter_all.setCheckable(True)
        self.btn_filter_all.setChecked(True)
        self.btn_filter_all.clicked.connect(lambda: self.apply_filter("all"))
        
        self.btn_filter_online = ActionButton("🟢 En ligne", "", "secondary")
        self.btn_filter_online.setCheckable(True)
        self.btn_filter_online.clicked.connect(lambda: self.apply_filter("online"))
        
        self.btn_filter_offline = ActionButton("🔴 Hors ligne", "", "secondary")
        self.btn_filter_offline.setCheckable(True)
        self.btn_filter_offline.clicked.connect(lambda: self.apply_filter("offline"))
        
        toolbar_layout.addWidget(self.btn_filter_all)
        toolbar_layout.addWidget(self.btn_filter_online)
        toolbar_layout.addWidget(self.btn_filter_offline)
        
        layout.addLayout(toolbar_layout)
        
        # === TABLE ===
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Statut", "Nom", "IP", "MAC", "Fabricant", "Type", "Actions"
        ])
        
        # Column sizing
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.table)
        
        # Initial load
        self.refresh_devices()
    
    def refresh_devices(self):
        """Refresh the devices table."""
        self.all_devices = self.device_manager.get_all_devices()
        
        # Update stats
        stats = self.device_manager.get_statistics()
        self.card_total.update_value(stats['total'])
        self.card_online.update_value(stats['online'])
        self.card_offline.update_value(stats['offline'])
        self.card_blocked.update_value(stats['blocked'])
        
        # Update table
        self.populate_table(self.all_devices)
    
    def populate_table(self, devices):
        """Populate table with devices."""
        self.table.setRowCount(len(devices))
        
        for i, device in enumerate(devices):
            # Status badge
            status_widget = QWidget()
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(Theme.SPACE_SM, 0, 0, 0)
            status_badge = StatusBadge(device.status.lower(), show_icon=True)
            status_layout.addWidget(status_badge)
            status_layout.addStretch()
            self.table.setCellWidget(i, 0, status_widget)
            
            # Name
            self.table.setItem(i, 1, QTableWidgetItem(device.get_display_name()))
            
            # IP
            self.table.setItem(i, 2, QTableWidgetItem(device.ip))
            
            # MAC
            self.table.setItem(i, 3, QTableWidgetItem(device.mac))
            
            # Manufacturer
            manufacturer = getattr(device, 'manufacturer', 'Unknown')
            self.table.setItem(i, 4, QTableWidgetItem(manufacturer))
            
            # Type with icon
            detailed_type = getattr(device, 'detailed_type', device.device_type)
            type_icons = {
                'router': '🌐',
                'switch': '🔀',
                'computer': '💻',
                'mobile': '📱',
                'printer': '🖨️',
                'access_point': '📡',
                'nas': '💾',
                'apple_device': '🍎',
                'unknown': '❓'
            }
            icon = type_icons.get(detailed_type, '❓')
            self.table.setItem(i, 5, QTableWidgetItem(f"{icon} {detailed_type.capitalize()}"))
            
            # Actions button
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(Theme.SPACE_SM, 0, Theme.SPACE_SM, 0)
            
            btn_details = ActionButton("", "⋮", "icon")
            btn_details.setToolTip("Voir les détails")
            btn_details.clicked.connect(lambda checked, d=device: self.show_details(d))
            actions_layout.addWidget(btn_details)
            
            self.table.setCellWidget(i, 6, actions_widget)
    
    def filter_devices(self, search_text):
        """Filter devices based on search text."""
        if not search_text:
            self.populate_table(self.all_devices)
            return
        
        search_text = search_text.lower()
        filtered = [
            d for d in self.all_devices
            if search_text in d.get_display_name().lower()
            or search_text in d.ip.lower()
            or search_text in d.mac.lower()
            or search_text in getattr(d, 'manufacturer', '').lower()
        ]
        
        self.populate_table(filtered)
    
    def apply_filter(self, filter_type):
        """Apply status filter."""
        # Update button states
        self.btn_filter_all.setChecked(filter_type == "all")
        self.btn_filter_online.setChecked(filter_type == "online")
        self.btn_filter_offline.setChecked(filter_type == "offline")
        
        # Filter devices
        if filter_type == "all":
            filtered = self.all_devices
        elif filter_type == "online":
            filtered = [d for d in self.all_devices if d.status.lower() == STATUS_ONLINE]
        elif filter_type == "offline":
            filtered = [d for d in self.all_devices if d.status.lower() == STATUS_OFFLINE]
        else:
            filtered = self.all_devices
        
        self.populate_table(filtered)
    
    def refresh_theme(self):
        """Refresh theme for this widget."""
        # Update stat cards
        for card in [self.card_total, self.card_online, self.card_offline, self.card_blocked]:
            if hasattr(card, 'refresh_theme'):
                card.refresh_theme()
        
        # Re-polish the widget
        self.style().unpolish(self)
        self.style().polish(self)
        
        # Refresh the table (StatusBadges are newly created on populate_table, 
        # so they will use the new theme colors automatically)
        self.populate_table(self.all_devices)

    def show_details(self, device):
        """Show device details dialog."""
        dialog = DeviceDetailsDialog(device, self.device_manager, mode=self.mode)
        dialog.exec_()
        self.refresh_devices()  # Refresh in case device was blocked/unblocked
