class NetworkStats:
    def __init__(self):
        self.download_speed = 0.0 # Mbps
        self.upload_speed = 0.0 # Mbps
        self.connected_devices_count = 0
        self.router_cpu_usage = 0.0 # Percentage
        self.router_ram_usage = 0.0 # Percentage
        self.active_subnets = []

    def update(self, download, upload, count, cpu, ram):
        self.download_speed = download
        self.upload_speed = upload
        self.connected_devices_count = count
        self.router_cpu_usage = cpu
        self.router_ram_usage = ram
