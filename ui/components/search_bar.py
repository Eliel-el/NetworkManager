"""
SearchBar Component
Modern search input with icon.
"""
from PyQt5.QtWidgets import QLineEdit, QHBoxLayout, QLabel, QWidget
from PyQt5.QtCore import Qt, pyqtSignal
from ui.theme import Theme

class SearchBar(QWidget):
    """Professional search bar component."""
    
    textChanged = pyqtSignal(str)
    
    def __init__(self, placeholder="Rechercher...", parent=None):
        """
        Create a search bar.
        
        Args:
            placeholder: Placeholder text
        """
        super().__init__(parent)
        self.init_ui(placeholder)
    
    def init_ui(self, placeholder):
        """Initialize the UI."""
        colors = Theme.get_colors()
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Container frame
        container = QWidget()
        container.setStyleSheet(f"""
            background-color: {colors['BG_CARD']};
            border: 1px solid {colors['BORDER']};
            border-radius: {Theme.RADIUS_MD}px;
        """)
        
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(Theme.SPACE_MD, Theme.SPACE_SM, Theme.SPACE_MD, Theme.SPACE_SM)
        container_layout.setSpacing(Theme.SPACE_SM)
        
        # Search icon
        icon = QLabel("🔍")
        icon.setStyleSheet(f"color: {colors['TEXT_MUTED']}; font-size: {Theme.FONT_SIZE_LG}px;")
        container_layout.addWidget(icon)
        
        # Input
        self.input = QLineEdit()
        self.input.setPlaceholderText(placeholder)
        self.input.setStyleSheet(f"""
            border: none;
            background-color: transparent;
            color: {colors['TEXT_PRIMARY']};
            font-size: {Theme.FONT_SIZE_BASE}px;
            padding: 0;
        """)
        self.input.textChanged.connect(self.textChanged.emit)
        container_layout.addWidget(self.input)
        
        layout.addWidget(container)
    
    def text(self):
        """Get current text."""
        return self.input.text()
    
    def clear(self):
        """Clear the search bar."""
        self.input.clear()
