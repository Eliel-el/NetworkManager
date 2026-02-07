"""
Professional Chart Components
Custom graphical visualizations using QPainter for modern aesthetics.
"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, QRectF, QPointF
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont, QLinearGradient, QPainterPath
import math
from ui.theme import Theme

class PieChartWidget(QWidget):
    """Modern animated pie chart for device distribution."""
    
    def __init__(self, data=None):
        super().__init__()
        self.data = data or {}  # Format: {"Category": Value}
        self.setMinimumSize(300, 300)
        self.colors = [
            "#3b82f6", "#10b981", "#f59e0b", "#ef4444", 
            "#8b5cf6", "#ec4899", "#06b6d4"
        ]
        
    def set_data(self, data):
        self.data = data
        self.update()
        
    def paintEvent(self, event):
        if not self.data:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        total = sum(self.data.values())
        if total == 0:
            return
            
        rect = QRectF(20, 20, self.width() - 150, self.height() - 40)
        start_angle = 90 * 16
        legend_x = self.width() - 120
        legend_y = 40
        
        theme_colors = Theme.get_colors()
        
        for i, (label, value) in enumerate(self.data.items()):
            span_angle = int((value / total) * 360 * 16)
            color = QColor(self.colors[i % len(self.colors)])
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawPie(rect, start_angle, -span_angle)
            
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(QRectF(legend_x, legend_y, 12, 12), 3, 3)
            
            painter.setPen(QPen(QColor(theme_colors['TEXT_SECONDARY'])))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(QPointF(legend_x + 20, legend_y + 10), f"{label}: {value}")
            
            start_angle -= span_angle
            legend_y += 25

class BarChartWidget(QWidget):
    """Modern vertical bar chart for device distribution."""
    
    def __init__(self, data=None):
        super().__init__()
        self.data = data or {}  # Format: {"Label": Value}
        self.setMinimumHeight(250)
        
    def set_data(self, data):
        self.data = data
        self.update()
        
    def paintEvent(self, event):
        if not self.data:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        theme_colors = Theme.get_colors()
        w, h = self.width(), self.height()
        
        margin_b = 40
        margin_t = 20
        margin_lr = 40
        
        chart_h = h - margin_t - margin_b
        chart_w = w - (margin_lr * 2)
        
        max_val = max(self.data.values()) if self.data.values() and max(self.data.values()) > 0 else 10
        item_count = len(self.data)
        bar_gap = 20
        bar_w = (chart_w - (bar_gap * (item_count - 1))) / item_count if item_count > 0 else 50
        
        accent = QColor(theme_colors['ACCENT_PRIMARY'])
        muted_blue = QColor(accent.red(), accent.green(), accent.blue(), 40)
        
        for i, (label, value) in enumerate(self.data.items()):
            bar_h = (value / max_val) * chart_h
            x = margin_lr + i * (bar_w + bar_gap)
            y = h - margin_b - bar_h
            
            # Draw Bar
            rect = QRectF(x, y, bar_w, bar_h)
            painter.setPen(Qt.NoPen)
            # Use accent for the bar, but maybe a gradient or different colors?
            # Model shows mostly blue bars
            painter.setBrush(QBrush(accent))
            painter.drawRoundedRect(rect, 4, 4)
            
            # Draw Label
            painter.setPen(QPen(QColor(theme_colors['TEXT_SECONDARY'])))
            painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(QRectF(x - 10, h - 30, bar_w + 20, 25), Qt.AlignCenter, label)
            
            # Draw Value (optional hover or small text)
            # painter.drawText(QRectF(x, y - 20, bar_w, 20), Qt.AlignCenter, str(value))

class LineChartWidget(QWidget):
    """Professional activity trend line chart with smooth cubic paths."""
    
    def __init__(self, data=None, title="Activité Réseau"):
        super().__init__()
        self.data = data or [0] * 30
        self.title = title
        self.setMinimumHeight(250)
        
    def set_data(self, data):
        self.data = data
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        theme_colors = Theme.get_colors()
        w, h = self.width(), self.height()
        
        margin_l, margin_r = 50, 20
        margin_t, margin_b = 50, 40
        
        chart_w = w - margin_l - margin_r
        chart_h = h - margin_t - margin_b
        
        if not self.data:
            return
            
        max_val = max(self.data) * 1.2 if max(self.data) > 0 else 10
        points = []
        step_x = chart_w / (len(self.data) - 1) if len(self.data) > 1 else chart_w
        
        for i, val in enumerate(self.data):
            x = margin_l + i * step_x
            y = (h - margin_b) - (val / max_val * chart_h)
            points.append(QPointF(x, y))
            
        # Create Smooth Path (Cubic Bezier)
        path = QPainterPath()
        if points:
            path.moveTo(points[0])
            for i in range(len(points) - 1):
                p1 = points[i]
                p2 = points[i+1]
                # Control points for smooth curve
                c1 = QPointF(p1.x() + (p2.x() - p1.x()) / 2, p1.y())
                c2 = QPointF(p1.x() + (p2.x() - p1.x()) / 2, p2.y())
                path.cubicTo(c1, c2, p2)
        
        # Draw Area Gradient
        area_path = QPainterPath(path)
        area_path.lineTo(points[-1].x(), h - margin_b)
        area_path.lineTo(points[0].x(), h - margin_b)
        area_path.closeSubpath()
        
        gradient = QLinearGradient(0, margin_t, 0, h - margin_b)
        accent = QColor(theme_colors['ACCENT_PRIMARY'])
        gradient.setColorAt(0, QColor(accent.red(), accent.green(), accent.blue(), 80))
        gradient.setColorAt(1, QColor(accent.red(), accent.green(), accent.blue(), 0))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawPath(area_path)
        
        # Draw Path Line
        painter.setPen(QPen(QColor(theme_colors['ACCENT_PRIMARY']), 3))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
        
        # Draw Horizontal Grid Lines (Subtle)
        painter.setPen(QPen(QColor(theme_colors['BORDER']), 1, Qt.DashLine))
        for i in range(4):
            grid_y = (h - margin_b) - (i * chart_h / 3)
            painter.drawLine(margin_l, int(grid_y), w - margin_r, int(grid_y))
            
        # Draw Title and Bottom Labels
        painter.setPen(QPen(QColor(theme_colors['TEXT_PRIMARY'])))
        painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
        # Title handled by dashboard layout heading now
        
        # Bottom labels (Time markers)
        painter.setFont(QFont("Segoe UI", 8))
        painter.setPen(QPen(QColor(theme_colors['TEXT_MUTED'])))
        painter.drawText(margin_l, h - 10, "-60 min")
        painter.drawText(w - 70, h - 10, "Maintenant")
