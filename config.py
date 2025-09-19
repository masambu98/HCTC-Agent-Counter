"""
Configuration and constants for HCTC Agent Counter
"""
import os
from pathlib import Path

# Application information
APP_NAME = "HCTC Agent Counter"
APP_VERSION = "1.0.0"
AUTHOR = "Your Name"
DESCRIPTION = "Track and count messages sent by agents across different platforms"

# File paths
USER_HOME = Path.home()
APP_DATA_DIR = USER_HOME / ".hctc_agent_counter"
LOG_FILE = APP_DATA_DIR / "hctc_agent_counter.log"
COUNTER_FILE = APP_DATA_DIR / "hctc_counter.json"
REPORT_DIR = APP_DATA_DIR / "reports"

# Create necessary directories
os.makedirs(APP_DATA_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# Platform detection patterns
PLATFORM_PATTERNS = {
    'WhatsApp': ['whatsapp'],
    'X': ['twitter', 'x.com', ' / '],
    'Facebook': ['facebook', 'messenger'],
    'Gmail': ['gmail'],
    'Instagram': ['instagram'],
    'LinkedIn': ['linkedin']
}

# UI Constants
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 500
THEME = {
    'primary': '#1a2a6c',
    'secondary': '#b21f1f',
    'accent': '#f46b45',
    'background': '#f5f7fa',
    'text': '#2c3e50',
    'success': '#27ae60',
    'warning': '#f39c12',
    'error': '#e74c3c',
    'border_radius': 8
}

# Logging configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
    },
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': str(LOG_FILE),
            'maxBytes': 5 * 1024 * 1024,  # 5MB
            'backupCount': 5,
            'formatter': 'standard',
            'encoding': 'utf8'
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'standard'
        },
    },
    'loggers': {
        'hctc': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
            'propagate': True
        }
    }
}
