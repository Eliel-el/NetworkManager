"""
Professional Theme System
Modern design system with cohesive colors, typography, and components.
"""
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont, QPalette, QColor
from PyQt5.QtCore import Qt

# === Professional Color Palette ===

PROFESSIONAL_DARK = {
    # Backgrounds
    "BG_PRIMARY": "#0F111A",      # Deep navy-black (Model)
    "BG_SECONDARY": "#151824",    # Sidebar navy
    "BG_CARD": "#1C1F2E",         # Card background
    "BG_HOVER": "#252B44",        # Hover state
    
    # Accents
    "ACCENT_PRIMARY": "#2563EB",  # Vibrant blue (Model)
    "ACCENT_SECONDARY": "#3B82F6", # Sky blue
    "ACCENT_GRADIENT_START": "#2563EB",
    "ACCENT_GRADIENT_END": "#6366F1",
    
    # Status Colors
    "SUCCESS": "#22C55E",         # Modern green
    "WARNING": "#F59E0B",         # Amber
    "DANGER": "#EF4444",          # Red
    "INFO": "#3B82F6",            # Blue
    
    # Text
    "TEXT_PRIMARY": "#FFFFFF",    # Pure white
    "TEXT_SECONDARY": "#94A3B8",  # Slate gray
    "TEXT_MUTED": "#64748B",      # Muted slate
    
    # Borders & Dividers
    "BORDER": "#2D334D",          # Subtle border
    "DIVIDER": "#1E293B",         # Dark divider
    
    # Overlays
    "OVERLAY": "rgba(0, 0, 0, 0.6)",
    "OVERLAY_LIGHT": "rgba(0, 0, 0, 0.3)",
}

PROFESSIONAL_LIGHT = {
    # Backgrounds
    "BG_PRIMARY": "#F8FAFC",
    "BG_SECONDARY": "#FFFFFF",
    "BG_CARD": "#FFFFFF",
    "BG_HOVER": "#F1F5F9",
    
    # Accents
    "ACCENT_PRIMARY": "#2563EB",
    "ACCENT_SECONDARY": "#3B82F6",
    "ACCENT_GRADIENT_START": "#2563EB",
    "ACCENT_GRADIENT_END": "#3B82F6",
    
    # Status Colors
    "SUCCESS": "#22C55E",
    "WARNING": "#F59E0B",
    "DANGER": "#EF4444",
    "INFO": "#3B82F6",
    
    # Text
    "TEXT_PRIMARY": "#0F172A",
    "TEXT_SECONDARY": "#475569",
    "TEXT_MUTED": "#64748B",
    
    # Borders & Dividers
    "BORDER": "#E2E8F0",
    "DIVIDER": "#F1F5F9",
    
    # Overlays
    "OVERLAY": "rgba(0, 0, 0, 0.5)",
    "OVERLAY_LIGHT": "rgba(0, 0, 0, 0.2)",
}

