import sqlite3
import os
from models.user import User
from config.settings import ADMIN_DEFAULT_LOGIN, ADMIN_DEFAULT_PASSWORD_HASH
from utils.security import verify_password, hash_password

DB_PATH = "data/users.db"

class AuthController:
    def __init__(self):
        self._init_db()
        self.current_user = None

    def _init_db(self):
        """Initialize database and default admin user if not exists."""
        if not os.path.exists("data"):
            os.makedirs("data")
            
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        ''')
        
        # Check if admin exists
        cursor.execute("SELECT * FROM users WHERE username=?", (ADMIN_DEFAULT_LOGIN,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users VALUES (?, ?, ?)", 
                           (ADMIN_DEFAULT_LOGIN, ADMIN_DEFAULT_PASSWORD_HASH, "admin"))
            # Add default observer
            # Assuming 'user'/'user' -> sha256 of 'user'
            user_hash = "04f8996da763b7a969b1028ee3007569eaf3a635486ddab211d512c85b9df8fb"
            cursor.execute("INSERT INTO users VALUES (?, ?, ?)", 
                           ("user", user_hash, "observer"))
            conn.commit()
            
        conn.close()

    def login(self, username, password):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT password_hash, role FROM users WHERE username=?", (username,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            stored_hash, role = row
            if verify_password(stored_hash, password):
                self.current_user = User(username, stored_hash, role)
                return True
        return False

    def logout(self):
        self.current_user = None

    def get_current_user(self):
        return self.current_user
