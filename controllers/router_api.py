from config.settings import ROUTER_IP, ROUTER_SSH_PORT, ADMIN_DEFAULT_LOGIN, ADMIN_DEFAULT_PASSWORD_HASH, ROUTER_API_URL
from services.ssh_service import SSHService
from services.api_service import APIService
from utils.logger import setup_logger
import psutil
import time
import datetime

# Store last IO check for speed calculation
_last_io = None
_last_time = None

logger = setup_logger("RouterAPI")

class RouterAPI:
    def __init__(self):
        # In a real scenario, we'd get actual credentials (maybe prompted or stored securely)
        # For now, we use constants/defaults or placeholders. 
        # WARNING: Don't use default hash for SSH password, usually we need plain text or key.
        # Assuming we have a way to get the password.
        self.ssh = SSHService(ROUTER_IP, ADMIN_DEFAULT_LOGIN, "admin_password", port=ROUTER_SSH_PORT)
        self.api = APIService(ROUTER_API_URL)

    def execute_command(self, command):
        """Executes a critical command on the router via SSH."""
        return self.ssh.execute_command(command)

    def reboot_router(self):
        logger.info("Rebooting router...")
        return self.execute_command("reboot")

    def get_router_stats(self):
        """Fetches real system stats using psutil."""
        global _last_io, _last_time
        
        # CPU & RAM
        cpu = f"{psutil.cpu_percent()}%"
        ram = f"{psutil.virtual_memory().percent}%"
        
        # Uptime
        boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
        uptime = str(datetime.datetime.now() - boot_time).split('.')[0] # Remove microseconds

        # Network Traffic Speed Calculation
        current_io = psutil.net_io_counters()
        current_time = time.time()
        
        download_speed = "0 Kbps"
        upload_speed = "0 Kbps"
        
        if _last_io and _last_time:
            delta_time = current_time - _last_time
            if delta_time > 0:
                # Bytes per second
                recv_speed = (current_io.bytes_recv - _last_io.bytes_recv) / delta_time
                sent_speed = (current_io.bytes_sent - _last_io.bytes_sent) / delta_time
                
                # Convert to Mbps or Kbps
                download_speed = f"{recv_speed / 1024 / 1024:.2f} MB/s" if recv_speed > 1024*1024 else f"{recv_speed / 1024:.2f} KB/s"
                upload_speed = f"{sent_speed / 1024 / 1024:.2f} MB/s" if sent_speed > 1024*1024 else f"{sent_speed / 1024:.2f} KB/s"
        
        _last_io = current_io
        _last_time = current_time

        return {
            "cpu": cpu,
            "ram": ram,
            "uptime": uptime,
            "download": download_speed,
            "upload": upload_speed
        }

    def cut_internet_globally(self):
        """Blocks WAN access for all LAN devices."""
        logger.warning("Cutting global internet access!")
        # Example iptables command to drop forwarding to WAN interface (e.g. eth0)
        # Assuming eth0 is WAN and br-lan is LAN
        cmd = "iptables -I FORWARD -o eth0 -j DROP"
        return self.execute_command(cmd)

    def restore_internet_globally(self):
        """Restores WAN access."""
        logger.info("Restoring global internet access.")
        cmd = "iptables -D FORWARD -o eth0 -j DROP"
        return self.execute_command(cmd)
