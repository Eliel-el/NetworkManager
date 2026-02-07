"""
Professional Dashboard - NetworkManager
Modern, clean dashboard with professional design.
"""
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QFrame, QPushButton, QStackedWidget, QLabel, 
                             QApplication, QScrollArea, QTableWidget, 
                             QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QCursor, QColor
import random
import platform
from ui.theme import Theme
from ui.components.stat_card import StatCard
from ui.components.action_button import ActionButton
from ui.components.status_badge import StatusBadge
from services.network_monitor import NetworkMonitor
from ui.components.toast import ToastManager
from ui.components.event_feed import EventFeed
from ui.devices import DevicesWidget
from ui.router_controls import RouterControlsWidget
from ui.settings import SettingsWidget
from ui.reports import ReportsWidget
from ui.architecture import ArchitectureWidget
from ui.components.charts import LineChartWidget
from controllers.network_scan import NetworkScanner
from controllers.device_manager import DeviceManager
from controllers.router_api import RouterAPI
from controllers.network_environment import NetworkEnvironment
from services.dhcp_listener import DHCPListener

class DashboardWindow(QMainWindow):
    """Professional dashboard window."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NetworkManager Pro")
        self.resize(1400, 900)
        
        # Apply professional theme
        Theme.apply_theme(QApplication.instance(), "DARK")
        
        # Initialize controllers
        self.scanner = NetworkScanner()
        self.router_api = RouterAPI()
        self.device_manager = DeviceManager(use_database=True)
        self.net_env = NetworkEnvironment()
        self.network_mode = self.net_env.detect()
        
        # Initialize toast manager
        self.toast_manager = None  # Will be set after UI init
        
        # Initialize DHCP listener
        self.dhcp_listener = DHCPListener(
            on_device_connect=self.on_dhcp_connect,
            on_device_disconnect=self.on_dhcp_disconnect
        )
        
        self.init_ui()
        
        # Set toast manager after UI is created
        self.toast_manager = ToastManager(self)
        
        # Initialize network monitor
        self.net_monitor = NetworkMonitor()
        
        # Subscribe to events
        if self.device_manager.event_manager:
            self.device_manager.event_manager.subscribe(self.on_event)
        
        # Auto-update timer
        self.stats_timer = QTimer()
        self.stats_timer.timeout.connect(self.update_stats)
        self.stats_timer.start(5000)  # General stats every 5s
        
        self.throughput_timer = QTimer()
        self.throughput_timer.timeout.connect(self.update_throughput)
        self.throughput_timer.start(1000)  # Throughput history every 1s
        
        # Start DHCP listener
        self.dhcp_listener.start()
        
        # Initial scan
        self.update_network_info()
        self.run_scan()
    
    def update_network_info(self):
        """Update the sidebar network information labels."""
        from utils.network_utils import get_network_name
        ssid = get_network_name()
        mode_label = self.net_env.get_mode_label()
        
        self.lbl_network.setText(f"Réseau: {ssid}")
        self.lbl_mode.setText(f"Mode: {mode_label}")
        self.lbl_device.setText(f"Machine: {platform.node()}")
    
    def init_ui(self):
        """Initialize the user interface."""
        colors = Theme.get_colors()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === SIDEBAR ===
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # === MAIN CONTENT ===
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(
            Theme.SPACE_2XL, Theme.SPACE_2XL, 
            Theme.SPACE_2XL, Theme.SPACE_2XL
        )
        content_layout.setSpacing(Theme.SPACE_2XL)
        
        # Wrap Stacked pages in a Scroll Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet("background: transparent; border: none;")
        
        self.pages = QStackedWidget()
        scroll_area.setWidget(self.pages)
        
        # Dashboard page (already includes stretch/spacing)
        self.page_dashboard = self.create_dashboard_page()
        self.pages.addWidget(self.page_dashboard)
        
        # ... Other pages ...
        self.devices_tab = DevicesWidget(self.device_manager, scan_callback=self.run_scan, mode=self.network_mode)
        self.pages.addWidget(self.devices_tab)
        
        self.arch_tab = ArchitectureWidget(self.device_manager, mode=self.network_mode)
        self.pages.addWidget(self.arch_tab)
        
        self.reports_tab = ReportsWidget(self.device_manager)
        self.pages.addWidget(self.reports_tab)
        
        self.controls_tab = RouterControlsWidget(self.router_api, mode=self.network_mode)
        self.pages.addWidget(self.controls_tab)
        
        self.settings_tab = SettingsWidget(self)
        self.pages.addWidget(self.settings_tab)
        
        content_layout.addWidget(scroll_area)
        main_layout.addWidget(content_area, 1)
    
    def create_sidebar(self):
        """Create modern sidebar inspired by the model."""
        colors = Theme.get_colors()
        
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(Theme.SPACE_MD, Theme.SPACE_XL, Theme.SPACE_MD, Theme.SPACE_XL)
        layout.setSpacing(Theme.SPACE_MD)
        
        # === USER PROFILE SECTION ===
        profile_frame = QFrame()
        profile_layout = QHBoxLayout(profile_frame)
        profile_layout.setContentsMargins(Theme.SPACE_SM, 0, 0, Theme.SPACE_LG)
        profile_layout.setSpacing(Theme.SPACE_MD)
        
        # Avatar (Simple circle with initial)
        avatar = QLabel("A")
        avatar.setFixedSize(48, 48)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet(f"""
            background-color: {colors['BG_CARD']};
            color: {colors['TEXT_PRIMARY']};
            border: 2px solid {colors['BORDER']};
            border-radius: 24px;
            font-weight: bold;
            font-size: 18px;
        """)
        
        # User Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(0)
        name_label = QLabel("Admin Réseau")
        name_label.setStyleSheet(f"font-weight: bold; color: {colors['TEXT_PRIMARY']}; font-size: 14px;")
        email_label = QLabel("admin@lan.local")
        email_label.setStyleSheet(f"color: {colors['TEXT_MUTED']}; font-size: 12px;")
        info_layout.addWidget(name_label)
        info_layout.addWidget(email_label)
        
        profile_layout.addWidget(avatar)
        profile_layout.addLayout(info_layout)
        layout.addWidget(profile_frame)
        
        layout.addSpacing(Theme.SPACE_LG)
        
        # === NAVIGATION ===
        self.btn_dashboard = self.create_nav_button("📊", "Tableau de bord", 0, checked=True)
        self.btn_arch = self.create_nav_button("🗺️", "Topologie", 2)
        self.btn_devices = self.create_nav_button("📱", "Appareils", 1)
        self.btn_alerts = self.create_nav_button("🔔", "Alertes", 11) # Dummy placeholder for Alerts
        self.btn_reports = self.create_nav_button("📈", "Rapports", 3)
        
        layout.addWidget(self.btn_dashboard)
        layout.addWidget(self.btn_arch)
        layout.addWidget(self.btn_devices)
        layout.addWidget(self.btn_alerts)
        layout.addWidget(self.btn_reports)
        
        layout.addStretch()
        
        # === BOTTOM SECTION (Paramètres & Aide) ===
        self.btn_settings = self.create_nav_button("⚙️", "Paramètres", 5)
        self.btn_help = self.create_nav_button("❓", "Aide", 12) # Dummy help page
        
        layout.addWidget(self.btn_settings)
        layout.addWidget(self.btn_help)
        
        # === NETWORK ENVIRONMENT INFO ===
        layout.addSpacing(Theme.SPACE_LG)
        info_card = QFrame()
        info_card.setProperty("class", "card")
        info_card.setStyleSheet(f"background-color: {colors['BG_PRIMARY']}; border: 1px solid {colors['BORDER']};")
        icl = QVBoxLayout(info_card)
        icl.setSpacing(4)
        
        self.lbl_network = QLabel("Réseau: Connecté")
        self.lbl_network.setStyleSheet(f"font-size: 12px; color: {colors['TEXT_PRIMARY']};")
        self.lbl_mode = QLabel("Mode: Détection...")
        self.lbl_mode.setStyleSheet(f"font-size: 12px; color: {colors['ACCENT_PRIMARY']}; font-weight: bold;")
        self.lbl_device = QLabel(f"Appareil: {platform.node()}")
        self.lbl_device.setStyleSheet(f"font-size: 11px; color: {colors['TEXT_MUTED']};")
        
        icl.addWidget(self.lbl_network)
        icl.addWidget(self.lbl_mode)
        icl.addWidget(self.lbl_device)
        layout.addWidget(info_card)
        
        return sidebar
    
    def create_nav_button(self, icon, text, page_index, checked=False):
        """Create a navigation button."""
        btn = QPushButton(f"{icon}  {text}")
        btn.setProperty("class", "nav-button")
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.setChecked(checked)
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        btn.clicked.connect(lambda: self.switch_page(page_index))
        return btn
    
    def switch_page(self, index):
        """Switch to a different page."""
        self.pages.setCurrentIndex(index)
    
    def create_dashboard_page(self):
        """Create the dashboard page following the model layout."""
        colors = Theme.get_colors()
        from ui.components.charts import BarChartWidget, LineChartWidget
        
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Theme.SPACE_XL)
        
        # === HEADER SECTION ===
        header_layout = QHBoxLayout()
        header_text_layout = QVBoxLayout()
        header_text_layout.setSpacing(Theme.SPACE_XS)
        
        title = QLabel("Tableau de bord du réseau")
        title.setProperty("class", "heading-1")
        header_text_layout.addWidget(title)
        
        subtitle = QLabel("Aperçu général de l'état du réseau en temps réel.")
        subtitle.setProperty("class", "text-secondary")
        header_text_layout.addWidget(subtitle)
        
        header_layout.addLayout(header_text_layout)
        header_layout.addStretch()
        
        self.btn_scan = QPushButton("🎯 Lancer un scan")
        self.btn_scan.setProperty("class", "btn-primary")
        self.btn_scan.setFixedWidth(200)
        self.btn_scan.clicked.connect(self.run_scan)
        header_layout.addWidget(self.btn_scan)
        
        layout.addLayout(header_layout)
        
        # === STATS ROW (4 cards) ===
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(Theme.SPACE_LG)
        
        self.card_online = StatCard("Appareils en ligne", "0 / 0", "🟢", "0%", True)
        self.card_alerts = StatCard("Alertes critiques", "0", "🔴", "0%", False)
        self.card_subnets = StatCard("Sous-réseaux actifs", "1", "🌐", "0%", True)
        self.card_traffic = StatCard("Débit actuel", "0 Mbps", "📶", "0%", True)
        
        stats_layout.addWidget(self.card_online)
        stats_layout.addWidget(self.card_alerts)
        stats_layout.addWidget(self.card_subnets)
        stats_layout.addWidget(self.card_traffic)
        
        layout.addLayout(stats_layout)
        
        # === ANALYTICS ROW (2 charts) ===
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(Theme.SPACE_LG)
        
        # Left: Device Distribution (Bar Chart)
        dist_container = QFrame()
        dist_container.setProperty("class", "card")
        dist_layout = QVBoxLayout(dist_container)
        dist_label = QLabel("Répartition des appareils")
        dist_label.setProperty("class", "heading-3")
        dist_layout.addWidget(dist_label)
        self.dist_chart = BarChartWidget()
        dist_layout.addWidget(self.dist_chart)
        charts_layout.addWidget(dist_container, 3)
        
        # Right: Activity (Line Chart)
        activity_container = QFrame()
        activity_container.setProperty("class", "card")
        activity_layout = QVBoxLayout(activity_container)
        activity_label = QLabel("Activité du réseau (dernière heure)")
        activity_label.setProperty("class", "heading-3")
        activity_layout.addWidget(activity_label)
        self.activity_chart = LineChartWidget()
        self.activity_data = [0] * 30
        activity_layout.addWidget(self.activity_chart)
        charts_layout.addWidget(activity_container, 4)
        
        layout.addLayout(charts_layout)
        
        # === TABLE SECTION ===
        table_label = QLabel("Appareils sur le réseau")
        table_label.setProperty("class", "heading-3")
        layout.addWidget(table_label)
        
        self.recent_table = self.create_recent_table()
        layout.addWidget(self.recent_table)
        
        layout.addStretch()
        return page
    
    def create_recent_table(self):
        """Create recent devices table with model's columns."""
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Statut", "Nom / IP", "Type", "Adresse MAC", "Dernière activité"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setShowGrid(False)
        table.setMinimumHeight(250)
        return table
    
    def update_throughput(self):
        """High-frequency update for throughput data."""
        mbps = self.net_monitor.get_throughput()
        self.card_traffic.update_value(f"{mbps} Mbps")
        
        # Small random trend for visual flavor if real trend isn't calculated
        trend = random.randint(-2, 2)
        trend_label = f"{'+' if trend >= 0 else ''}{trend}%"
        self.card_traffic.trend_label.setText(trend_label) if self.card_traffic.trend_label else None
        
        # Update line chart with history
        self.activity_chart.set_data(self.net_monitor.get_history())
        
    def update_stats(self):
        """Update dashboard statistics with real data from manager."""
        try:
            stats = self.device_manager.get_statistics()
            
            # Update stat cards
            self.card_online.update_value(f"{stats['online']} / {stats['total']}")
            self.card_alerts.update_value(str(stats['blocked']))
            
            # Update devices table
            devices = self.device_manager.get_all_devices()
            recent = devices[-10:] if len(devices) > 10 else devices
            recent.reverse()
            
            self.recent_table.setRowCount(len(recent))
            for i, dev in enumerate(recent):
                # Statut column
                status_widget = QWidget()
                status_layout = QHBoxLayout(status_widget)
                status_layout.setContentsMargins(10, 0, 0, 0)
                status_badge = StatusBadge(dev.status.lower(), show_icon=True)
                status_layout.addWidget(status_badge)
                status_layout.addStretch()
                self.recent_table.setCellWidget(i, 0, status_widget)
                
                # Nom / IP
                display_name = dev.get_display_name()
                name_item = QTableWidgetItem(f"{display_name} / {dev.ip}")
                self.recent_table.setItem(i, 1, name_item)
                
                # Type
                dtype = getattr(dev, 'detailed_type', dev.device_type).capitalize()
                self.recent_table.setItem(i, 2, QTableWidgetItem(dtype))
                
                # MAC
                self.recent_table.setItem(i, 3, QTableWidgetItem(dev.mac))
                
                # Activity
                self.recent_table.setItem(i, 4, QTableWidgetItem("Maintenant"))
                
            # Update Distribution Chart
            dist = {}
            for d in devices:
                dt = getattr(d, 'detailed_type', d.device_type).capitalize()
                dist[dt] = dist.get(dt, 0) + 1
            self.dist_chart.set_data(dist)
        
        except Exception as e:
            pass  # Silently fail
    
    def run_scan(self):
        """Run network scan."""
        self.btn_scan.setText("⏳ Scan en cours...")
        self.btn_scan.setEnabled(False)
        
        from controllers.scan_worker import ScanWorker
        self.worker = ScanWorker(self.scanner)
        self.worker.finished.connect(self.on_scan_finished)
        self.worker.error.connect(self.on_scan_error)
        self.worker.start()
    
    def on_scan_finished(self, devices):
        """Handle scan completion."""
        self.device_manager.update_devices(devices, full_scan=True)
        
        # Refresh views
        if hasattr(self, 'devices_tab'):
            self.devices_tab.refresh_devices()
        if hasattr(self, 'arch_tab'):
            self.arch_tab.refresh_view()
        
        self.update_stats()
        
        # Restore button
        self.btn_scan.setText("🔍 Scanner")
        self.btn_scan.setEnabled(True)
    
    def on_scan_error(self, err_msg):
        """Handle scan error."""
        print(f"Scan Error: {err_msg}")
        self.btn_scan.setText("🔍 Scanner")
        self.btn_scan.setEnabled(True)
    
    def on_dhcp_connect(self, mac, ip, hostname):
        """Handle DHCP connection event."""
        if self.toast_manager:
            device_name = hostname if hostname else ip if ip else mac
            self.toast_manager.info(f"Nouvel appareil: {device_name}")
    
    def on_dhcp_disconnect(self, mac, ip):
        """Handle DHCP disconnection event."""
        device = self.device_manager.get_device_by_mac(mac)
        if device and self.toast_manager:
            self.toast_manager.warning(f"{device.hostname} déconnecté")
    
    def on_event(self, event):
        """Handle application events."""
        if self.toast_manager:
            event_type = event.get('type')
            message = event.get('message', '')
            
            if event_type == 'DEVICE_CONNECTED':
                self.toast_manager.success(message, duration=2000)
            elif event_type == 'DEVICE_BLOCKED':
                self.toast_manager.error(message, duration=3000)
    
    def refresh_theme(self):
        """Refresh the UI theme across the entire window."""
        colors = Theme.get_colors()
        
        # 1. Update window background
        self.setStyleSheet(f"background-color: {colors['BG_PRIMARY']};")
        
        # 2. Update Sidebar logo and brand labels
        # Note: We should ideally have stored references or use object names
        # Based on current code, we might need to find them or rely on QSS 
        # but some are hardcoded in init_ui/create_sidebar.
        
        # Since we can't easily reach into private layouts without references,
        # we trigger a re-polish of the whole app first
        QApplication.instance().processEvents() 
        self.style().unpolish(self)
        self.style().polish(self)
        
        # Update specifically colored labels in sidebar
        for child in self.findChildren(QLabel):
            if child.text() == "🌐 NetworkManager":
                child.setStyleSheet(f"font-size: {Theme.FONT_SIZE_2XL}px; font-weight: bold; color: {colors['TEXT_PRIMARY']};")
            
        # Update Info Box labels
        if hasattr(self, 'lbl_device'):
            self.lbl_device.setStyleSheet(f"font-size: {Theme.FONT_SIZE_SM}px; color: {colors['TEXT_PRIMARY']};")
        if hasattr(self, 'lbl_network'):
            self.lbl_network.setStyleSheet(f"font-size: {Theme.FONT_SIZE_SM}px; color: {colors['TEXT_PRIMARY']};")
        if hasattr(self, 'lbl_mode'):
            self.lbl_mode.setStyleSheet(f"font-size: {Theme.FONT_SIZE_SM}px; color: {colors['ACCENT_PRIMARY']};")
        
        # 3. Refresh tabs
        if hasattr(self, 'devices_tab') and hasattr(self.devices_tab, 'refresh_theme'):
            self.devices_tab.refresh_theme()
        if hasattr(self, 'arch_tab') and hasattr(self.arch_tab, 'refresh_theme'):
            self.arch_tab.refresh_theme()
        if hasattr(self, 'reports_tab') and hasattr(self.reports_tab, 'refresh_theme'):
            self.reports_tab.refresh_theme()
        if hasattr(self, 'controls_tab') and hasattr(self.controls_tab, 'refresh_theme'):
            self.controls_tab.refresh_theme()
            
        # 4. Refresh Dashboard page (stat cards etc)
        # For simplicity, we can just update the cards if they are stored
        for card in [self.card_total, self.card_online, self.card_offline, self.card_blocked]:
            if hasattr(card, 'refresh_theme'):
                card.refresh_theme()
            else:
                card.style().unpolish(card)
                card.style().polish(card)
            
        # Update header title/subtitle in dashboard page
        # We can find them by class property if we set them, 
        # but for now re-polish should handle most things via QSS.
        
        self.update()

    def closeEvent(self, event):
        """Handle window close."""
        if hasattr(self, 'dhcp_listener'):
            self.dhcp_listener.stop()
        if hasattr(self, 'device_manager') and self.device_manager.db:
            self.device_manager.db.close()
        event.accept()
