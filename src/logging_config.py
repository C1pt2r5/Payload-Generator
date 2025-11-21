"""
Logging Configuration

Configures logging for the payload generator application with rotation and proper formatting.
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime


def setup_logging(log_level=logging.INFO, log_file='payload_generator.log'):
    """
    Set up logging configuration with file rotation and console output.
    
    Args:
        log_level: Logging level (default: INFO)
        log_file: Log file name (default: payload_generator.log)
    """
    
    # Create logs directory if it doesn't exist
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file_path = os.path.join(log_dir, log_file)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear any existing handlers
    root_logger.handlers.clear()
    
    # File handler with rotation (max 10MB, keep 5 files)
    file_handler = logging.handlers.RotatingFileHandler(
        log_file_path,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.WARNING)  # Only warnings and errors to console
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized - Level: {logging.getLevelName(log_level)}")
    logger.info(f"Log file: {log_file_path}")
    
    return logger


def log_application_start():
    """Log application startup information."""
    logger = logging.getLogger(__name__)
    logger.info("=" * 60)
    logger.info("PAYLOAD GENERATOR APPLICATION STARTED")
    logger.info(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Working directory: {os.getcwd()}")
    logger.info("=" * 60)


def log_application_end():
    """Log application shutdown information."""
    logger = logging.getLogger(__name__)
    logger.info("=" * 60)
    logger.info("PAYLOAD GENERATOR APPLICATION TERMINATED")
    logger.info(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)


def log_performance_metrics(operation: str, duration: float, details: str = ""):
    """
    Log performance metrics for operations.
    
    Args:
        operation: Name of the operation
        duration: Duration in seconds
        details: Additional details about the operation
    """
    logger = logging.getLogger('performance')
    
    if duration > 2.0:  # Log slow operations
        logger.warning(f"SLOW OPERATION: {operation} took {duration:.3f}s - {details}")
    else:
        logger.info(f"PERFORMANCE: {operation} completed in {duration:.3f}s - {details}")


def log_user_action(action: str, category: str = "", details: str = ""):
    """
    Log user actions for analytics and debugging.
    
    Args:
        action: Type of action performed
        category: Category involved (if applicable)
        details: Additional details about the action
    """
    logger = logging.getLogger('user_actions')
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    log_message = f"USER ACTION [{timestamp}]: {action}"
    if category:
        log_message += f" - Category: {category}"
    if details:
        log_message += f" - Details: {details}"
    
    logger.info(log_message)


def log_error_with_context(error: Exception, context: str, additional_info: dict = None):
    """
    Log errors with additional context information.
    
    Args:
        error: The exception that occurred
        context: Context where the error occurred
        additional_info: Additional information about the error
    """
    logger = logging.getLogger('errors')
    
    error_msg = f"ERROR in {context}: {type(error).__name__}: {str(error)}"
    
    if additional_info:
        error_msg += f" - Additional info: {additional_info}"
    
    logger.error(error_msg, exc_info=True)


class PayloadGeneratorLogger:
    """Custom logger class for the payload generator application."""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def payload_generated(self, category: str, count: int, intensity: str, duration: float):
        """Log payload generation events."""
        self.logger.info(
            f"Generated {count} {category} payloads (intensity: {intensity}) in {duration:.3f}s"
        )
    
    def ui_interaction(self, component: str, action: str, details: str = ""):
        """Log UI interaction events."""
        message = f"UI: {component} - {action}"
        if details:
            message += f" - {details}"
        self.logger.debug(message)
    
    def validation_error(self, field: str, value: str, reason: str):
        """Log validation errors."""
        self.logger.warning(f"Validation failed for {field}='{value}': {reason}")
    
    def copy_operation(self, payload_index: int, success: bool, method: str = "clipboard"):
        """Log copy operations."""
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"Copy operation {status}: Payload {payload_index} via {method}")