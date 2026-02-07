from utils.helpers import clear_screen, print_header, print_table
from config.constants import CLI_COLORS, ROLE_ADMIN
from cli.dashboard_cli import show_dashboard
from cli.devices_cli import show_devices_menu
from cli.router_controls_cli import show_router_controls
from cli.logs_cli import show_logs_menu
from controllers.network_scan import NetworkScanner
from controllers.device_manager import DeviceManager

# Global listener started flag
_dhcp_started = False

def start_background_services():
    global _dhcp_started
    if not _dhcp_started:
        scanner = NetworkScanner()
        manager = DeviceManager()
        
        # Callback to update cache when new device found via DHCP
        def on_device_found(device):
            # We wrap in list because update_devices expects list
            manager.update_devices([device])
            
        scanner.start_dhcp_listener(callback=on_device_found)
        _dhcp_started = True

def main_menu(user):
    # Start passive scanning when user enters menu
    start_background_services()

    while True:
        print_header(f"Menu Principal ({user.username} - {user.role})")
        
        print("1. Tableau de bord")
        print("2. Appareils Connectés")
        
        if user.role == "admin" or user.role == ROLE_ADMIN:
            print("3. Contrôles Routeur (Bloquer/Limiter)")
            print("4. Voir les Journaux (Audit)")
            print("5. Rapports & Exports")
        
        print("0. Quitter")
        
        choice = input(f"\n{CLI_COLORS.BOLD}Sélectionnez une option : {CLI_COLORS.ENDC}")
        
        if choice == "1":
            show_dashboard()
        elif choice == "2":
            show_devices_menu(user)
        elif choice == "3" and (user.role == "admin" or user.role == ROLE_ADMIN):
            show_router_controls(user)
        elif choice == "4" and (user.role == "admin" or user.role == ROLE_ADMIN):
            show_logs_menu()
        elif choice == "5" and (user.role == "admin" or user.role == ROLE_ADMIN):
            from cli.reports_cli import show_reports_menu
            show_reports_menu()
        elif choice == "0":
            print("Au revoir !")
            sys.exit(0)
        else:
            input("Option invalide. Appuyez sur Entrée pour continuer...")
