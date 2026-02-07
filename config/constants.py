# Constants used throughout the application

# Roles
ROLE_ADMIN = "ADMIN"
ROLE_OBSERVER = "OBSERVER"

# Device Constants
STATUS_ONLINE = "online"
STATUS_OFFLINE = "offline"
STATUS_UNKNOWN = "unknown"

DEVICE_TYPE_PC = "PC"
DEVICE_TYPE_MOBILE = "MOBILE"
DEVICE_TYPE_IOT = "IOT"

# CLI Colors (ANSI)
class CLI_COLORS:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    OKBLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# Messages
MSG_ACCESS_DENIED = "Accès refusé : Permissions insuffisantes."
MSG_INVALID_INPUT = "Entrée invalide, veuillez réessayer."
