""
Utility modules for HCTC Agent Counter
"""

from .logger import HCTCLogger, handle_exception, logger
from .error_handling import (
    handle_errors,
    HCTCError,
    CounterError,
    FileOperationError,
    PlatformDetectionError,
    error_message,
    log_error
)

# Set up default logger
logger = HCTCLogger.get_logger()

__all__ = [
    'HCTCLogger',
    'handle_exception',
    'logger',
    'handle_errors',
    'HCTCError',
    'CounterError',
    'FileOperationError',
    'PlatformDetectionError',
    'error_message',
    'log_error'
]
