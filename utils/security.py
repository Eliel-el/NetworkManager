import hashlib
import hmac

def hash_password(password):
    """Hashes a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_password, provided_password):
    """Verifies a stored password against one provided by user"""
    # In a real app, use salt. Here we just compare hashes or hash the provided one.
    # Assuming stored_password is the hash
    return stored_password == hash_password(provided_password)

def validate_permissions(user, required_role):
    if required_role == "admin" and user.role != "admin":
        return False
    return True
