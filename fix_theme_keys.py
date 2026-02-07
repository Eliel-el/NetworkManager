"""
Script to fix old theme color keys to new ones.
Run this once to update all files.
"""
import os
import re

# Mapping of old keys to new keys
COLOR_MAPPINGS = {
    "'BG_MAIN'": "'BG_PRIMARY'",
    "'BG_SIDE'": "'BG_SECONDARY'",
    "'TEXT_WHITE'": "'TEXT_PRIMARY'",
    "'TEXT_GRAY'": "'TEXT_SECONDARY'",
    "'PRIMARY'": "'ACCENT_PRIMARY'",
    '"BG_MAIN"': '"BG_PRIMARY"',
    '"BG_SIDE"': '"BG_SECONDARY"',
    '"TEXT_WHITE"': '"TEXT_PRIMARY"',
    '"TEXT_GRAY"': '"TEXT_SECONDARY"',
    '"PRIMARY"': '"ACCENT_PRIMARY"',
}

def fix_file(filepath):
    """Fix color keys in a single file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        for old, new in COLOR_MAPPINGS.items():
            content = content.replace(old, new)
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✓ Fixed: {filepath}")
            return True
        return False
    except Exception as e:
        print(f"✗ Error in {filepath}: {e}")
        return False

def main():
    """Fix all Python files in ui directory."""
    ui_dir = "ui"
    fixed_count = 0
    
    for root, dirs, files in os.walk(ui_dir):
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                if fix_file(filepath):
                    fixed_count += 1
    
    print(f"\n✓ Fixed {fixed_count} files")

if __name__ == "__main__":
    main()
