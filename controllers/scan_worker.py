from PyQt5.QtCore import QThread, pyqtSignal
from controllers.network_scan import NetworkScanner
from utils.logger import setup_logger

logger = setup_logger("ScanWorker")

class ScanWorker(QThread):
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, scanner=None):
        super().__init__()
        self.scanner = scanner if scanner else NetworkScanner()

    def run(self):
        try:
            logger.info("ScanWorker started...")
            devices = self.scanner.scan_network()
            self.finished.emit(devices)
            logger.info(f"ScanWorker finished. Found {len(devices)} devices.")
        except Exception as e:
            logger.error(f"ScanWorker error: {e}")
            self.error.emit(str(e))
