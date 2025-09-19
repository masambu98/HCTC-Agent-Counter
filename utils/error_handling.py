"""
Error handling utilities for HCTC Agent Counter
"""
import functools
import sys
import traceback
from typing import Callable, TypeVar, Any, Optional

from utils.logger import get_logger

logger = get_logger('error_handling')

T = TypeVar('T')

def handle_errors(default_return: Optional[Any] = None, log_error: bool = True):
    """
    A decorator to handle exceptions in functions and methods.
    
    Args:
        default_return: The value to return if an exception occurs
        log_error: Whether to log the error
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> T:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if log_error:
                    logger.error(
                        f"Error in {func.__name__}: {str(e)}",
                        exc_info=True,
                        extra={
                            'function': func.__name__,
                            'module': func.__module__,
                            'args': args,
                            'kwargs': kwargs,
                            'exception': str(e),
                            'traceback': traceback.format_exc()
                        }
                    )
                return default_return
        return wrapper
    return decorator

class HCTCError(Exception):
    """Base exception class for HCTC Agent Counter"""
    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

class CounterError(HCTCError):
    """Raised when there's an error with the message counter"""
    pass

class FileOperationError(HCTCError):
    """Raised when there's an error with file operations"""
    pass

class PlatformDetectionError(HCTCError):
    """Raised when there's an error detecting the platform"""
    pass

def error_message(title: str, message: str, details: Optional[str] = None) -> str:
    """Format an error message with optional details"""
    msg = f"{title}: {message}"
    if details:
        msg += f"\n\nDetails: {details}"
    return msg

def log_error(error: Exception, context: Optional[dict] = None) -> None:
    """Log an error with context"""
    extra = {'context': context or {}}
    if hasattr(error, 'details'):
        extra.update(error.details)
    
    logger.error(
        str(error),
        exc_info=error,
        extra=extra
    )
