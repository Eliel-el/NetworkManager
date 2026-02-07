"""
ActionButton Component
Modern button with icon and optional text.
"""
from PyQt5.QtWidgets import QPushButton
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QCursor
from ui.theme import Theme

class ActionButton(QPushButton):
    """Professional action button component."""
    
    BUTTON_STYLES = {
        'primary': 'btn-primary',
        'secondary': 'btn-secondary',
        'danger': 'btn-danger',
        'success': 'btn-success',
        'icon': 'btn-icon',
    }
    
    def __init__(self, text="", icon="", style='primary', parent=None):
        """
        Create an action button.
        
        Args:
            text: Button text
            icon: Button icon (emoji or text)
            style: Button style ('primary', 'secondary', 'danger', 'success', 'icon')
        """
        super().__init__(parent)
        
        # Build button text
        button_text = ""
        if icon:
            button_text += icon
        if text:
            if icon:
                button_text += " "
            button_text += text
        
        self.setText(button_text)
        
        # Apply style
        style_class = self.BUTTON_STYLES.get(style, 'btn-primary')
        self.setProperty("class", style_class)
        
        # Set cursor
        self.setCursor(QCursor(Qt.PointingHandCursor))
        
        # Set minimum size for icon-only buttons
        if not text and icon:
            self.setMinimumSize(QSize(36, 36))
