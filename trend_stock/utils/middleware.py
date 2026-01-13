"""
Production-grade middleware for the Flask application.
Includes error handling, CORS, rate limiting, and request logging.
"""

import time
import functools
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Callable, Optional

from flask import Flask, request, jsonify, g
from werkzeug.exceptions import HTTPException
import sys
from pathlib import Path

# Import modules directly to avoid __init__.py chain
_base_path = Path(__file__).parent

# Import logger
_logger_path = _base_path / "logger.py"
if _logger_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("logger", str(_logger_path))
    logger_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(logger_module)
    logger = logger_module.logger
else:
    import logging
    logger = logging.getLogger(__name__)

# Import exceptions
_exceptions_path = _base_path / "exceptions.py"
if _exceptions_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("exceptions", str(_exceptions_path))
    exceptions_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exceptions_module)
    TrendStockError = exceptions_module.TrendStockError
    RateLimitError = exceptions_module.RateLimitError
else:
    # Fallback
    class TrendStockError(Exception):
        def __init__(self, message: str, error_code: str = "GENERAL_ERROR", status_code: int = 500):
            self.message = message
            self.error_code = error_code
            self.status_code = status_code
            super().__init__(self.message)
    
    class RateLimitError(TrendStockError):
        def __init__(self, message: str = "Rate limit exceeded"):
            super().__init__(message, "RATE_LIMIT_EXCEEDED", 429)

# Import config
_config_path = _base_path / "env_config.py"
if _config_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("env_config", str(_config_path))
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)
    config = config_module.config
else:
    # Fallback
    class Config:
        RATE_LIMIT_ENABLED = True
        RATE_LIMIT_PER_MINUTE = 60
        ALLOWED_ORIGINS = ["*"]
    config = Config()


# Rate limiting storage (in-memory, use Redis in production)
_rate_limit_storage: dict[str, list[datetime]] = defaultdict(list)


def setup_error_handlers(app: Flask) -> None:
    """Set up global error handlers for the Flask app."""
    
    @app.errorhandler(TrendStockError)
    def handle_trend_stock_error(error: TrendStockError):
        """Handle custom application errors."""
        logger.error(
            f"Application error: {error.error_code} - {error.message}",
            extra={"error_code": error.error_code, "status_code": error.status_code}
        )
        return jsonify({
            "error": error.message,
            "error_code": error.error_code,
            "status": "error"
        }), error.status_code
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        """Handle HTTP exceptions."""
        logger.warning(f"HTTP error: {error.code} - {error.description}")
        return jsonify({
            "error": error.description,
            "error_code": f"HTTP_{error.code}",
            "status": "error"
        }), error.code
    
    @app.errorhandler(Exception)
    def handle_generic_error(error: Exception):
        """Handle unexpected errors."""
        logger.exception(f"Unhandled exception: {type(error).__name__}: {str(error)}")
        return jsonify({
            "error": "An unexpected error occurred",
            "error_code": "INTERNAL_ERROR",
            "status": "error"
        }), 500


def setup_cors(app: Flask) -> None:
    """Set up CORS headers."""
    
    @app.after_request
    def after_request(response):
        """Add CORS headers to all responses."""
        origin = request.headers.get("Origin")
        
        if config.ALLOWED_ORIGINS == ["*"]:
            response.headers["Access-Control-Allow-Origin"] = "*"
        elif origin and origin in config.ALLOWED_ORIGINS:
            response.headers["Access-Control-Allow-Origin"] = origin
        
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Max-Age"] = "3600"
        
        return response


def rate_limit(
    requests_per_minute: Optional[int] = None,
    key_func: Optional[Callable] = None
):
    """
    Rate limiting decorator.
    
    Args:
        requests_per_minute: Number of requests allowed per minute
        key_func: Function to generate rate limit key (default: uses IP address)
    """
    if requests_per_minute is None:
        requests_per_minute = config.RATE_LIMIT_PER_MINUTE
    
    def decorator(f: Callable) -> Callable:
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            if not config.RATE_LIMIT_ENABLED:
                return f(*args, **kwargs)
            
            # Get rate limit key
            if key_func:
                key = key_func()
            else:
                key = request.remote_addr or "unknown"
            
            # Clean old entries
            now = datetime.now()
            cutoff = now - timedelta(minutes=1)
            _rate_limit_storage[key] = [
                timestamp for timestamp in _rate_limit_storage[key]
                if timestamp > cutoff
            ]
            
            # Check rate limit
            if len(_rate_limit_storage[key]) >= requests_per_minute:
                logger.warning(f"Rate limit exceeded for {key}")
                raise RateLimitError(
                    f"Rate limit exceeded. Maximum {requests_per_minute} requests per minute."
                )
            
            # Add current request
            _rate_limit_storage[key].append(now)
            
            return f(*args, **kwargs)
        
        return wrapper
    
    return decorator


def request_logging(app: Flask) -> None:
    """Set up request logging middleware."""
    
    @app.before_request
    def before_request():
        """Log incoming requests."""
        g.start_time = time.time()
        logger.info(
            f"Incoming request: {request.method} {request.path}",
            extra={
                "method": request.method,
                "path": request.path,
                "remote_addr": request.remote_addr,
            }
        )
    
    @app.after_request
    def after_request(response):
        """Log response details."""
        duration = time.time() - g.start_time if hasattr(g, "start_time") else 0
        
        logger.info(
            f"Response: {request.method} {request.path} - {response.status_code} ({duration:.3f}s)",
            extra={
                "method": request.method,
                "path": request.path,
                "status_code": response.status_code,
                "duration": duration,
            }
        )
        
        return response


def setup_middleware(app: Flask) -> None:
    """Set up all middleware for the Flask app."""
    setup_error_handlers(app)
    setup_cors(app)
    request_logging(app)
    logger.info("Middleware configured successfully")
