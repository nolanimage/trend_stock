"""
Input validation utilities for production-grade validation.
"""

import re
from typing import Optional

# Import ValidationError directly to avoid __init__.py chain
import sys
from pathlib import Path
_exceptions_path = Path(__file__).parent / "exceptions.py"
if _exceptions_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("exceptions", str(_exceptions_path))
    exceptions_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exceptions_module)
    ValidationError = exceptions_module.ValidationError
else:
    # Fallback if exceptions module not found
    class ValidationError(Exception):
        def __init__(self, message: str, field: str = None):
            self.message = message
            self.field = field
            super().__init__(self.message)


def validate_symbol(symbol: str, max_length: int = 20) -> str:
    """
    Validate and sanitize stock symbol.
    
    Args:
        symbol: Stock symbol to validate
        max_length: Maximum allowed length
        
    Returns:
        Validated and sanitized symbol
        
    Raises:
        ValidationError: If symbol is invalid
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty", field="symbol")
    
    if not isinstance(symbol, str):
        raise ValidationError("Symbol must be a string", field="symbol")
    
    # Strip whitespace and convert to uppercase
    symbol = symbol.strip().upper()
    
    if len(symbol) > max_length:
        raise ValidationError(
            f"Symbol length exceeds maximum of {max_length} characters",
            field="symbol"
        )
    
    # Allow alphanumeric, dots, hyphens, and colons (for international symbols)
    if not re.match(r'^[A-Z0-9.\-:]+$', symbol):
        raise ValidationError(
            "Symbol contains invalid characters. Only letters, numbers, dots, hyphens, and colons are allowed",
            field="symbol"
        )
    
    return symbol


def validate_period(period: str) -> str:
    """
    Validate time period string.
    
    Args:
        period: Time period (e.g., '1mo', '1y', '2y')
        
    Returns:
        Validated period
        
    Raises:
        ValidationError: If period is invalid
    """
    if not period:
        raise ValidationError("Period cannot be empty", field="period")
    
    valid_periods = ["1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max"]
    
    if period not in valid_periods:
        raise ValidationError(
            f"Invalid period '{period}'. Must be one of: {', '.join(valid_periods)}",
            field="period"
        )
    
    return period


def validate_port(port: Optional[int]) -> int:
    """
    Validate port number.
    
    Args:
        port: Port number to validate
        
    Returns:
        Validated port number
        
    Raises:
        ValidationError: If port is invalid
    """
    if port is None:
        raise ValidationError("Port cannot be None", field="port")
    
    if not isinstance(port, int):
        try:
            port = int(port)
        except (ValueError, TypeError):
            raise ValidationError("Port must be an integer", field="port")
    
    if not (1 <= port <= 65535):
        raise ValidationError(
            "Port must be between 1 and 65535",
            field="port"
        )
    
    return port


def sanitize_string(value: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize string input.
    
    Args:
        value: String to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        value = str(value)
    
    # Remove leading/trailing whitespace
    value = value.strip()
    
    # Remove null bytes
    value = value.replace("\x00", "")
    
    # Check length
    if max_length and len(value) > max_length:
        value = value[:max_length]
    
    return value