class Theme:
    """Professional theme manager."""
    
    current_theme = "DARK"
    
    # Typography
    FONT_FAMILY = "Inter"
    FONT_FAMILY_FALLBACK = "Segoe UI"
    FONT_FAMILY_MONO = "JetBrains Mono"
    FONT_FAMILY_MONO_FALLBACK = "Consolas"
    
    # Font Sizes
    FONT_SIZE_XS = 11
    FONT_SIZE_SM = 12
    FONT_SIZE_BASE = 14
    FONT_SIZE_LG = 16
    FONT_SIZE_XL = 18
    FONT_SIZE_2XL = 20
    FONT_SIZE_3XL = 24
    
    # Spacing
    SPACE_XS = 5
    SPACE_SM = 10
    SPACE_MD = 16
    SPACE_LG = 20
    SPACE_XL = 24
    SPACE_2XL = 32
    
    # Border Radius
    RADIUS_SM = 6
    RADIUS_MD = 10
    RADIUS_LG = 16
    RADIUS_XL = 24
    RADIUS_FULL = 9999
    
    # Shadows
    SHADOW_SM = "0 1px 2px 0 rgba(0, 0, 0, 0.05)"
    SHADOW_MD = "0 4px 6px -1px rgba(0, 0, 0, 0.1)"
    SHADOW_LG = "0 10px 15px -3px rgba(0, 0, 0, 0.1)"
    SHADOW_XL = "0 20px 25px -5px rgba(0, 0, 0, 0.1)"
    
    @staticmethod
    def get_colors():
        """Get current theme colors."""
        return PROFESSIONAL_DARK if Theme.current_theme == "DARK" else PROFESSIONAL_LIGHT
    
    @staticmethod
    def apply_theme(app: QApplication, theme_name="DARK"):
        """Apply professional theme to application."""
        Theme.current_theme = theme_name
        colors = Theme.get_colors()
        
        app.setStyle("Fusion")
        
        # Set global font
        try:
            font = QFont(Theme.FONT_FAMILY, Theme.FONT_SIZE_BASE)
        except:
            font = QFont(Theme.FONT_FAMILY_FALLBACK, Theme.FONT_SIZE_BASE)
        app.setFont(font)
        
        # Professional QSS Stylesheet
        qss = f"""
            /* === GLOBAL === */
            QMainWindow, QDialog {{
                background-color: {colors['BG_PRIMARY']};
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QWidget {{
                color: {colors['TEXT_PRIMARY']};
                background-color: transparent;
            }}
            
            /* === TYPOGRAPHY === */
            QLabel {{
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QLabel[class="heading-1"] {{
                font-size: {Theme.FONT_SIZE_3XL}px;
                font-weight: bold;
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QLabel[class="heading-2"] {{
                font-size: {Theme.FONT_SIZE_2XL}px;
                font-weight: 600;
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QLabel[class="heading-3"] {{
                font-size: {Theme.FONT_SIZE_XL}px;
                font-weight: 600;
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QLabel[class="text-secondary"] {{
                color: {colors['TEXT_SECONDARY']};
            }}
            
            QLabel[class="text-muted"] {{
                color: {colors['TEXT_MUTED']};
                font-size: {Theme.FONT_SIZE_SM}px;
            }}
            
            /* === CARDS === */
            QFrame[class="card"] {{
                background-color: {colors['BG_CARD']};
                border: 1px solid {colors['BORDER']};
                border-radius: {Theme.RADIUS_LG}px;
                padding: {Theme.SPACE_LG}px;
            }}
            
            QFrame[class="card-hover"]:hover {{
                background-color: {colors['BG_HOVER']};
                border-color: {colors['ACCENT_PRIMARY']};
            }}
            
            /* === SIDEBAR === */
            QFrame#sidebar {{
                background-color: {colors['BG_SECONDARY']};
                border-right: 1px solid {colors['BORDER']};
            }}
            
            QPushButton[class="nav-button"] {{
                text-align: left;
                padding: {Theme.SPACE_MD}px {Theme.SPACE_LG}px;
                border: none;
                background-color: transparent;
                color: {colors['TEXT_SECONDARY']};
                font-weight: 500;
                font-size: {Theme.FONT_SIZE_BASE}px;
                border-radius: {Theme.RADIUS_MD}px;
                margin: 2px {Theme.SPACE_MD}px;
            }}
            
            QPushButton[class="nav-button"]:hover {{
                background-color: {colors['BG_HOVER']};
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QPushButton[class="nav-button"]:checked {{
                background-color: {colors['ACCENT_PRIMARY']};
                color: white;
            }}
            
            /* === BUTTONS === */
            QPushButton[class="btn-primary"] {{
                background-color: {colors['ACCENT_PRIMARY']};
                color: white;
                border: none;
                padding: {Theme.SPACE_SM}px {Theme.SPACE_LG}px;
                border-radius: {Theme.RADIUS_MD}px;
                font-weight: 600;
                font-size: {Theme.FONT_SIZE_BASE}px;
            }}
            
            QPushButton[class="btn-primary"]:hover {{
                background-color: {colors['ACCENT_SECONDARY']};
            }}
            
            QPushButton[class="btn-primary"]:pressed {{
                background-color: #5558E3;
            }}
            
            QPushButton[class="btn-secondary"] {{
                background-color: {colors['BG_CARD']};
                color: {colors['TEXT_PRIMARY']};
                border: 1px solid {colors['BORDER']};
                padding: {Theme.SPACE_SM}px {Theme.SPACE_LG}px;
                border-radius: {Theme.RADIUS_MD}px;
                font-weight: 500;
            }}
            
            QPushButton[class="btn-secondary"]:hover {{
                background-color: {colors['BG_HOVER']};
                border-color: {colors['ACCENT_PRIMARY']};
            }}
            
            QPushButton[class="btn-danger"] {{
                background-color: {colors['DANGER']};
                color: white;
                border: none;
                padding: {Theme.SPACE_SM}px {Theme.SPACE_LG}px;
                border-radius: {Theme.RADIUS_MD}px;
                font-weight: 600;
            }}
            
            QPushButton[class="btn-danger"]:hover {{
                background-color: #DC2626;
            }}
            
            QPushButton[class="btn-success"] {{
                background-color: {colors['SUCCESS']};
                color: white;
                border: none;
                padding: {Theme.SPACE_SM}px {Theme.SPACE_LG}px;
                border-radius: {Theme.RADIUS_MD}px;
                font-weight: 600;
            }}
            
            QPushButton[class="btn-icon"] {{
                background-color: transparent;
                border: none;
                padding: {Theme.SPACE_SM}px;
                border-radius: {Theme.RADIUS_MD}px;
                color: {colors['TEXT_SECONDARY']};
            }}
            
            QPushButton[class="btn-icon"]:hover {{
                background-color: {colors['BG_HOVER']};
                color: {colors['TEXT_PRIMARY']};
            }}
            
            /* === INPUTS === */
            QLineEdit {{
                background-color: {colors['BG_CARD']};
                border: 1px solid {colors['BORDER']};
                color: {colors['TEXT_PRIMARY']};
                padding: {Theme.SPACE_SM}px {Theme.SPACE_MD}px;
                border-radius: {Theme.RADIUS_MD}px;
                font-size: {Theme.FONT_SIZE_BASE}px;
            }}
            
            QLineEdit:focus {{
                border: 2px solid {colors['ACCENT_PRIMARY']};
                padding: 7px 15px;
            }}
            
            QLineEdit::placeholder {{
                color: {colors['TEXT_MUTED']};
            }}
            
            /* === TABLES === */
            QTableWidget {{
                background-color: {colors['BG_CARD']};
                border: 1px solid {colors['BORDER']};
                border-radius: {Theme.RADIUS_LG}px;
                gridline-color: {colors['BORDER']};
                selection-background-color: {colors['ACCENT_PRIMARY']};
                selection-color: white;
                outline: none;
            }}
            
            QTableWidget::item {{
                padding: {Theme.SPACE_MD}px;
                border-bottom: 1px solid {colors['DIVIDER']};
            }}
            
            QTableWidget::item:hover {{
                background-color: {colors['BG_HOVER']};
            }}
            
            QHeaderView::section {{
                background-color: {colors['BG_CARD']};
                color: {colors['TEXT_SECONDARY']};
                padding: {Theme.SPACE_MD}px;
                border: none;
                border-bottom: 2px solid {colors['BORDER']};
                font-weight: 600;
                font-size: {Theme.FONT_SIZE_SM}px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            
            QTableCornerButton::section {{
                background-color: {colors['BG_CARD']};
                border: none;
            }}
            
            /* === SCROLLBARS === */
            QScrollBar:vertical {{
                border: none;
                background: transparent;
                width: 8px;
                margin: 0px;
            }}
            
            QScrollBar::handle:vertical {{
                background: {colors['BORDER']};
                min-height: 20px;
                border-radius: 4px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background: {colors['ACCENT_PRIMARY']}88;
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            
            QScrollBar:horizontal {{
                border: none;
                background: transparent;
                height: 8px;
                margin: 0px;
            }}
            
            QScrollBar::handle:horizontal {{
                background: {colors['BORDER']};
                min-width: 20px;
                border-radius: 4px;
            }}
            
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
            
            /* === TOOLTIPS === */
            QToolTip {{
                background-color: {colors['BG_CARD']};
                color: {colors['TEXT_PRIMARY']};
                border: 1px solid {colors['BORDER']};
                border-radius: {Theme.RADIUS_MD}px;
                padding: {Theme.SPACE_SM}px {Theme.SPACE_MD}px;
            }}
            
            /* === SCROLL AREA === */
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            
            /* === GROUP BOX === */
            QGroupBox {{
                background-color: {colors['BG_CARD']};
                border: 1px solid {colors['BORDER']};
                border-radius: {Theme.RADIUS_LG}px;
                margin-top: {Theme.SPACE_LG}px;
                padding: {Theme.SPACE_LG}px;
                font-weight: 600;
                color: {colors['TEXT_PRIMARY']};
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: {Theme.SPACE_MD}px;
                padding: 0 {Theme.SPACE_SM}px;
            }}
        """
        
        app.setStyleSheet(qss)
    
    @staticmethod
    def get_status_color(status):
        """Get color for status."""
        colors = Theme.get_colors()
        status_map = {
            'online': colors['SUCCESS'],
            'offline': colors['TEXT_MUTED'],
            'blocked': colors['DANGER'],
            'warning': colors['WARNING'],
        }
        return status_map.get(status.lower(), colors['TEXT_SECONDARY'])
