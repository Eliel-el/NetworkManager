from services.report_service import ReportService
from controllers.device_manager import DeviceManager
from utils.helpers import clear_screen, draw_box
from config.constants import CLI_COLORS
import os

def show_reports_menu():
    manager = DeviceManager()
    service = ReportService(manager)
    
    while True:
        clear_screen()
        print(f"{CLI_COLORS.HEADER}=== GENERATION DE RAPPORTS ==={CLI_COLORS.ENDC}")
        print("1. Exporter en CSV (Excel)")
        print("2. Exporter en HTML (Imprimable)")
        print("0. Retour")
        
        choice = input(f"\n{CLI_COLORS.BOLD}Choix : {CLI_COLORS.ENDC}")
        
        if choice == "0":
            break
            
        if choice in ["1", "2"]:
            ext = "csv" if choice == "1" else "html"
            default_name = f"rapport_reseau.{ext}"
            
            print(f"\nChemin de sortie (par défaut: Bureau/{default_name}) :")
            path = input("> ").strip()
            
            if not path:
                desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
                path = os.path.join(desktop, default_name)
            
            success = False
            msg = ""
            
            if choice == "1":
                success, msg = service.generate_csv(path)
            else:
                success, msg = service.generate_html(path)
                
            if success:
                print(f"\n{CLI_COLORS.OKGREEN}{msg}{CLI_COLORS.ENDC}")
                print(f"Fichier créé : {path}")
            else:
                print(f"\n{CLI_COLORS.FAIL}Erreur : {msg}{CLI_COLORS.ENDC}")
                
            input("\nAppuyez sur Entrée pour continuer...")
