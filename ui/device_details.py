from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame, QGridLayout, QTextEdit, QGroupBox, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from ui.theme import Theme
from config.constants import STATUS_ONLINE

class DeviceDetailsDialog(QDialog):
    def __init__(self, device, device_manager, mode="HOME_ROUTER"):
        super().__init__()
        self.device = device
        self.device_manager = device_manager
        self.mode = mode
        self.setWindowTitle(f"Détails de l'appareil - {device.get_display_name()}")
        self.setMinimumSize(600, 700)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        colors = Theme.get_colors()
        
        # Set dialog background
        self.setStyleSheet(f"background-color: {colors['BG_PRIMARY']}; color: {colors['TEXT_PRIMARY']};")
        
        # Title
        title = QLabel(f"📱 {self.device.get_display_name()}")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet(f"color: {colors['TEXT_PRIMARY']}; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # === Basic Information ===
        basic_group = self.create_group("Informations de Base", colors)
        basic_layout = QGridLayout()
        
        self.add_info_row(basic_layout, 0, "Adresse IP:", self.device.ip, colors)
        self.add_info_row(basic_layout, 1, "Adresse MAC:", self.device.mac, colors)
        self.add_info_row(basic_layout, 2, "Statut:", 
                         f"🟢 {self.device.status}" if self.device.status.lower() == STATUS_ONLINE else f"🔴 {self.device.status}", 
                         colors)
        self.add_info_row(basic_layout, 3, "Bloqué:", 
                         "🔒 Oui" if self.device.blocked else "✅ Non", 
                         colors)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # === Enhanced Information ===
        enhanced_group = self.create_group("Informations Enrichies", colors)
        enhanced_layout = QGridLayout()
        
        # Manufacturer
        manufacturer = getattr(self.device, 'manufacturer', 'Unknown')
        self.add_info_row(enhanced_layout, 0, "Fabricant:", manufacturer, colors)
        
        # Device Type
        detailed_type = getattr(self.device, 'detailed_type', self.device.device_type)
        device_type_map = {
            'router': '🌐 Routeur',
            'switch': '🔀 Switch',
            'computer': '💻 Ordinateur',
            'mobile': '📱 Mobile',
            'printer': '🖨️ Imprimante',
            'access_point': '📡 Point d\'accès',
            'nas': '💾 NAS',
            'network_device': '🔧 Équipement réseau',
            'apple_device': '🍎 Appareil Apple',
            'unknown': '❓ Inconnu'
        }
        type_display = device_type_map.get(detailed_type, f"❓ {detailed_type.capitalize()}")
        self.add_info_row(enhanced_layout, 1, "Type d'appareil:", type_display, colors)
        
        # Hostname resolution method
        hostname_method = getattr(self.device, 'hostname_method', 'Unknown')
        if hostname_method and hostname_method != 'None':
            method_display = f"✓ {hostname_method}"
        else:
            method_display = "❌ Non résolu"
        self.add_info_row(enhanced_layout, 2, "Méthode de résolution:", method_display, colors)
        
        # Bandwidth
        bandwidth = getattr(self.device, 'bandwidth_usage', 0)
        self.add_info_row(enhanced_layout, 3, "Bande passante:", f"{bandwidth} kbps", colors)
        
        enhanced_group.setLayout(enhanced_layout)
        layout.addWidget(enhanced_group)
        
        # === SNMP Information ===
        snmp_info = getattr(self.device, 'snmp_info', None)
        if snmp_info:
            snmp_group = self.create_group("Informations SNMP", colors)
            snmp_layout = QGridLayout()
            
            row = 0
            if 'sysName' in snmp_info:
                self.add_info_row(snmp_layout, row, "Nom système:", snmp_info['sysName'], colors)
                row += 1
            if 'sysDescr' in snmp_info:
                descr = snmp_info['sysDescr']
                if len(descr) > 60:
                    descr = descr[:60] + "..."
                self.add_info_row(snmp_layout, row, "Description:", descr, colors)
                row += 1
            if 'sysLocation' in snmp_info:
                self.add_info_row(snmp_layout, row, "Localisation:", snmp_info['sysLocation'], colors)
                row += 1
            if 'sysContact' in snmp_info:
                self.add_info_row(snmp_layout, row, "Contact:", snmp_info['sysContact'], colors)
                row += 1
            
            snmp_group.setLayout(snmp_layout)
            layout.addWidget(snmp_group)
        
        # === mDNS Services ===
        mdns_services = getattr(self.device, 'mdns_services', [])
        if mdns_services:
            mdns_group = self.create_group("Services mDNS Découverts", colors)
            mdns_text = QTextEdit()
            mdns_text.setReadOnly(True)
            mdns_text.setMaximumHeight(100)
            mdns_text.setStyleSheet(f"""
                background-color: {colors['BG_SECONDARY']};
                color: {colors['TEXT_PRIMARY']};
                border: 1px solid {colors['BORDER']};
                border-radius: 4px;
                padding: 5px;
            """)
            mdns_text.setText("\n".join(mdns_services))
            
            mdns_layout = QVBoxLayout()
            mdns_layout.addWidget(mdns_text)
            mdns_group.setLayout(mdns_layout)
            layout.addWidget(mdns_group)
        
        # === Actions ===
        actions_layout = QHBoxLayout()
        actions_layout.addStretch()
        
        if self.device.blocked:
            btn_unblock = QPushButton("🔓 Débloquer")
            btn_unblock.setStyleSheet(f"""
                background-color: {colors['SUCCESS']};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
            """)
            btn_unblock.clicked.connect(self.unblock_device)
            actions_layout.addWidget(btn_unblock)
        else:
            btn_block = QPushButton("🔒 Bloquer")
            btn_block.setStyleSheet(f"""
                background-color: {colors['DANGER']};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
            """)
            btn_block.clicked.connect(self.block_device)
            actions_layout.addWidget(btn_block)
        
        # Disable buttons if in Hotspot mode
        if self.mode == "PHONE_HOTSPOT":
            if 'btn_unblock' in locals():
                btn_unblock.setEnabled(False)
                btn_unblock.setToolTip("Désactivé en mode Hotspot")
            if 'btn_block' in locals():
                btn_block.setEnabled(False)
                btn_block.setToolTip("Désactivé en mode Hotspot")
            
            lbl_restricted = QLabel("⚠️ Blocage impossible sur un hotspot mobile")
            lbl_restricted.setStyleSheet("color: orange; font-weight: bold;")
            actions_layout.insertWidget(0, lbl_restricted)

        btn_close = QPushButton("Fermer")
        btn_close.setStyleSheet(f"""
            background-color: {colors['BG_SECONDARY']};
            color: {colors['TEXT_PRIMARY']};
            border: 1px solid {colors['BORDER']};
            padding: 10px 20px;
            border-radius: 6px;
        """)
        btn_close.clicked.connect(self.close)
        actions_layout.addWidget(btn_close)
        
        layout.addLayout(actions_layout)
    
    def create_group(self, title, colors):
        """Create a styled group box."""
        group = QGroupBox(title)
        group.setStyleSheet(f"""
            QGroupBox {{
                background-color: {colors['BG_SECONDARY']};
                border: 1px solid {colors['BORDER']};
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px;
                font-weight: bold;
                color: {colors['TEXT_PRIMARY']};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
        """)
        return group
    
    def add_info_row(self, layout, row, label_text, value_text, colors):
        """Add an information row to the layout."""
        label = QLabel(label_text)
        label.setStyleSheet(f"color: {colors['TEXT_SECONDARY']}; font-weight: bold;")
        
        value = QLabel(str(value_text))
        value.setStyleSheet(f"color: {colors['TEXT_PRIMARY']};")
        value.setWordWrap(True)
        
        layout.addWidget(label, row, 0)
        layout.addWidget(value, row, 1)

    def block_device(self):
        """Block the device."""
        confirm = QMessageBox.question(
            self, 
            "Confirmer le blocage", 
            f"Bloquer l'accès Internet pour {self.device.get_display_name()}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            self.device_manager.block_device(self.device.mac, user="GUI")
            self.device.blocked = True
            QMessageBox.information(self, "Bloqué", "L'appareil a été bloqué.")
            self.close()

    def unblock_device(self):
        """Unblock the device."""
        self.device_manager.unblock_device(self.device.mac, user="GUI")
        self.device.blocked = False
        QMessageBox.information(self, "Débloqué", "L'accès a été restauré.")
        self.close()
