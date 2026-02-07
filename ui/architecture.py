from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, 
                             QPushButton, QGraphicsView, QGraphicsScene, QGraphicsItem, 
                             QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsTextItem,
                             QLineEdit, QScrollArea)
from PyQt5.QtCore import Qt, QRectF, QPointF, pyqtSignal, QTimer
from PyQt5.QtGui import QColor, QPen, QBrush, QPainter, QFont, QRadialGradient
import random
from ui.theme import Theme
from config.constants import STATUS_ONLINE, STATUS_OFFLINE

class PacketItem(QGraphicsEllipseItem):
    def __init__(self, start_pos, end_pos, color="#fbbf24"):
        super().__init__(-4, -4, 8, 8)
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.progress = 0.0
        self.setBrush(QBrush(QColor(color)))
        self.setPen(QPen(Qt.NoPen))
        self.setZValue(10)
        self.setPos(start_pos)

    def advance_path(self, step=0.02):
        self.progress += step
        if self.progress >= 1.0:
            return False
        
        # Linear interpolation
        new_x = self.start_pos.x() + (self.end_pos.x() - self.start_pos.x()) * self.progress
        new_y = self.start_pos.y() + (self.end_pos.y() - self.start_pos.y()) * self.progress
        self.setPos(QPointF(new_x, new_y))
        return True

class NetworkNodeItem(QGraphicsItem):
    def __init__(self, x, y, label, node_type, on_click_callback, status="offline"):
        super().__init__()
        self.setPos(x, y)
        self.label = label
        self.node_type = node_type # "router", "switch", "server", "pc", "printer"
        self.on_click_callback = on_click_callback
        self.status = status
        self.setAcceptHoverEvents(True)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemIsMovable)
        
        colors = Theme.get_colors()
        self.accent_color = colors['ACCENT_PRIMARY']
        
    def boundingRect(self):
        return QRectF(-40, -40, 80, 100)

    def paint(self, painter, option, widget):
        painter.setRenderHint(QPainter.Antialiasing)
        is_online = self.status.lower() == STATUS_ONLINE
        main_color = QColor(self.accent_color) if is_online else QColor("#64748b")
        
        # 1. Selection/Hover Glow
        if self.isSelected() or self.isUnderMouse():
            glow = QRadialGradient(0, 0, 45)
            glow.setColorAt(0, QColor(main_color.red(), main_color.green(), main_color.blue(), 40))
            glow.setColorAt(1, Qt.transparent)
            painter.setBrush(QBrush(glow))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(-50, -50, 100, 100)

        # 2. Draw Icon based on type (Packet Tracer Style)
        painter.setPen(QPen(main_color, 2))
        painter.setBrush(QBrush(QColor(15, 23, 42))) # Deeper dark fill

        if self.node_type == "router":
            # Circular Cisco-style Router
            painter.drawEllipse(-25, -25, 50, 50)
            painter.setPen(QPen(main_color, 1.5))
            # Inward/Outward arrows
            painter.drawLine(-12, -12, 12, 12)
            painter.drawLine(-12, 12, 12, -12)
            # Arrow heads
            painter.setBrush(QBrush(main_color))
            # Top-left arrow
            painter.drawPolygon(QPointF(-12, -12), QPointF(-12, -4), QPointF(-4, -12))
            # Bottom-right arrow
            painter.drawPolygon(QPointF(12, 12), QPointF(12, 4), QPointF(4, 12))

        elif self.node_type == "switch":
            # Rectangular Switch
            painter.drawRect(-30, -12, 60, 24)
            painter.setPen(QPen(main_color, 1))
            # Horizontal indicator arrows
            painter.drawLine(-20, -4, 20, -4)
            painter.drawLine(-20, 4, 20, 4)
            # Small arrow heads
            painter.drawLine(16, -7, 20, -4); painter.drawLine(16, -1, 20, -4)
            painter.drawLine(-16, 7, -20, 4); painter.drawLine(-16, 1, -20, 4)

        elif self.node_type == "server":
            # Server Rack Case
            painter.drawRect(-18, -28, 36, 56)
            painter.setPen(QPen(main_color, 1))
            painter.drawLine(-18, -10, 18, -10)
            painter.drawLine(-18, 10, 18, 10)
            # Front details
            painter.setBrush(QBrush(main_color))
            painter.drawRect(-12, -22, 24, 4)
            painter.drawRect(-12, -2, 24, 4)
            painter.drawRect(-12, 18, 24, 4)

        elif self.node_type == "pc":
            # Flat Monitor + Stand
            painter.drawRect(-28, -24, 56, 38) # Screen
            painter.drawRect(-12, 14, 24, 4)   # Base
            painter.drawLine(0, 14, 0, 18)     # Neck
            # Glass effect
            painter.setPen(QPen(main_color, 1))
            painter.drawLine(-22, -18, 22, -18)

        elif self.node_type == "printer":
            # Printer with paper tray
            painter.drawRect(-25, 0, 50, 20)
            painter.drawRect(-15, -12, 30, 12)
            painter.drawLine(-20, 8, 20, 8)

        elif self.node_type == "mobile":
            # Modern Mobile Icon
            painter.drawRoundedRect(-14, -26, 28, 52, 5, 5)
            painter.setBrush(QBrush(main_color))
            painter.drawRect(-11, -20, 22, 40)
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(-2, 21, 4, 4)

        # 3. Status Light (Bottom Right)
        status_color = QColor("#22c55e") if is_online else QColor("#ef4444")
        painter.setBrush(QBrush(status_color))
        painter.setPen(QPen(QColor(15, 23, 42), 1.5)) # Border for status dot
        painter.drawEllipse(18, 18, 12, 12)

        # 4. Label Text
        painter.setPen(QPen(QColor("#e2e8f0")))
        font = QFont("Inter", 9, QFont.Medium)
        painter.setFont(font)
        painter.drawText(QRectF(-60, 45, 120, 20), Qt.AlignCenter, self.label)

    def mousePressEvent(self, event):
        self.on_click_callback(self)
        super().mousePressEvent(event)

