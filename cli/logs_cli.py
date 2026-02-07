import os
import time
from utils.helpers import print_header, CLI_COLORS, clear_screen, draw_box

LOG_FILE = "data/logs/audit.log"

def show_logs_menu():
    filter_mode = "ALL" # ALL, ALERTS
    
    while True:
        clear_screen()
        # Custom header
        print(f"{CLI_COLORS.HEADER}{CLI_COLORS.BOLD}=== AUDIT & SÉCURITÉ ({filter_mode}) ==={CLI_COLORS.ENDC}\n")
        
        if not os.path.exists(LOG_FILE):
             print(f"{CLI_COLORS.WARNING}Aucun fichier de journal trouvé ({LOG_FILE}).{CLI_COLORS.ENDC}")
        else:
            try:
                with open(LOG_FILE, 'r') as f:
                    lines = f.readlines()
                    
                    # Filtering
                    if filter_mode == "ALERTS":
                        lines = [l for l in lines if "BLOCK" in l or "UNBLOCK" in l or "CUT" in l or "FAIL" in l]
                    
                    # Show last 15 lines
                    display_lines = lines[-15:] if lines else []
                    
                    if not display_lines:
                        print("Create empty log box...")
                        draw_box("DERNIERS ÉVÉNEMENTS", ["(Aucun log à afficher)"], width=70)
                    else:
                        formatted_lines = []
                        for line in display_lines:
                            l = line.strip()
                            # Colorize
                            if "BLOCK" in l or "CUT" in l:
                                formatted_lines.append(f"{CLI_COLORS.FAIL}{l}{CLI_COLORS.ENDC}")
                            elif "UNBLOCK" in l or "RESTORE" in l:
                                formatted_lines.append(f"{CLI_COLORS.GREEN}{l}{CLI_COLORS.ENDC}")
                            elif "WARNING" in l:
                                formatted_lines.append(f"{CLI_COLORS.WARNING}{l}{CLI_COLORS.ENDC}")
                            else:
                                formatted_lines.append(l)
                        
                        draw_box("DERNIERS ÉVÉNEMENTS", formatted_lines, width=70)
                        
            except Exception as e:
                print(f"Erreur de lecture : {e}")

        print(f"\n{CLI_COLORS.BOLD}Options :{CLI_COLORS.ENDC}")
        print(" [A] Afficher TOUS les journaux")
        print(" [F] Filtrer (Alertes/Blocages uniquement)")
        print(" [0] Retour")
        
        choice = input(f"\n{CLI_COLORS.BOLD}Votre choix > {CLI_COLORS.ENDC}").lower()
        
        if choice == '0':
            break
        elif choice == 'a':
            filter_mode = "ALL"
        elif choice == 'f':
            filter_mode = "ALERTS"
        else:
            pass
