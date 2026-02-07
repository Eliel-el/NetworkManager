import logging
import os

LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

def setup_logger(name="NetworkManager"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Create handlers
    c_handler = logging.StreamHandler()
    f_handler = logging.FileHandler(os.path.join(LOG_DIR, 'activity.log'))
    
    # File Handler
    # Original f_handler was logging to LOG_DIR/activity.log
    # The new instruction seems to want to change the file logging path and name dynamically
    # based on the logger's name, and move it to 'data/logs'.
    if not os.path.exists('data/logs'):
        os.makedirs('data/logs')
    f_handler = logging.FileHandler(f'data/logs/{name.lower()}.log')
    
    c_handler.setLevel(logging.INFO)
    f_handler.setLevel(logging.DEBUG)

    # Create formatters and add it to handlers
    c_format = logging.Formatter('%(name)s - %(levelname)s - %(message)s')
    # Renamed f_format to formatter as per the edit
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    c_handler.setFormatter(c_format)
    # Applied the new formatter to f_handler (which is now fh in the edit snippet)
    f_handler.setFormatter(formatter)

    # Add handlers to the logger
    # The edit removes the 'if not logger.handlers' check and explicitly adds handlers.
    # Assuming 'fh' in the edit refers to f_handler and 'ch' refers to c_handler.
    if not logger.handlers: # Keep the check to prevent duplicate handlers if called multiple times
        logger.addHandler(f_handler) # Corresponds to fh
        logger.addHandler(c_handler) # Corresponds to ch
    
    return logger

def log_audit(user, action, target, details=""):
    """Logs security audit events."""
    audit_logger = logging.getLogger("Audit")
    if not audit_logger.handlers:
        setup_logger("Audit")
    
    msg = f"USER={user} ACTION={action} TARGET={target} DETAILS={details}"
    audit_logger.info(msg)
