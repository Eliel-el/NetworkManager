from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPainter, QPainterPath, QPen, QColor, QBrush, QLinearGradient
from PyQt5.QtCore import Qt, QPointF

class NetworkGraphWidget(QWidget):
    def __init__(self, color="#135bec", title="Traffic"):
        super().__init__()
        self.data_points = []
        self.max_points = 60 # 60 points ~ 2 minutes if 2s update
        self.color = QColor(color)
        self.title = title
        self.error_msg = None
        self.setMinimumHeight(120)

    def add_point(self, value):
        self.error_msg = None
        self.data_points.append(value)
        if len(self.data_points) > self.max_points:
            self.data_points.pop(0)
        self.update() # Trigger repaint

    def set_error(self, msg):
        self.error_msg = msg
        self.data_points = [] # Clear data on error? Or keep?
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Draw Background
        # painter.fillRect(0, 0, w, h, QColor(0, 0, 0, 20)) # Optional
        
        # Draw Title
        painter.setPen(QColor(150, 150, 150))
        painter.drawText(10, 20, self.title)

        if self.error_msg:
            painter.setPen(QColor(200, 50, 50))
            painter.drawText(w//2 - 40, h//2, self.error_msg)
            return

        if len(self.data_points) < 2:
            return

        # Calculate Scale
        max_val = max(self.data_points) if self.data_points else 1
        if max_val == 0: max_val = 1
        
        # Create Path
        path = QPainterPath()
        
        x_step = w / (self.max_points - 1)
        
        # Start at first point
        # y = h - (val / max * h)
        # Add padding
        padding_top = 30
        draw_h = h - padding_top
        
        start_y = h - (self.data_points[0] / max_val * draw_h)
        path.moveTo(0, start_y)
        
        for i, val in enumerate(self.data_points):
            x = i * x_step
            y = h - (val / max_val * draw_h)
            path.lineTo(x, y)

        # Draw Gradient Fill
        fill_path = QPainterPath(path)
        fill_path.lineTo(w, h)
        fill_path.lineTo(0, h)
        fill_path.closeSubpath()
        
        grad = QLinearGradient(0, 0, 0, h)
        c_top = QColor(self.color)
        c_top.setAlpha(100)
        c_bottom = QColor(self.color)
        c_bottom.setAlpha(0)
        grad.setColorAt(0, c_top)
        grad.setColorAt(1, c_bottom)
        
        painter.fillPath(fill_path, QBrush(grad))
        
        # Draw Line
        pen = QPen(self.color)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawPath(path)
        
        # Draw Max Value Legend
        painter.setPen(QColor(150, 150, 150))
        painter.drawText(w - 60, 20, f"Max: {max_val:.1f}")
