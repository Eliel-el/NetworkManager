from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton, QHBoxLayout, QLabel, QLineEdit, QMessageBox
from PyQt5.QtCore import Qt

class RouterControlsWidget(QWidget):
    def __init__(self, router_api, mode="HOME_ROUTER"):
        super().__init__()
        self.router_api = router_api
        self.mode = mode
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        lbl = QLabel("Actions Rapides")
        lbl.setProperty("role", "heading")
        layout.addWidget(lbl)
        
        # Reboot
        self.btn_reboot = QPushButton("Redémarrer le Routeur")
        self.btn_reboot.setProperty("class", "Danger")
        self.btn_reboot.setCursor(Qt.PointingHandCursor)
        self.btn_reboot.clicked.connect(self.handle_reboot)
        layout.addWidget(self.btn_reboot)
        
        # Command execution
        layout.addSpacing(20)
        layout.addWidget(QLabel("Exécuter une commande (SSH) :"))
        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("ls -la /tmp")
        layout.addWidget(self.cmd_input)
        
        self.btn_exec = QPushButton("Exécuter")
        self.btn_exec.setProperty("class", "Primary")
        self.btn_exec.setCursor(Qt.PointingHandCursor)
        self.btn_exec.clicked.connect(self.handle_command)
        layout.addWidget(self.btn_exec)
        
        # --- GLOBAL CONTROLS ---
        layout.addSpacing(40)
        
        glob_lbl = QLabel("Contrôle Global")
        glob_lbl.setProperty("role", "heading")
        layout.addWidget(glob_lbl)
        
        layout.addWidget(QLabel("Gérer l'accès internet pour TOUS les appareils du réseau."))
        
        btn_layout = QHBoxLayout()
        
        self.btn_cut_all = QPushButton("COUPER INTERNET (TOUT)")
        self.btn_cut_all.setProperty("class", "Danger")
        self.btn_cut_all.setCursor(Qt.PointingHandCursor)
        self.btn_cut_all.clicked.connect(self.handle_cut_global)
        
        self.btn_restore_all = QPushButton("RÉTABLIR INTERNET (TOUT)")
        self.btn_restore_all.setProperty("class", "Primary")
        self.btn_restore_all.setCursor(Qt.PointingHandCursor)
        self.btn_restore_all.clicked.connect(self.handle_restore_global)
        
        btn_layout.addWidget(self.btn_cut_all)
        btn_layout.addWidget(self.btn_restore_all)
        
        layout.addLayout(btn_layout)
        
        layout.addStretch()
        self.setLayout(layout)
        
        # Apply mode constraints
        self.update_mode(mode)

    def update_mode(self, mode):
        """Update the widget based on network mode."""
        self.mode = mode
        
        # Determine restrictions
        # Only ROUTER_ADMIN, LAN, and PC_ROUTER have full control
        full_control = mode in ["ROUTER_ADMIN", "LAN", "PC_ROUTER"]
        is_hotspot = (mode == "PHONE_HOTSPOT")
        
        # Disable controls if not full control
        self.btn_reboot.setEnabled(full_control)
        self.cmd_input.setEnabled(full_control)
        self.btn_cut_all.setEnabled(full_control)
        self.btn_restore_all.setEnabled(full_control)
        
        # Clear previous warning if exists
        if hasattr(self, 'lbl_info'):
            self.lbl_info.deleteLater()
            delattr(self, 'lbl_info')

        if not full_control:
            msg = "⚠️ Fonctions Limitées : "
            if is_hotspot:
                msg += "Vous êtes sur un hotspot mobile. Le contrôle SSH est impossible."
            else:
                msg += "Le routeur n'autorise pas l'accès SSH ou SNMP. Contrôle à distance indisponible."
                
            self.lbl_info = QLabel(msg)
            self.lbl_info.setStyleSheet("color: #fbbf24; font-weight: bold; margin-top: 10px; padding: 10px; border: 1px solid #fbbf2433; border-radius: 4px;")
            self.lbl_info.setWordWrap(True)
            self.layout().insertWidget(1, self.lbl_info)

    def refresh_theme(self):
        """Refresh theme for router controls."""
        self.style().unpolish(self)
        self.style().polish(self)
        # RouterControls uses mostly QSS classes, so re-polish is usually enough.

    def handle_reboot(self):
        confirm = QMessageBox.question(self, "Confirmer le redémarrage", "Êtes-vous sûr de vouloir redémarrer le routeur ?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            self.router_api.reboot_router()
            QMessageBox.information(self, "Info", "Commande de redémarrage envoyée.")

    def handle_command(self):
        cmd = self.cmd_input.text()
        if cmd:
            output = self.router_api.execute_command(cmd)
            QMessageBox.information(self, "Sortie Commande", str(output))

    def handle_cut_global(self):
        confirm = QMessageBox.question(self, "ATTENTION CRITIQUE", "Êtes-vous sûr de vouloir COUPER INTERNET pour TOUT LE MONDE ?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            self.router_api.cut_internet_globally()
            QMessageBox.warning(self, "Internet Coupé", "L'accès internet global a été désactivé.")

    def handle_restore_global(self):
        self.router_api.restore_internet_globally()
        QMessageBox.information(self, "Internet Rétabli", "L'accès internet global a été rétabli.")
