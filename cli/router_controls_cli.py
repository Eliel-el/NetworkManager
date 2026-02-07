from utils.helpers import print_header, CLI_COLORS, draw_box, clear_screen
from controllers.router_api import RouterAPI
from controllers.device_manager import DeviceManager
import time

def show_router_controls(user):
    router = RouterAPI()
    device_manager = DeviceManager()
    
    while True:
        clear_screen()
        # Header style handled manually or via draw_box
        
        menu_items = [
            " [1] Redémarrer le Routeur",
            " [2] Exécuter une Commande Shell",
            " [3] Bloquer un Appareil (par MAC)",
            " [4] Débloquer un Appareil (par MAC)",
            " ",
            f" {CLI_COLORS.FAIL}[5] COUPER INTERNET (GLOBAL){CLI_COLORS.ENDC}",
            f" {CLI_COLORS.OKBLUE}[6] RÉTABLIR INTERNET (GLOBAL){CLI_COLORS.ENDC}",
            " ",
            " [0] Retour au Menu Principal"
        ]
        
        draw_box("CONTRÔLES DU ROUTEUR", menu_items, width=54)
        
        choice = input(f"\n{CLI_COLORS.BOLD}Votre choix > {CLI_COLORS.ENDC}")
        
        if choice == '1':
            print(f"\n{CLI_COLORS.WARNING}ATTENTION : Cela va redémarrer le routeur physique.{CLI_COLORS.ENDC}")
            conf = input("Confirmer ? (OUI/non) : ")
            if conf == "OUI":
                print("Envoi de la commande de redémarrage...")
                router.reboot_router()
                time.sleep(2)
        elif choice == '2':
            cmd = input(f"\n{CLI_COLORS.BOLD}Commande Shell > {CLI_COLORS.ENDC}")
            print("Exécution...")
            res = router.execute_command(cmd)
            print("-" * 40)
            print(res)
            print("-" * 40)
            input("Appuyez sur Entrée pour continuer...")
        elif choice == '3':
            mac = input("Adresse MAC à bloquer : ")
            device_manager.block_device(mac)
            print(f"{CLI_COLORS.FAIL}Appareil {mac} bloqué.{CLI_COLORS.ENDC}")
            time.sleep(1.5)
        elif choice == '4':
            mac = input("Adresse MAC à débloquer : ")
            device_manager.unblock_device(mac)
            print(f"{CLI_COLORS.GREEN}Appareil {mac} débloqué.{CLI_COLORS.ENDC}")
            time.sleep(1.5)
        elif choice == '5':
            print(f"\n{CLI_COLORS.FAIL}{CLI_COLORS.BOLD}!!! ATTENTION !!!{CLI_COLORS.ENDC}")
            print("Vous allez couper l'accès Internet pour TOUS les appareils.")
            confirm = input("Êtes-vous ABSOLUMENT sûr ? (tapez 'COUPER') : ")
            if confirm == "COUPER":
                router.cut_internet_globally()
                print("Internet coupé.")
                time.sleep(2)
        elif choice == '6':
            router.restore_internet_globally()
            print(f"{CLI_COLORS.GREEN}Internet rétabli pour tout le monde.{CLI_COLORS.ENDC}")
            time.sleep(2)
        elif choice == '0':
            break
