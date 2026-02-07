"""
Error Handler and Utilities
Centralized error handling and graceful degradation for optional dependencies.
"""
from utils.logger import setup_logger
import sys

logger = setup_logger("ErrorHandler")

class OptionalImportError(Exception):
    """Raised when an optional import fails."""
    pass

def safe_import(module_name, package=None, feature_name=None):
    """
    Safely import a module with graceful error handling.
    
    Args:
        module_name: Name of the module to import
        package: Package name (for from X import Y)
        feature_name: Human-readable feature name for error messages
        
    Returns:
        The imported module or None if import fails
        
    Raises:
        OptionalImportError: If import fails and feature is critical
    """
    try:
        if package:
            module = __import__(package, fromlist=[module_name])
            return getattr(module, module_name)
        else:
            return __import__(module_name)
    except ImportError as e:
        feature = feature_name or module_name
        logger.warning(f"Optional module '{module_name}' not available. {feature} will be disabled.")
        logger.debug(f"Import error: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error importing '{module_name}': {e}")
        return None

def check_dependencies():
    """
    Check if all required and optional dependencies are available.
    
    Returns:
        dict: Status of each dependency
    """
    dependencies = {
        'required': {},
        'optional': {}
    }
    
    # Required dependencies
    required = [
        ('PyQt5', 'GUI'),
        ('scapy', 'Network scanning'),
        ('psutil', 'System monitoring'),
        ('paramiko', 'SSH connections'),
    ]
    
    for module, feature in required:
        try:
            __import__(module)
            dependencies['required'][module] = True
        except ImportError:
            dependencies['required'][module] = False
            logger.error(f"CRITICAL: Required module '{module}' not found. {feature} will not work.")
    
    # Optional dependencies
    optional = [
        ('pysnmp', 'SNMP device queries'),
        ('zeroconf', 'mDNS/Bonjour discovery'),
        ('netaddr', 'MAC vendor lookup'),
    ]
    
    for module, feature in optional:
        try:
            __import__(module)
            dependencies['optional'][module] = True
        except ImportError:
            dependencies['optional'][module] = False
            logger.warning(f"Optional module '{module}' not found. {feature} will be limited.")
    
    return dependencies

def get_missing_dependencies():
    """
    Get list of missing dependencies.
    
    Returns:
        dict: Lists of missing required and optional dependencies
    """
    deps = check_dependencies()
    
    missing = {
        'required': [name for name, available in deps['required'].items() if not available],
        'optional': [name for name, available in deps['optional'].items() if not available]
    }
    
    return missing

def print_dependency_status():
    """Print dependency status to console."""
    deps = check_dependencies()
    
    print("\n=== Dependency Status ===")
    print("\nRequired:")
    for name, available in deps['required'].items():
        status = "✓ OK" if available else "✗ MISSING"
        print(f"  {name:20} {status}")
    
    print("\nOptional:")
    for name, available in deps['optional'].items():
        status = "✓ OK" if available else "✗ MISSING"
        print(f"  {name:20} {status}")
    
    missing = get_missing_dependencies()
    if missing['required']:
        print(f"\n⚠️  WARNING: {len(missing['required'])} required dependencies missing!")
        print("   Install with: pip install " + " ".join(missing['required']))
    
    if missing['optional']:
        print(f"\nℹ️  INFO: {len(missing['optional'])} optional dependencies missing.")
        print("   For full features: pip install " + " ".join(missing['optional']))
    
    print()

def handle_exception(exc_type, exc_value, exc_traceback):
    """
    Global exception handler.
    
    Args:
        exc_type: Exception type
        exc_value: Exception value
        exc_traceback: Exception traceback
    """
    if issubclass(exc_type, KeyboardInterrupt):
        # Don't log keyboard interrupts
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))

def install_global_exception_handler():
    """Install global exception handler."""
    sys.excepthook = handle_exception
