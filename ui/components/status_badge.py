"""
StatusBadge Component
Modern status badge with color coding.
"""
from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt
from ui.theme import Theme

class StatusBadge(QLabel):
    """Professional status badge component."""
    
    STATUS_STYLES = {
        'online': {
            'icon': '●',
            'text': 'En ligne',
            'color_key': 'SUCCESS'
        },
        'offline': {
            'icon': '●',
            'text': 'Hors ligne',
            'color_key': 'DANGER'
        },
        'blocked': {
            'icon': '●',
            'text': 'Bloqué',
            'color_key': 'DANGER'
        },
        'warning': {
            'icon': '●',
            'text': 'Inconnu',
            'color_key': 'WARNING'
        },
        'unknown': {
            'icon': '●',
            'text': 'Inconnu',
            'color_key': 'WARNING'
        },
    }
    
    def __init__(self, status='offline', show_icon=True, parent=None):
        super().__init__(parent)
        self.status = status.lower()
        self.show_icon = show_icon
        self.update_status(status)
    
    def update_status(self, status):
        """Update the badge status with model-inspired style."""
        self.status = status.lower()
        colors = Theme.get_colors()
        
        style_info = self.STATUS_STYLES.get(self.status, self.STATUS_STYLES['unknown'])
        
        # Build text
        text = ""
        if self.show_icon:
            # Color the dot specifically? We can use HTML
            text = f"<span style='color: {colors.get(style_info['color_key'])};'>{style_info['icon']}</span> {style_info['text']}"
        else:
            text = style_info['text']
            
        self.setText(text)
        
        # Apply style
        self.setStyleSheet(f"""
            color: {colors['TEXT_PRIMARY']};
            background-color: transparent;
            font-size: 13px;
            font-weight: 500;
        """)
