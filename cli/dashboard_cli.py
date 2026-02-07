import time
import sys
import os
from utils.helpers import print_header, clear_screen, CLI_COLORS
from controllers.network_scan import NetworkScanner
from controllers.device_manager import DeviceManager
from controllers.router_api import RouterAPI

def draw_box(title, content_lines, width=60):
    """Draws a box with a title around content lines."""
    print(f"{CLI_COLORS.BOLD}┌─ {title} {'─' * (width - len(title) - 4)}┐{CLI_COLORS.ENDC}")
    for line in content_lines:
        # Strip ANSI codes for length calculation if needed, but for simplicity:
        # We assume the caller handles padding or we just print simply.
        # Formatting with colors makes length calc hard, so we just print with a side border if simple
        # For this version, we'll just print the content indented.
        print(f"│ {line}" + " " * (width - len(line)) + "") 
    print(f"{CLI_COLORS.BOLD}└{'─' * (width - 2)}┘{CLI_COLORS.ENDC}")

def show_dashboard():
    # Initialize controllers
    # scanner = NetworkScanner() # kept for future manual scans if needed
    router = RouterAPI()
    manager = DeviceManager()
    
    try:
        while True:
            # 1. Gather Data (Real-time)
            devices = manager.get_all_devices()
            router_stats = router.get_router_stats()
            
            # Counts
            total_devs = len(devices)
            online_devs = sum(1 for d in devices if d.status in ["EN LIGNE", "ONLINE"])
            blocked_devs = sum(1 for d in devices if d.blocked)
            
            # Extract Stats
            cpu = router_stats.get('cpu', 'N/A')
            ram = router_stats.get('ram', 'N/A')
            uptime = router_stats.get('uptime', 'N/A')
            dl_speed = router_stats.get('download', '0 KB/s')
            ul_speed = router_stats.get('upload', '0 KB/s')

            # 2. Render
            clear_screen()
            print_header("NETWORK MANAGER DASHBOARD")
            print(f"{CLI_COLORS.CYAN}Press Ctrl+C to exit{CLI_COLORS.ENDC}\n")

            # System Status Box
            print(f"{CLI_COLORS.BOLD}╔══ SYSTEM STATUS ══════════════════════════════════════╗{CLI_COLORS.ENDC}")
            print(f"║  CPU Usage  : {cpu:<10}  RAM Usage : {ram:<10}    ║")
            print(f"║  Uptime     : {uptime:<35} ║")
            print(f"║  Internet   : {CLI_COLORS.GREEN}CONNECTED{CLI_COLORS.ENDC}                                  ║")
            print(f"{CLI_COLORS.BOLD}╚═══════════════════════════════════════════════════════╝{CLI_COLORS.ENDC}")
            print("")

            # Network Traffic Box
            print(f"{CLI_COLORS.BOLD}┌── LIVE TRAFFIC ───────────────────────────────────────┐{CLI_COLORS.ENDC}")
            print(f"│  {CLI_COLORS.BLUE}↓ Download{CLI_COLORS.ENDC} : {dl_speed:<15}                       │")
            print(f"│  {CLI_COLORS.GREEN}↑ Upload  {CLI_COLORS.ENDC} : {ul_speed:<15}                       │")
            print(f"{CLI_COLORS.BOLD}└───────────────────────────────────────────────────────┘{CLI_COLORS.ENDC}")
            print("")

            # Devices Summary
            print(f"{CLI_COLORS.BOLD}┌── DEVICES SUMMARY ────────────────────────────────────┐{CLI_COLORS.ENDC}")
            print(f"│  Total Devices : {total_devs:<3}                                  │")
            print(f"│  Online        : {CLI_COLORS.GREEN}{online_devs:<3}{CLI_COLORS.ENDC}                                  │")
            print(f"│  Blocked       : {CLI_COLORS.FAIL}{blocked_devs:<3}{CLI_COLORS.ENDC}                                  │")
            print(f"{CLI_COLORS.BOLD}└───────────────────────────────────────────────────────┘{CLI_COLORS.ENDC}")

            print("\nRefreshing in 2s...")
            time.sleep(2)
            
    except KeyboardInterrupt:
        print(f"\n{CLI_COLORS.WARNING}Stopping Dashboard...{CLI_COLORS.ENDC}")
        time.sleep(1)
        return