class DetailsPanel(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedWidth(260)
        self.setStyleSheet(f"background-color: {Theme.get_colors()['BG_SECONDARY']}; border-left: 1px solid {Theme.get_colors()['BORDER']};")
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(Theme.SPACE_MD, Theme.SPACE_MD, Theme.SPACE_MD, Theme.SPACE_MD)
        self.layout.setSpacing(Theme.SPACE_SM)
        
        # Header
        self.lbl_title = QLabel("Détails de l'élément")
        self.lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        self.layout.addWidget(self.lbl_title)
        
        self.lbl_subtitle = QLabel("Sélectionnez un appareil...")
        self.lbl_subtitle.setStyleSheet("color: #9da6b9; font-size: 14px;")
        self.lbl_subtitle.setWordWrap(True)
        self.layout.addWidget(self.lbl_subtitle)
        
        self.info_container = QWidget()
        self.info_layout = QVBoxLayout(self.info_container)
        self.info_layout.setContentsMargins(0,0,0,0)
        self.layout.addWidget(self.info_container)
        
        self.layout.addStretch()

    def show_device(self, device):
        # Clear previous items safely
        while self.info_layout.count():
            item = self.info_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                sub = item.layout()
                while sub.count():
                    sub_item = sub.takeAt(0)
                    if sub_item.widget():
                        sub_item.widget().deleteLater()
        
        colors = Theme.get_colors()
        
        # Determine Label & Type
        label = getattr(device, 'hostname', 'Appareil Inconnu')
        ip = getattr(device, 'ip', 'N/A')
        mac = getattr(device, 'mac', 'N/A')
        status = getattr(device, 'status', 'Unknown')
        
        # Type Badge
        badge = QLabel("PÉRIPHÉRIQUE")
        badge.setStyleSheet(f"background-color: {colors['ACCENT_PRIMARY']}33; color: {colors['ACCENT_PRIMARY']}; padding: 4px 8px; border-radius: 4px; font-weight: bold;")
        badge.setSizePolicy(0, 0)
        self.info_layout.addWidget(badge)
        
        # Name
        name = QLabel(label)
        name.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        name.setWordWrap(True)
        self.layout.setSpacing(10) # Reduce gap
        self.info_layout.addWidget(name)
        
        # Real Info Fields
        fields = [
            ("Adresse IP", ip),
            ("Adresse MAC", mac),
            ("Status", "En Ligne" if status.lower() == STATUS_ONLINE else "Hors Ligne"),
            ("Fabriquant", "Unknown") 
        ]
        
        for k, v in fields:
            row = QHBoxLayout()
            l_k = QLabel(k)
            l_k.setStyleSheet("color: #9da6b9;")
            l_v = QLabel(v)
            l_v.setStyleSheet("color: white; font-weight: bold;")
            row.addWidget(l_k)
            row.addStretch()
            row.addWidget(l_v)
            self.info_layout.addLayout(row)
            
        # Actions Area
        action_lbl = QLabel("Actions rapides")
        action_lbl.setStyleSheet("color: white; font-weight: bold; margin-top: 20px;")
        self.info_layout.addWidget(action_lbl)
        
        btn_ping = QPushButton("Ping")
        btn_ping.setCursor(Qt.PointingHandCursor)
        btn_ping.setStyleSheet(f"background-color: {colors['BG_PRIMARY']}; color: white; border: 1px solid {colors['BORDER']}; padding: 8px; border-radius: 6px;")
        btn_ping.clicked.connect(lambda: self.ping_device(ip))
        self.info_layout.addWidget(btn_ping)
        
        self.lbl_subtitle.setText(f"Informations pour {label}")

    def ping_device(self, ip):
        from PyQt5.QtWidgets import QMessageBox
        import subprocess
        
        if not ip or ip == "0.0.0.0":
            QMessageBox.warning(self, "Erreur", "Adresse IP invalide.")
            return

        try:
            # Use typical windows ping
            # -n 1 for single ping to be fast
            cmd = ["ping", "-n", "1", ip]
            
            # Show "Pinging..." ? For now just block UI briefly or run
            # Ideally async, but for MVP synchronous is simpler
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=3)
            
            if result.returncode == 0:
                QMessageBox.information(self, "Ping Succès", f"L'appareil {ip} répond.\n\n{result.stdout}")
            else:
                QMessageBox.critical(self, "Echec Ping", f"L'appareil {ip} est inaccessible.")
                
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))

