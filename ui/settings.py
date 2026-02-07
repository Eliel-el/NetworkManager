from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QFrame, QComboBox, QCheckBox, QApplication,  QButtonGroup)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QColor, QFont, QCursor
from ui.theme import Theme

class ToggleSwitch(QCheckBox):
    def __init__(self, checked=False):
        super().__init__()
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        # Custom Toggle Style
        colors = Theme.get_colors()
        self.setStyleSheet(f"""
            QCheckBox::indicator {{
                width: 44px;
                height: 24px;
                border-radius: 12px;
                background-color: {colors['BORDER']};
            }}
            QCheckBox::indicator:checked {{
                background-color: {colors['ACCENT_PRIMARY']};
            }}
            QCheckBox::indicator:unchecked:hover {{
                background-color: #4b5563; /* Gray hover */
            }}
            /* The circle (knob) - simulated via border padding or image usually. 
               PyQt QSS for toggles is tricky without images. 
               Let's use a simpler approach or CSS trickery if possible.
               Alternatively, we rely on standard checkbox just styled big?
               Let's try a standard look but styled. */
        """)
        # Actually, for a nice toggle in pure QSS without images:
        # We handle painting or use a simplified indicator.
        # Let's stick to a robust simple checkbox for now to ensure it works, 
        # or a minimal styled one.
        self.setStyleSheet(f"""
            QCheckBox::indicator {{
                width: 40px;
                height: 20px;
                border-radius: 10px;
                background-color: #3b4354;
            }}
            QCheckBox::indicator:checked {{
                background-color: {colors['ACCENT_PRIMARY']};
                image: none;
            }}
        """)
        # Note: Proper animated toggle requires custom QWidget paintEvent. 
        # This is a static approximation.

