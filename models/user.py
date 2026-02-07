from utils.security import verify_password, hash_password

class User:
    def __init__(self, username, password_hash, role="observer"):
        self.username = username
        self.password_hash = password_hash
        self.role = role

    def check_password(self, password):
        return verify_password(password, self.password_hash)

    def is_admin(self):
        return self.role == "admin"
