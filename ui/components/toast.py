"""
Toast Notification Component
Modern toast notifications for user feedback.
"""
from PyQt5.QtWidgets import QFrame, QLabel, QHBoxLayout, QGraphicsOpacityEffect
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PyQt5.QtGui import QCursor
from ui.theme import Theme

class Toast(QFrame):
    """Modern toast notification component."""
    
    # Toast types
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    
    def __init__(self, message, toast_type=INFO, duration=3000, parent=None):
        """
        Create a toast notification.
        
        Args:
            message: Notification message
            toast_type: Type of toast (success, error, warning, info)
            duration: Display duration in milliseconds
            parent: Parent widget
        """
        super().__init__(parent)
        self.duration = duration
        self.init_ui(message, toast_type)
    
    def init_ui(self, message, toast_type):
        """Initialize the UI."""
        colors = Theme.get_colors()
        
        # Style based on type
        type_styles = {
            self.SUCCESS: {
                'bg': colors['SUCCESS'],
                'icon': '✓'
            },
            self.ERROR: {
                'bg': colors['DANGER'],
                'icon': '✗'
            },
            self.WARNING: {
                'bg': colors['WARNING'],
                'icon': '⚠'
            },
            self.INFO: {
                'bg': colors['INFO'],
                'icon': 'ℹ'
            }
        }
        
        style = type_styles.get(toast_type, type_styles[self.INFO])
        
        # Set frame style
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {style['bg']};
                border-radius: {Theme.RADIUS_MD}px;
                padding: {Theme.SPACE_MD}px {Theme.SPACE_LG}px;
            }}
        """)
        
        # Layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Theme.SPACE_SM)
        
        # Icon
        icon_label = QLabel(style['icon'])
        icon_label.setStyleSheet(f"""
            color: white;
            font-size: {Theme.FONT_SIZE_LG}px;
            font-weight: bold;
        """)
        layout.addWidget(icon_label)
        
        # Message
        msg_label = QLabel(message)
        msg_label.setStyleSheet(f"""
            color: white;
            font-size: {Theme.FONT_SIZE_BASE}px;
            font-weight: 500;
        """)
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label, 1)
        
        # Set fixed width
        self.setFixedWidth(350)
        self.adjustSize()
        
        # Make it float above other widgets
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        
        # Opacity effect for fade animation
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0)
    
    def show_toast(self):
        """Show the toast with animation."""
        # Position at top-right of parent
        if self.parent():
            parent_rect = self.parent().rect()
            x = parent_rect.width() - self.width() - Theme.SPACE_LG
            y = Theme.SPACE_LG
            self.move(x, y)
        
        self.show()
        
        # Fade in animation
        self.fade_in = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_in.setDuration(300)
        self.fade_in.setStartValue(0)
        self.fade_in.setEndValue(1)
        self.fade_in.setEasingCurve(QEasingCurve.OutCubic)
        self.fade_in.start()
        
        # Auto-hide after duration
        QTimer.singleShot(self.duration, self.hide_toast)
    
    def hide_toast(self):
        """Hide the toast with animation."""
        # Fade out animation
        self.fade_out = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_out.setDuration(300)
        self.fade_out.setStartValue(1)
        self.fade_out.setEndValue(0)
        self.fade_out.setEasingCurve(QEasingCurve.InCubic)
        self.fade_out.finished.connect(self.deleteLater)
        self.fade_out.start()


class ToastManager:
    """Manages toast notifications."""
    
    def __init__(self, parent):
        """
        Initialize toast manager.
        
        Args:
            parent: Parent widget for toasts
        """
        self.parent = parent
        self.active_toasts = []
    
    def show(self, message, toast_type=Toast.INFO, duration=3000):
        """
        Show a toast notification.
        
        Args:
            message: Notification message
            toast_type: Type of toast
            duration: Display duration in milliseconds
        """
        toast = Toast(message, toast_type, duration, self.parent)
        
        # Position toasts in stack
        y_offset = Theme.SPACE_LG
        for existing_toast in self.active_toasts:
            if existing_toast and not existing_toast.isHidden():
                y_offset += existing_toast.height() + Theme.SPACE_SM
        
        if self.parent:
            parent_rect = self.parent.rect()
            x = parent_rect.width() - toast.width() - Theme.SPACE_LG
            toast.move(x, y_offset)
        
        self.active_toasts.append(toast)
        toast.show_toast()
        
        # Clean up old toasts
        self.active_toasts = [t for t in self.active_toasts if t and not t.isHidden()]
    
    def success(self, message, duration=3000):
        """Show success toast."""
        self.show(message, Toast.SUCCESS, duration)
    
    def error(self, message, duration=4000):
        """Show error toast."""
        self.show(message, Toast.ERROR, duration)
    
    def warning(self, message, duration=3500):
        """Show warning toast."""
        self.show(message, Toast.WARNING, duration)
    
    def info(self, message, duration=3000):
        """Show info toast."""
        self.show(message, Toast.INFO, duration)
