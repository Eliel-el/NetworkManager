from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPainter, QBrush, QColor
from PyQt5.QtCore import Qt

class BarChartWidget(QWidget):
    def __init__(self, data: dict):
        super().__init__()
        self.data = data # {"Label": percentage, ...}
        self.setMinimumHeight(200)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Available width for bars
        padding = 20
        bar_area_width = w - (2 * padding)
        count = len(self.data)
        if count == 0: return
        
        bar_width = (bar_area_width / count) - 10
        max_h = h - 60 # Leave space for labels
        
        painter.setPen(Qt.NoPen)
        
        # Colors (Simulating the primary blue gradient/opacity)
        base_color = QColor("#135bec")
        bg_color = QColor("#135bec")
        bg_color.setAlpha(50) # 20% opacity for background bars

        for i, (label, percent) in enumerate(self.data.items()):
            x = padding + (i * (bar_width + 10))
            
            # Draw empty background bar (full height)
            painter.setBrush(QBrush(bg_color))
            painter.drawRoundedRect(int(x), padding, int(bar_width), int(max_h), 4, 4)
            
            # Draw filled bar (percentage height)
            if percent > 100: percent = 100
            bar_h = (percent / 100) * max_h
            y = padding + (max_h - bar_h)
            
            painter.setBrush(QBrush(base_color))
            painter.drawRoundedRect(int(x), int(y), int(bar_width), int(bar_h), 4, 4)
            
            # Draw Label
            painter.setPen(QColor("#9da6b9"))
            painter.drawText(int(x), h - 15, int(bar_width), 20, Qt.AlignCenter, label)
