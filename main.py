import sys
import os
import ctypes
import argparse
from PyQt5.QtWidgets import QApplication
from ui.dashboard import DashboardWindow
from cli.login_cli import main as start_cli_login
from controllers.device_manager import DeviceManager
from controllers.network_scan import NetworkScanner

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def handle_args():
    parser = argparse.ArgumentParser(description="NetworkManager CLI")
    parser.add_argument("command", nargs="?", help="Command to run (scan, devices, block, unblock)")
    parser.add_argument("--mac", help="MAC address for block/unblock")
    parser.add_argument("--gui", action="store_true", help="Launch Graphical User Interface")
    
    args = parser.parse_args()
    
    if args.gui:
        print("Launching GUI...")
        app = QApplication(sys.argv)
        window = DashboardWindow()
        window.show()
        sys.exit(app.exec_())

    if args.command:
        # For direct commands, we still might need auth, but for demo let's allow sysadmin usage
        if args.command == "scan":
            print("Scanning network...")
            scanner = NetworkScanner()
            devices = scanner.scan_network()
            mgr = DeviceManager()
            mgr.update_devices(devices)
            print(f"Found {len(devices)} devices.")
            for d in devices:
                print(f"{d.ip} - {d.mac} - {d.status}")
                
        elif args.command == "devices":
            mgr = DeviceManager()
            for d in mgr.get_all_devices():
                print(f"{d.ip} \t {d.mac} \t {d.hostname} \t {d.status} \t Blocked:{d.blocked}")

        elif args.command == "block":
            if not args.mac:
                print("Error: --mac required for block")
                return
            mgr = DeviceManager()
            mgr.block_device(args.mac, user="CLI_ARG")
            print(f"Blocked {args.mac}")

        elif args.command == "unblock":
            if not args.mac:
                print("Error: --mac required for unblock")
                return
            mgr = DeviceManager()
            mgr.unblock_device(args.mac) # user defaults system/unknown if not added to method signature
            print(f"Unblocked {args.mac}")
            
        sys.exit(0)

def main():
    # Check for admin rights (Windows)
    if not is_admin():
        print("Cette application nécessite des privilèges d'administrateur.")
        print("Veuillez exécuter le terminal en tant qu'administrateur.")
        input("Appuyez sur Entrée pour quitter...")
        sys.exit(1)

    handle_args()
    
    # Default to CLI if no args
    try:
        start_cli_login()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()