class TopologyCanvas(QGraphicsView):
    def __init__(self, details_panel, device_manager, mode="HOME_ROUTER"):
        super().__init__()
        self.details_panel = details_panel
        self.device_manager = device_manager
        self.mode = mode
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(-500, -500, 1000, 1000)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setStyleSheet("background-color: #0f172a; border: none;") 
        self.scene.setBackgroundBrush(QBrush(QColor("#0f172a")))
        
        # UI polish
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        
        self.packets = []
        self.anim_timer = QTimer()
        self.anim_timer.timeout.connect(self.update_animations)
        self.anim_timer.start(30) # ~33 FPS
        
        self.refresh_topology()
        
    def update_animations(self):
        # Move packets
        remaining_packets = []
        for p in self.packets:
            if p.advance_path():
                remaining_packets.append(p)
            else:
                self.scene.removeItem(p)
        self.packets = remaining_packets
        
        # Randomly spawn new packets between nodes
        import random
        if random.random() < 0.05: # ~1.5 packets per second
            self.spawn_random_packet()

    def spawn_random_packet(self):
        nodes = [item for item in self.scene.items() if isinstance(item, NetworkNodeItem)]
        if len(nodes) < 2: return
        
        # Select two connected nodes (simplified: random for now)
        start = random.choice(nodes)
        # Find neighbors (simplified: any other node)
        target = random.choice([n for n in nodes if n != start])
        
        # Only spawn if there's a reason/connection (mocked)
        p = PacketItem(start.pos(), target.pos())
        self.scene.addItem(p)
        self.packets.append(p)

    def refresh_topology(self):
        self.scene.clear()
        self.packets = []
        
        colors = Theme.get_colors()
        devices = self.device_manager.get_all_devices()
        count = len(devices)
        
        # === BACKGROUND DECORATION & MODE LABEL ===
        mode_text = "RÉSEAU LAN (FILAIRE)"
        mode_icon = "🔗"
        mode_desc = "Connexion via câble Ethernet standard."
        
        if self.mode == "PHONE_HOTSPOT":
            mode_text = "POINT D'ACCÈS MOBILE"
            mode_icon = "📱"
            mode_desc = "Partage de connexion via smartphone (Hotspot)."
        elif "WIFI" in self.mode:
            mode_text = "RÉSEAU SANS-FIL (WIFI)"
            mode_icon = "📶"
            mode_desc = "Connexion via routeur ou point d'accès Wi-Fi."
        elif self.mode == "ROUTER_ADMIN":
            mode_text = "ROUTEUR ADMINISTRABLE"
            mode_icon = "🛡️"
            mode_desc = "Accès direct au routeur (SSH activé)."
            
        env_label = QGraphicsTextItem(f"{mode_icon}  ENVIRONNEMENT : {mode_text}")
        env_label.setPos(-480, -460)
        env_label.setDefaultTextColor(QColor(colors['ACCENT_PRIMARY']))
        env_label.setFont(QFont("Inter", 14, QFont.Bold))
        env_label.setOpacity(0.6)
        self.scene.addItem(env_label)
        
        env_sub = QGraphicsTextItem(mode_desc)
        env_sub.setPos(-450, -435)
        env_sub.setDefaultTextColor(QColor(colors['TEXT_SECONDARY']))
        env_sub.setFont(QFont("Inter", 10))
        env_sub.setOpacity(0.5)
        self.scene.addItem(env_sub)

        if count == 0:
            empty_msg = QGraphicsTextItem("Aucun appareil détecté pour le moment.")
            empty_msg.setPos(-150, 0)
            empty_msg.setDefaultTextColor(QColor(colors['TEXT_MUTED']))
            self.scene.addItem(empty_msg)
            return

        # === LAYOUT LOGIC BASED ON MODE ===
        
        if self.mode == "PHONE_HOTSPOT":
            # RADIAL / HUB-SPOKE Layout (AP is central)
            center_pos = QPointF(0, 0)
            ap_node = NetworkNodeItem(center_pos.x(), center_pos.y(), "Émetteur AP", "mobile", self.node_clicked)
            self.scene.addItem(ap_node)
            
            radius = 280
            import math
            angle_step = 2.0 * math.pi / count
            
            # Wireless Pen
            wireless_pen = QPen(QColor(colors['ACCENT_PRIMARY']), 2, Qt.DashLine)
            
            for i, dev in enumerate(devices):
                angle = i * angle_step
                x = center_pos.x() + radius * math.cos(angle)
                y = center_pos.y() + radius * math.sin(angle)
                
                node = self.create_device_node(x, y, dev)
                self.scene.addItem(node)
                
                # Link with dashed line
                line = QGraphicsLineItem(center_pos.x(), center_pos.y(), x, y)
                line.setPen(wireless_pen)
                line.setZValue(-1)
                self.scene.addItem(line)

        elif "WIFI" in self.mode or self.mode == "WIFI_STANDARD":
            # STAR Layout (Router at Top)
            router_pos = QPointF(0, -300)
            router_node = NetworkNodeItem(router_pos.x(), router_pos.y(), "Routeur WiFi", "router", self.node_clicked)
            self.scene.addItem(router_node)
            
            # Devices in a half-circle or arc below
            import math
            start_angle = math.pi * 0.2
            end_angle = math.pi * 0.8
            arc_radius = 400
            
            wireless_pen = QPen(QColor(colors['ACCENT_PRIMARY']), 2, Qt.DashLine)
            
            for i, dev in enumerate(devices):
                factor = i / (count - 1) if count > 1 else 0.5
                angle = start_angle + factor * (end_angle - start_angle)
                x = router_pos.x() + arc_radius * math.cos(angle)
                y = router_pos.y() + arc_radius * math.sin(angle)
                
                # Center horizontally
                x_offset = (i - (count - 1) / 2) * 150
                node = self.create_device_node(x_offset, -50, dev)
                self.scene.addItem(node)
                
                line = QGraphicsLineItem(router_pos.x(), router_pos.y(), x_offset, -50)
                line.setPen(wireless_pen)
                line.setZValue(-1)
                self.scene.addItem(line)

        else:
            # HIERARCHICAL LAN Layout (Router -> Switch -> Devices)
            router_pos = QPointF(0, -350)
            router_node = NetworkNodeItem(router_pos.x(), router_pos.y(), "Passerelle", "router", self.node_clicked)
            self.scene.addItem(router_node)
            
            switch_pos = QPointF(0, -150)
            switch_node = NetworkNodeItem(switch_pos.x(), switch_pos.y(), "Commutateur Core", "switch", self.node_clicked)
            self.scene.addItem(switch_node)
            
            # Wired Link Router -> Switch
            wired_pen = QPen(QColor(colors['ACCENT_PRIMARY']), 3, Qt.SolidLine)
            link_gw = QGraphicsLineItem(router_pos.x(), router_pos.y(), switch_pos.x(), switch_pos.y())
            link_gw.setPen(wired_pen)
            link_gw.setZValue(-1)
            self.scene.addItem(link_gw)
            
            # Devices in Rows below the switch
            cols = 5
            spacing_x = 180
            spacing_y = 150
            
            device_pen = QPen(QColor(colors['BORDER']), 1.5, Qt.SolidLine)
            
            for i, dev in enumerate(devices):
                row = i // cols
                col = i % cols
                
                # Calculate X to center the row
                row_count = min(count - row * cols, cols)
                start_x = -((row_count - 1) * spacing_x) / 2
                
                x = start_x + col * spacing_x
                y = 100 + row * spacing_y
                
                node = self.create_device_node(x, y, dev)
                self.scene.addItem(node)
                
                # Link Device -> Switch
                line = QGraphicsLineItem(switch_pos.x(), switch_pos.y(), x, y)
                line.setPen(device_pen)
                line.setZValue(-1)
                self.scene.addItem(line)

    def create_device_node(self, x, y, dev):
        """Helper to create a node from device data."""
        label = dev.hostname if dev.hostname and dev.hostname != "Inconnu" else dev.ip
        name_lower = label.lower()
        
        # Determine Node Type
        dtype = "pc"
        if "phone" in name_lower or "iphone" in name_lower or "android" in name_lower: dtype = "mobile"
        elif "server" in name_lower or "nas" in name_lower or "srv" in name_lower: dtype = "server"
        elif "printer" in name_lower: dtype = "printer"
        elif "router" in name_lower: dtype = "router"
        elif "switch" in name_lower: dtype = "switch"
        
        node = NetworkNodeItem(x, y, label, dtype, self.node_clicked, status=dev.status)
        node.device_data = dev
        return node
            
    def node_clicked(self, node):
        if hasattr(node, 'device_data'):
            self.details_panel.show_device(node.device_data)
        else:
            # Show Generic Switch/Router Info (Optional)
            self.details_panel.lbl_title.setText(node.label)
            self.details_panel.lbl_subtitle.setText(f"Équipement d'infrastructure réseau ({node.node_type}).")

