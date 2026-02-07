import paramiko
from utils.logger import setup_logger

logger = setup_logger("SSHService")

class SSHService:
    def __init__(self, host, user, password, port=22):
        self.host = host
        self.user = user
        self.password = password
        self.port = port
        self.client = None

    def connect(self):
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.client.connect(self.host, port=self.port, username=self.user, password=self.password, timeout=5)
            logger.info(f"Connected to SSH {self.host}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to SSH: {e}")
            self.client = None
            return False

    def execute_command(self, command):
        if not self.client:
            if not self.connect():
                return None
        
        try:
            stdin, stdout, stderr = self.client.exec_command(command)
            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()
            if error:
                logger.warning(f"Command '{command}' stderr: {error}")
            return output
        except Exception as e:
            logger.error(f"Error executing command '{command}': {e}")
            return None

    def close(self):
        if self.client:
            self.client.close()
            logger.info("SSH connection closed")
