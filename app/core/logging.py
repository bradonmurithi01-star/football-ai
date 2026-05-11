import logging
import json
import sys
import traceback
from datetime import datetime
from typing import Dict, Any
import os

class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.default_fields = {
            "service": "football-ai",
            "environment": os.getenv("ENVIRONMENT", "development")
        }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        
        # Base log object
        log_obj = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%fZ"),
            "level": record.levelname,
            "name": record.name,
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "message": record.getMessage(),
        }
        
        # Add default fields
        log_obj.update(self.default_fields)
        
        # Add exception info if present
        if record.exc_info:
            log_obj["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add extra fields from record
        extra_fields = {}
        for key, value in record.__dict__.items():
            if key not in ['name', 'msg', 'args', 'created', 'levelname', 'levelno', 
                          'pathname', 'filename', 'module', 'exc_info', 'exc_text', 
                          'stack_info', 'lineno', 'funcName', 'msecs', 'relativeCreated',
                          'thread', 'threadName', 'process', 'processName', 'message']:
                # Try to serialize the value
                try:
                    json.dumps(value)
                    extra_fields[key] = value
                except (TypeError, ValueError):
                    extra_fields[key] = str(value)
        
        if extra_fields:
            log_obj["extra"] = extra_fields
        
        return json.dumps(log_obj, ensure_ascii=False)

class ContextFilter(logging.Filter):
    """Add context information to log records"""
    
    def __init__(self):
        super().__init__()
        self.context = {}
    
    def set_context(self, **kwargs):
        """Set context variables"""
        self.context.update(kwargs)
    
    def clear_context(self):
        """Clear context"""
        self.context.clear()
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Add context to record"""
        for key, value in self.context.items():
            setattr(record, key, value)
        return True

# Global context filter instance
context_filter = ContextFilter()

def setup_logging(log_level: str = "INFO", json_format: bool = True):
    """
    Configure logging for the application
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_format: Use JSON formatter (True) or plain text (False)
    """
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Set formatter
    if json_format:
        formatter = JSONFormatter()
    else:
        # Plain text formatter for development
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    console_handler.setFormatter(formatter)
    
    # Add filter for context
    console_handler.addFilter(context_filter)
    
    # Add handler to root logger
    root_logger.addHandler(console_handler)
    
    # Configure third-party loggers
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("celery").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    # Log startup
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured with level={log_level}, json_format={json_format}")

class LoggerAdapter(logging.LoggerAdapter):
    """Adapter to add context to log messages"""
    
    def __init__(self, logger, extra=None):
        super().__init__(logger, extra or {})
    
    def process(self, msg, kwargs):
        """Process log message to add context"""
        if self.extra:
            # Add extra fields to kwargs
            kwargs.setdefault('extra', {})
            kwargs['extra'].update(self.extra)
        return msg, kwargs

def get_logger(name: str, **context) -> logging.LoggerAdapter:
    """
    Get a logger with context
    
    Args:
        name: Logger name
        **context: Context key-value pairs to add to all log messages
    
    Returns:
        LoggerAdapter instance
    """
    logger = logging.getLogger(name)
    return LoggerAdapter(logger, context)

def set_log_context(**kwargs):
    """
    Set global log context for all loggers
    
    Args:
        **kwargs: Context key-value pairs
    """
    context_filter.set_context(**kwargs)
    logger = logging.getLogger(__name__)
    logger.debug(f"Log context updated: {kwargs}")

def clear_log_context():
    """Clear global log context"""
    context_filter.clear_context()
    logger = logging.getLogger(__name__)
    logger.debug("Log context cleared")

# Convenience functions for common contexts
def log_with_task(task_id: str):
    """Set context for Celery task"""
    set_log_context(task_id=task_id)

def log_with_match(match_id: int):
    """Set context for match operations"""
    set_log_context(match_id=match_id)

def log_with_request(request_id: str):
    """Set context for HTTP request"""
    set_log_context(request_id=request_id)

# Middleware for FastAPI to add request context
class LoggingMiddleware:
    """FastAPI middleware to add request context to logs"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        
        # Generate request ID
        import uuid
        request_id = str(uuid.uuid4())
        
        # Set context
        set_log_context(request_id=request_id)
        
        # Process request
        try:
            response = await self.app(scope, receive, send)
            return response
        finally:
            # Clear context after request
            clear_log_context()