class ArchitectureWidget(QWidget):
    def __init__(self, device_manager, mode="HOME_ROUTER"):
        super().__init__()
        self.device_manager = device_manager
        self.mode = mode
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 1. Header & Toolbar Area
        header = QFrame()
        header.setStyleSheet(f"border-bottom: 1px solid {Theme.get_colors()['BORDER']};")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 20, 20, 20)
        
        title_box = QVBoxLayout()
        t = QLabel("Visualisation de l'architecture")
        t.setProperty("role", "heading")
        sub = QLabel("Cartographie interactive du réseau local.")
        sub.setProperty("role", "subheading")
        title_box.addWidget(t)
        title_box.addWidget(sub)
        
        h_layout.addLayout(title_box)
        h_layout.addStretch()
        
        # Refresh Button
        btn_refresh = QPushButton("Rafraîchir")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.refresh_view)
        # Apply strict style manually since "Primary" might not be reliable here without QApp style reload
        btn_refresh.setStyleSheet(f"background-color: {Theme.get_colors()['ACCENT_PRIMARY']}; color: white; padding: 6px 12px; border-radius: 4px;")
        h_layout.addWidget(btn_refresh)
        
        # Search
        search = QLineEdit()
        search.setPlaceholderText("Rechercher par nom ou IP...")
        search.setFixedWidth(300)
        h_layout.addWidget(search)
        
        layout.addWidget(header)
        
        # 2. Split View (Canvas | Panel)
        split = QHBoxLayout()
        split.setSpacing(0)
        
        self.details = DetailsPanel()
        self.canvas = TopologyCanvas(self.details, self.device_manager, mode=self.mode)
        
        split.addWidget(self.canvas, 1) # Expand
        split.addWidget(self.details)
        
        layout.addLayout(split)

    def refresh_theme(self):
        """Refresh theme for architecture view."""
        self.style().unpolish(self)
        self.style().polish(self)
        
        # Update canvas specifically if needed or just refresh view
        self.canvas.setStyleSheet(f"background-color: {Theme.get_colors()['BG_PRIMARY']}; border: none;")
        self.canvas.scene.setBackgroundBrush(QBrush(QColor(Theme.get_colors()['BG_PRIMARY'])))
        
        self.refresh_view()

    def refresh_view(self):
        self.canvas.refresh_topology()
