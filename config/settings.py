# Global settings for NetworkManager
import os

# Network Configuration
ROUTER_IP = "192.168.1.1"
ROUTER_API_URL = f"http://{ROUTER_IP}/api"
ROUTER_SSH_PORT = 22

# Authentication
ADMIN_DEFAULT_LOGIN = "admin"
ADMIN_DEFAULT_PASSWORD_HASH = "8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918" # sha256 for 'admin'

# QoS Settings
DEFAULT_QOS_LIMIT_KBPS = 1024  # 1 Mbps
QOS_HIGH_PRIORITY_KBPS = 5120 # 5 Mbps
