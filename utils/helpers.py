import re
import os
from config.constants import CLI_COLORS

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    clear_screen()
    print(f"{CLI_COLORS.HEADER}{CLI_COLORS.BOLD}=== {title} ==={CLI_COLORS.ENDC}\n")

def draw_box(title, content_lines, width=60):
    """Draws a box with a title around content lines."""
    print(f"{CLI_COLORS.BOLD}┌─ {title} {'─' * (width - len(title) - 4)}┐{CLI_COLORS.ENDC}")
    for line in content_lines:
        print(f"│ {line}" + " " * (width - len(line)) + "") 
    print(f"{CLI_COLORS.BOLD}└{'─' * (width - 2)}┘{CLI_COLORS.ENDC}")

def print_table(headers, rows):
    """
    Box-drawing CLI table printer.
    headers: list of strings
    rows: list of lists of strings
    """
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val)))
    
    # Add padding
    col_widths = [w + 2 for w in col_widths]
    
    # helper for divider
    def print_divider(positions, start="├", mid="┼", end="┤", line="─"):
        row_str = start
        for w in positions:
            row_str += line * w + mid
        # replace last mid with end
        row_str = row_str[:-1] + end
        print(f"{CLI_COLORS.BOLD}{row_str}{CLI_COLORS.ENDC}")

    # Top border
    print_divider(col_widths, start="┌", mid="┬", end="┐", line="─")

    # Header
    header_row = "│"
    for h, w in zip(headers, col_widths):
         header_row += f"{CLI_COLORS.BOLD}{h.center(w)}{CLI_COLORS.ENDC}│"
    print(header_row)

    # Header Separator
    print_divider(col_widths)
    
    # Print Rows
    for row in rows:
        row_str = "│"
        for val, w in zip(row, col_widths):
             row_str += f"{str(val).center(w)}│"
        print(row_str)

    # Bottom border
    print_divider(col_widths, start="└", mid="┴", end="┘", line="─")

def validate_ip(ip):
    pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
    return re.match(pattern, ip) is not None

def format_mac(mac):
    return mac.upper()