class SettingsWidget(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(30)
        
        colors = Theme.get_colors()
        
        # 1. Header
        header_layout = QHBoxLayout()
        title = QLabel("Général")
        title.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {colors['TEXT_PRIMARY']};")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        btn_save = QPushButton("Enregistrer")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setIcon(QApplication.style().standardIcon(QApplication.style().SP_DialogSaveButton))
        btn_save.setStyleSheet(f"""
            background-color: {colors['ACCENT_PRIMARY']}; 
            color: white; 
            border: none; 
            padding: 8px 16px; 
            border-radius: 6px; 
            font-weight: bold;
        """)
        header_layout.addWidget(btn_save)
        
        layout.addLayout(header_layout)

        # 2. Section: Affichage
        layout.addWidget(self.create_section_header("Préférences d'affichage"))
        
        # Theme Row
        self.theme_group = QButtonGroup(self)
        theme_controls = QWidget()
        tc_layout = QHBoxLayout(theme_controls)
        tc_layout.setContentsMargins(0,0,0,0)
        tc_layout.setSpacing(0)
        
        # Segmented Control Style
        base_style = f"background-color: {colors['BG_SECONDARY']}; color: {colors['TEXT_SECONDARY']}; border: 1px solid {colors['BORDER']}; padding: 6px 12px;"
        
        btn_sys = QPushButton("Système")
        btn_sys.setCheckable(True)
        btn_sys.setChecked(True) # Default for now
        btn_sys.setStyleSheet(base_style + "border-top-left-radius: 6px; border-bottom-left-radius: 6px;")
        
        btn_light = QPushButton("Clair")
        btn_light.setCheckable(True)
        btn_light.setStyleSheet(base_style + "border-left: none;")
        btn_light.clicked.connect(lambda: self.change_theme("LIGHT"))
        
        btn_dark = QPushButton("Sombre")
        btn_dark.setCheckable(True)
        btn_dark.setStyleSheet(base_style + "border-left: none; border-top-right-radius: 6px; border-bottom-right-radius: 6px;")
        btn_dark.clicked.connect(lambda: self.change_theme("DARK"))
        
        self.theme_group.addButton(btn_sys)
        self.theme_group.addButton(btn_light)
        self.theme_group.addButton(btn_dark)
        
        tc_layout.addWidget(btn_sys)
        tc_layout.addWidget(btn_light)
        tc_layout.addWidget(btn_dark)
        
        layout.addWidget(self.create_row("contrast", "Thème", "Choisissez un thème clair, sombre ou système.", theme_controls))
        
        # Language Row
        combo_lang = QComboBox()
        combo_lang.addItems(["Français", "English", "Español"])
        combo_lang.setStyleSheet(f"""
            QComboBox {{
                background-color: {colors['BG_SECONDARY']};
                color: {colors['TEXT_PRIMARY']};
                border: 1px solid {colors['BORDER']};
                border-radius: 6px;
                padding: 5px 10px;
                min-width: 100px;
            }}
            QComboBox::drop-down {{ border: none; }}
        """)
        layout.addWidget(self.create_row("translate", "Langue", "Sélectionnez la langue de l'interface.", combo_lang))

        # 3. Section: Notifications
        layout.addSpacing(10)
        layout.addWidget(self.create_section_header("Notifications"))
        
        # Email Row
        toggle_email = ToggleSwitch(checked=True)
        layout.addWidget(self.create_row("mail", "Notifications par email", "Recevez des résumés et alertes par email.", toggle_email))
        
        # In-App Row
        toggle_app = ToggleSwitch(checked=True)
        layout.addWidget(self.create_row("notifications", "Notifications in-app", "Afficher les notifications dans l'application.", toggle_app))
        
        # 4. Section: Base de données
        layout.addSpacing(10)
        layout.addWidget(self.create_section_header("Maintenance de la Base de Données"))
        
        # Cleanup Row
        btn_cleanup = QPushButton("Nettoyer")
        btn_cleanup.setCursor(Qt.PointingHandCursor)
        btn_cleanup.setStyleSheet(f"background-color: {colors['BG_SECONDARY']}; color: {colors['TEXT_PRIMARY']}; border: 1px solid {colors['BORDER']}; padding: 6px 12px; border-radius: 6px;")
        btn_cleanup.clicked.connect(self.cleanup_db)
        layout.addWidget(self.create_row("delete_sweep", "Nettoyer les anciens appareils", "Supprimer les appareils non vus depuis plus de 30 jours.", btn_cleanup))
        
        # Reset Row
        btn_reset = QPushButton("Réinitialiser")
        btn_reset.setCursor(Qt.PointingHandCursor)
        btn_reset.setStyleSheet(f"background-color: {colors['DANGER']}; color: white; border: none; padding: 6px 12px; border-radius: 6px; font-weight: bold;")
        btn_reset.clicked.connect(self.reset_db)
        layout.addWidget(self.create_row("database", "Réinitialiser la base de données", "EFFACER TOUTES LES DONNÉES (Appareils, Historique, Logs).", btn_reset))
        
        layout.addStretch()

    def create_section_header(self, text):
        lbl = QLabel(text)
        colors = Theme.get_colors()
        lbl.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {colors['TEXT_PRIMARY']}; border-bottom: 1px solid {colors['BORDER']}; padding-bottom: 5px;")
        return lbl

    def create_row(self, icon_name, title, subtitle, control_widget):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Icon
        colors = Theme.get_colors()
        icon_box = QLabel()
        icon_box.setFixedSize(40, 40)
        icon_box.setStyleSheet(f"background-color: {colors['BORDER']}; border-radius: 8px; color: {colors['TEXT_SECONDARY']}; font-size: 20px; qproperty-alignment: AlignCenter;")
        
        # Map some icons to text chars approximately
        icon_map = {
            "contrast": "◑", 
            "translate": "文", 
            "mail": "✉", 
            "notifications": "🔔",
            "delete_sweep": "🧹",
            "database": "🗄️"
        }
        icon_box.setText(icon_map.get(icon_name, "?"))
        
        layout.addWidget(icon_box)
        
        # Text
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        
        t = QLabel(title)
        t.setStyleSheet(f"font-size: 16px; font-weight: 500; color: {colors['TEXT_PRIMARY']};")
        text_layout.addWidget(t)
        
        st = QLabel(subtitle)
        st.setStyleSheet(f"font-size: 13px; color: {colors['TEXT_SECONDARY']};")
        text_layout.addWidget(st)
        
        layout.addLayout(text_layout)
        layout.addStretch()
        
        # Control
        layout.addWidget(control_widget)
        
        return row

    def change_theme(self, theme_name):
        # Update Global Theme
        Theme.apply_theme(QApplication.instance(), theme_name)
        # Notify Main Window to repaint
        if self.main_window:
            self.main_window.refresh_theme()

    def refresh_theme(self):
        """Refresh the theme for the settings widget."""
        # Clear and rebuild UI to apply new theme colors to hardcoded parts
        if self.layout():
            import sip
            sip.delete(self.layout())
        self.init_ui()

    def cleanup_db(self):
        from PyQt5.QtWidgets import QMessageBox
        confirm = QMessageBox.question(self, "Confirmer le nettoyage", 
                                       "Supprimer les appareils inactifs de plus de 30 jours ?", 
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            success, count = self.main_window.device_manager.cleanup_database()
            if success:
                QMessageBox.information(self, "Succès", f"{count} appareils supprimés.")
            else:
                QMessageBox.critical(self, "Erreur", "Le nettoyage a échoué.")

    def reset_db(self):
        from PyQt5.QtWidgets import QMessageBox
        confirm = QMessageBox.critical(self, "ATTENTION - Action Irréversible", 
                                     "Êtes-vous sûr de vouloir EFFACER TOUTE la base de données ?\nCette action supprimera tous les appareils, l'historique et les logs.", 
                                     QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            success = self.main_window.device_manager.clear_database()
            if success:
                QMessageBox.information(self, "Succès", "La base de données a été réinitialisée.")
            else:
                QMessageBox.critical(self, "Erreur", "La réinitialisation a échoué.")
