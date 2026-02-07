from utils.logger import setup_logger

logger = setup_logger("QoSService")

class QoSService:
    def __init__(self, router_controller):
        # We need access to the RouterAPI controller to execute commands
        self.router = router_controller

    def limit_bandwidth(self, device_mac, limit_kbps):
        """
        Limits bandwidth for a specific device. 
        Note: The actual command depends on Router OS (e.g., OpenWrt, RouterOS).
        Here we assume a generic Linux 'tc' command or similar wrapper.
        """
        logger.info(f"Applying QoS limit: {limit_kbps}kbps for {device_mac}")
        
        # Example using SSH via the router controller
        # This is pseudo-code for a router command
        command = f"qos-set --mac {device_mac} --limit {limit_kbps}"
        
        result = self.router.execute_command(command)
        if result:
             return True
        return False

    def remove_limit(self, device_mac):
        logger.info(f"Removing QoS limit for {device_mac}")
        command = f"qos-clear --mac {device_mac}"
        result = self.router.execute_command(command)
        return bool(result)
