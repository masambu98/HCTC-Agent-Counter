""
Logging utility for HCTC Agent Counter
"""
import logging
import logging.config
import sys
from pathlib import Path
from typing import Optional

from config import LOGGING_CONFIG, LOG_FILE

class HCTCLogger:
    """Custom logger for HCTC Agent Counter"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(HCTCLogger, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        # Configure logging
        logging.config.dictConfig(LOGGING_CONFIG)
        self.logger = logging.getLogger('hctc')
        
        # Create log directory if it doesn't exist
        log_dir = Path(LOG_FILE).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        self._initialized = True
    
    @classmethod
    def get_logger(cls, name: Optional[str] = None) -> logging.Logger:
        """Get a logger instance with the given name"""
        if cls._instance is None:
            cls._instance = HCTCLogger()
        
        if name:
            return logging.getLogger(f'hctc.{name}')
        return cls._instance.logger

def handle_exception(exc_type, exc_value, exc_traceback):
    """Handle uncaught exceptions"""
    if issubclass(exc_type, KeyboardInterrupt):
        # Call the default excepthook for keyboard interrupts
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    logger = HCTCLogger.get_logger('exception')
    logger.critical(
        "Uncaught exception",
        exc_info=(exc_type, exc_value, exc_traceback)
    )

# Set global exception handler
sys.excepthook = handle_exception

# Create a default logger instance
logger = HCTCLogger.get_logger()
