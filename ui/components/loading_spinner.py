"""
LoadingSpinner Component
Modern loading indicator.
"""
from PyQt5.QtWidgets import QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QRect
from PyQt5.QtGui import QPainter, QColor, QPen
from ui.theme import Theme

class LoadingSpinner(QWidget):
    """Professional loading spinner component."""
    
    def __init__(self, size=40, message="Chargement...", parent=None):
        """
        Create a loading spinner.
        
        Args:
            size: Spinner size in pixels
            message: Loading message
        """
        super().__init__(parent)
        self.size = size
        self.angle = 0
        self.init_ui(message)
        
        # Animation timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.rotate)
        self.timer.start(50)  # Update every 50ms
    
    def init_ui(self, message):
        """Initialize the UI."""
        colors = Theme.get_colors()
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(Theme.SPACE_MD)
        
        # Spinner canvas
        self.spinner_widget = QWidget()
        self.spinner_widget.setFixedSize(self.size, self.size)
        layout.addWidget(self.spinner_widget, alignment=Qt.AlignCenter)
        
        # Message
        if message:
            msg_label = QLabel(message)
            msg_label.setProperty("class", "text-secondary")
            msg_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(msg_label)
    
    def rotate(self):
        """Rotate the spinner."""
        self.angle = (self.angle + 10) % 360
        self.spinner_widget.update()
    
    def paintEvent(self, event):
        """Paint the spinner."""
        super().paintEvent(event)
        
        painter = QPainter(self.spinner_widget)
        painter.setRenderHint(QPainter.Antialiasing)
        
        colors = Theme.get_colors()
        color = QColor(colors['ACCENT_PRIMARY'])
        
        # Draw spinning arc
        pen = QPen(color, 3, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(pen)
        
        rect = QRect(5, 5, self.size - 10, self.size - 10)
        painter.drawArc(rect, self.angle * 16, 120 * 16)
        
        painter.end()
    
    def stop(self):
        """Stop the spinner animation."""
        self.timer.stop()
