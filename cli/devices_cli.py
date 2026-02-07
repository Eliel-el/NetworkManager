from utils.helpers import print_header, print_table, CLI_COLORS, clear_screen
from controllers.device_manager import DeviceManager
from controllers.network_scan import NetworkScanner
import time

def show_devices_menu(user):
    manager = DeviceManager()
    scanner = NetworkScanner()
    
    while True:
        # Auto scan on entry? Or manual? Let's do manual refresh option
        devices = manager.get_all_devices()
        if not devices:
             print("Aucun appareil en cache, scan initial...")
             devices = scanner.scan_network()
             manager.update_devices(devices)

        print_header("APPAREILS CONNECTÉS")
        
        # Prepare table
        headers = ["IDX", "IP", "MAC", "HOSTNAME", "STATUS", "BLOCKED"]
        rows = []
        for idx, dev in enumerate(devices):
            # Color status
            status_color = CLI_COLORS.GREEN if dev.status in ["EN LIGNE", "ONLINE"] else CLI_COLORS.WARNING
            blocked_str = f"{CLI_COLORS.FAIL}OUI{CLI_COLORS.ENDC}" if dev.blocked else "NON"
            
            rows.append([
                f"{idx + 1}",
                dev.ip,
                dev.mac,
                dev.hostname,
                f"{status_color}{dev.status}{CLI_COLORS.ENDC}",
                blocked_str
            ])
            
        print_table(headers, rows)
        
        print(f"\n{CLI_COLORS.BOLD}Options :{CLI_COLORS.ENDC}")
        print(" [R] Rafraîchir la liste (Scan)")
        print(" [N] Sélectionner un appareil par numéro")
        print(" [0] Retour au Menu Principal")
        
        choice = input(f"\n{CLI_COLORS.BOLD}Votre choix > {CLI_COLORS.ENDC}").lower()
        
        if choice == '0':
            break
        elif choice == 'r':
            print(f"\n{CLI_COLORS.OKBLUE}Scan réseau en cours... Veuillez patienter.{CLI_COLORS.ENDC}")
            scan_res = scanner.scan_network()
            manager.update_devices(scan_res)
            time.sleep(1)
        elif choice == 'n':
            try:
                idx_sel = int(input("Numéro de l'appareil : ")) - 1
                if 0 <= idx_sel < len(devices):
                    # Show Device Details / Action
                    selected_dev = devices[idx_sel]
                    _show_device_actions(manager, selected_dev)
                else:
                    print(f"{CLI_COLORS.FAIL}Numéro invalide.{CLI_COLORS.ENDC}")
                    time.sleep(1)
            except ValueError:
                print(f"{CLI_COLORS.FAIL}Entrée invalide.{CLI_COLORS.ENDC}")
                time.sleep(1)
        else:
            pass

def _show_device_actions(manager, device):
    """Sub-menu for a specific device."""
    while True:
        clear_screen()
        print(f"{CLI_COLORS.HEADER}--- Gestion : {device.hostname} ({device.ip}) ---{CLI_COLORS.ENDC}\n")
        print(f"MAC : {device.mac}")
        print(f"Statut : {device.status}")
        print(f"Bloqué : {'OUI' if device.blocked else 'NON'}")
        print("-" * 40)
        print("1. Bloquer l'accès Internet")
        print("2. Débloquer l'accès Internet")
        print("0. Retour liste")
        
        c = input(f"\n{CLI_COLORS.BOLD}Action > {CLI_COLORS.ENDC}")
        
        if c == '1':
            manager.block_device(device.mac)
            print(f"{CLI_COLORS.FAIL}Appareil bloqué.{CLI_COLORS.ENDC}")
            device.blocked = True # Optimistic update for UI
            time.sleep(1)
        elif c == '2':
            manager.unblock_device(device.mac)
            print(f"{CLI_COLORS.GREEN}Appareil débloqué.{CLI_COLORS.ENDC}")
            device.blocked = False
            time.sleep(1)
        elif c == '0':
            break
