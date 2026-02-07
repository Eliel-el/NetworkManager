"""
Network Monitor Service
Uses psutil to track real-time network throughput and statistics.
"""
import psutil
import time
from collections import deque
from utils.logger import setup_logger

logger = setup_logger("NetworkMonitor")

class NetworkMonitor:
    """Real-time network throughput monitor."""
    
    def __init__(self, interval=1.0, history_size=30):
        self.interval = interval
        self.history_size = history_size
        self.history = deque([0.0] * history_size, maxlen=history_size)
        
        # Initial counters
        self.last_io = psutil.net_io_counters()
        self.last_time = time.time()
        
    def get_throughput(self):
        """
        Calculate current throughput in Mbps.
        
        Returns:
            float: Combined throughput (upload + download) in Mbps
        """
        try:
            current_io = psutil.net_io_counters()
            current_time = time.time()
            
            elapsed = current_time - self.last_time
            if elapsed <= 0:
                return self.history[-1]
                
            # Bytes transferred
            bytes_sent = current_io.bytes_sent - self.last_io.bytes_sent
            bytes_recv = current_io.bytes_recv - self.last_io.bytes_recv
            
            # Convert to bits then Mbps (1 byte = 8 bits, 1 Mbps = 10^6 bps)
            # Actually, standard is often 1024*1024, but let's stick to decimal for simplified display
            total_mbps = ((bytes_sent + bytes_recv) * 8) / (elapsed * 1000000)
            
            # Update history
            self.history.append(total_mbps)
            
            # Save for next call
            self.last_io = current_io
            self.last_time = current_time
            
            return round(total_mbps, 2)
            
        except Exception as e:
            logger.error(f"Error calculating throughput: {e}")
            return 0.0

    def get_history(self):
        """Get throughput history for charts."""
        return list(self.history)
