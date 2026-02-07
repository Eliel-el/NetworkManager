from getpass import getpass
from controllers.auth import AuthController
from utils.helpers import clear_screen, print_header
from config.constants import CLI_COLORS
from cli.menu import main_menu

def main():
    auth = AuthController()
    
    while True:
        print_header("Connexion NetworkManager")
        username = input(f"{CLI_COLORS.BOLD}Nom d'utilisateur : {CLI_COLORS.ENDC}")
        password = getpass(f"{CLI_COLORS.BOLD}Mot de passe : {CLI_COLORS.ENDC}")

        if auth.login(username, password):
            user = auth.get_current_user()
            print(f"\n{CLI_COLORS.GREEN}Connexion réussie ! Bienvenue {user.username}.{CLI_COLORS.ENDC}")
            input("Appuyez sur Entrée pour continuer...")
            main_menu(user)
            break
        else:
            print(f"\n{CLI_COLORS.FAIL}Échec de la connexion. Identifiants invalides.{CLI_COLORS.ENDC}")
            retry = input("Réessayer ? (o/n) : ").lower()
            if retry != 'o':
                print("Au revoir.")
                break
