"""
StatCard Component
Modern statistics card with icon, value, and trend indicator.
"""
from PyQt5.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from ui.theme import Theme

class StatCard(QFrame):
    """Professional statistics card component."""
    
    def __init__(self, title, value, icon="📊", trend=None, trend_positive=True, parent=None):
        """
        Create a stat card.
        
        Args:
            title: Card title
            value: Main value to display
            icon: Emoji or icon
            trend: Trend text (e.g., "+12%")
            trend_positive: Whether trend is positive (green) or negative (red)
        """
        super().__init__(parent)
        self.setProperty("class", "card")
        self.init_ui(title, value, icon, trend, trend_positive)
    
    def init_ui(self, title, value, icon, trend, trend_positive):
        """Initialize the UI with model-inspired layout."""
        colors = Theme.get_colors()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Theme.SPACE_MD, Theme.SPACE_MD, Theme.SPACE_MD, Theme.SPACE_MD)
        layout.setSpacing(Theme.SPACE_XS)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            font-size: {Theme.FONT_SIZE_SM}px;
            font-weight: 500;
            color: {colors['TEXT_SECONDARY']};
            margin-bottom: {Theme.SPACE_XS}px;
        """)
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(str(value))
        value_label.setStyleSheet(f"""
            font-size: 24px;
            font-weight: bold;
            color: {colors['TEXT_PRIMARY']};
        """)
        layout.addWidget(value_label)
        
        # Trend / Status Row
        row_layout = QHBoxLayout()
        row_layout.setSpacing(Theme.SPACE_SM)
        
        if trend:
            trend_color = colors['SUCCESS'] if trend_positive else colors['DANGER']
            trend_icon = "+" if trend_positive else "-"
            # Trend Label styled as a pill
            trend_label = QLabel(f"{trend_icon}{trend}")
            trend_label.setStyleSheet(f"""
                color: {trend_color};
                font-size: {Theme.FONT_SIZE_XS}px;
                font-weight: bold;
                padding: 2px 8px;
                background-color: transparent;
            """)
            row_layout.addWidget(trend_label)
        else:
            trend_label = None
            
        row_layout.addStretch()
        layout.addLayout(row_layout)
        
        # Store for updates
        self.value_label = value_label
        self.trend_label = trend_label
    
    def update_value(self, new_value, new_trend=None):
        """Update the card value and trend."""
        self.value_label.setText(str(new_value))
        if new_trend and self.trend_label:
            self.trend_label.setText(new_trend)

    def refresh_theme(self):
        """Refresh the card's theme styles."""
        colors = Theme.get_colors()
        self.value_label.setStyleSheet(f"""
            font-size: 24px;
            font-weight: bold;
            color: {colors['TEXT_PRIMARY']};
        """)
        self.style().unpolish(self)
        self.style().polish(self)
