from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFrame, QFileDialog, QMessageBox
from PyQt5.QtCore import Qt
from ui.theme import Theme
from services.report_service import ReportService
import os

from ui.components.charts import BarChartWidget

class ReportsWidget(QWidget):
    def __init__(self, device_manager):
        super().__init__()
        self.device_manager = device_manager
        self.report_service = ReportService(device_manager)
        self.init_ui()

    def init_ui(self):
        colors = Theme.get_colors()
        layout = QVBoxLayout()
        layout.setContentsMargins(Theme.SPACE_MD, Theme.SPACE_MD, Theme.SPACE_MD, Theme.SPACE_MD)
        layout.setSpacing(Theme.SPACE_LG)
        
        # Header
        header_layout = QVBoxLayout()
        lbl = QLabel("Rapports & Analyses")
        lbl.setProperty("class", "heading-1")
        header_layout.addWidget(lbl)
        
        desc = QLabel("Visualisez et exportez les données de santé de votre réseau.")
        desc.setProperty("class", "text-secondary")
        header_layout.addWidget(desc)
        layout.addLayout(header_layout)
        
        # === ANALYTICS SECTION ===
        analytics_layout = QHBoxLayout()
        analytics_layout.setSpacing(Theme.SPACE_XL)
        
        # 1. Device Distribution (Pie Chart)
        distribution_frame = QFrame()
        distribution_frame.setProperty("class", "card")
        dist_layout = QVBoxLayout(distribution_frame)
        
        dist_title = QLabel("Distribution des Appareils")
        dist_title.setProperty("class", "heading-3")
        dist_layout.addWidget(dist_title)
        
        self.bar_chart = BarChartWidget()
        self.update_chart_data()
        dist_layout.addWidget(self.bar_chart)
        
        analytics_layout.addWidget(distribution_frame, 3)
        
        # 2. Key Metrics Card
        metrics_frame = QFrame()
        metrics_frame.setProperty("class", "card")
        metrics_layout = QVBoxLayout(metrics_frame)
        
        metrics_title = QLabel("Résumé Métriques")
        metrics_title.setProperty("class", "heading-3")
        metrics_layout.addWidget(metrics_title)
        
        stats = self.device_manager.get_statistics()
        self.add_metric_row(metrics_layout, "Total Détectés", str(stats['total']))
        self.add_metric_row(metrics_layout, "Actuellement Online", str(stats['online']))
        self.add_metric_row(metrics_layout, "Appareils Bloqués", str(stats['blocked']))
        
        metrics_layout.addStretch()
        analytics_layout.addWidget(metrics_frame, 2)
        
        layout.addLayout(analytics_layout)
        
        # === EXPORT SECTION ===
        export_frame = QFrame()
        export_frame.setProperty("class", "card")
        el = QVBoxLayout(export_frame)
        el.setSpacing(Theme.SPACE_LG)
        
        t = QLabel("Actions d'Exportation")
        t.setProperty("class", "heading-3")
        el.addWidget(t)
        
        btn_layout = QHBoxLayout()
        btn_csv = QPushButton("📊 Exporter en CSV")
        btn_csv.setProperty("class", "btn-primary")
        btn_csv.setCursor(Qt.PointingHandCursor)
        btn_csv.clicked.connect(self.export_csv)
        
        btn_html = QPushButton("🌐 Exporter en HTML")
        btn_html.setProperty("class", "btn-success")
        btn_html.setCursor(Qt.PointingHandCursor)
        btn_html.clicked.connect(self.export_html)
        
        btn_layout.addWidget(btn_csv)
        btn_layout.addWidget(btn_html)
        btn_layout.addStretch()
        el.addLayout(btn_layout)
        
        layout.addWidget(export_frame)
        layout.addStretch()
        
        self.setLayout(layout)

    def add_metric_row(self, layout, label, value):
        row = QHBoxLayout()
        l = QLabel(label)
        l.setProperty("class", "text-secondary")
        v = QLabel(value)
        v.setStyleSheet("font-weight: bold; font-size: 16px;")
        row.addWidget(l)
        row.addStretch()
        row.addWidget(v)
        layout.addLayout(row)
        
    def update_chart_data(self):
        """Calculate distribution for pie chart."""
        devices = self.device_manager.get_all_devices()
        dist = {}
        for d in devices:
            dtype = getattr(d, 'detailed_type', d.device_type).capitalize()
            dist[dtype] = dist.get(dtype, 0) + 1
        self.bar_chart.set_data(dist)

    def refresh_theme(self):
        """Refresh theme for reports widget."""
        # Since much of the UI is hard-coded in init_ui, we might need a partial rebuild
        # or just re-polish if we identify components.
        # For now, let's re-run init_ui if possible, or just re-apply styles to known components.
        colors = Theme.get_colors()
        self.style().unpolish(self)
        self.style().polish(self)
        
        # Re-initialize to apply new colors to hardcoded parts
        # (This is a bit heavy but ensures consistency)
        # First, clear the layout
        if self.layout():
            import sip
            sip.delete(self.layout())
        self.init_ui()

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Enregistrer le rapport CSV", os.path.expanduser("~/bureau/rapport_reseau.csv"), "CSV Files (*.csv)")
        if path:
            success, msg = self.report_service.generate_csv(path)
            self.show_message(success, msg)

    def export_html(self):
        path, _ = QFileDialog.getSaveFileName(self, "Enregistrer le rapport HTML", os.path.expanduser("~/bureau/rapport_reseau.html"), "HTML Files (*.html)")
        if path:
            success, msg = self.report_service.generate_html(path)
            self.show_message(success, msg)
            
    def show_message(self, success, msg):
        mbox = QMessageBox(self)
        mbox.setWindowTitle("Export")
        mbox.setText(msg)
        mbox.setIcon(QMessageBox.Information if success else QMessageBox.Critical)
        mbox.exec_()
