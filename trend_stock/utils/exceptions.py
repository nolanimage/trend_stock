"""
Custom exceptions for the application.
Provides structured error handling with proper error codes and messages.
"""


class TrendStockError(Exception):
    """Base exception for all application errors."""
    
    def __init__(self, message: str, error_code: str = "GENERAL_ERROR", status_code: int = 500):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(TrendStockError):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, field: str = None):
        self.field = field
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            status_code=400
        )


class SymbolNotFoundError(TrendStockError):
    """Raised when a stock symbol cannot be found."""
    
    def __init__(self, symbol: str):
        super().__init__(
            message=f"Symbol '{symbol}' not found or invalid",
            error_code="SYMBOL_NOT_FOUND",
            status_code=404
        )


class DataFetchError(TrendStockError):
    """Raised when data fetching fails."""
    
    def __init__(self, symbol: str, reason: str = "Unknown error"):
        super().__init__(
            message=f"Failed to fetch data for '{symbol}': {reason}",
            error_code="DATA_FETCH_ERROR",
            status_code=503
        )


class AnalysisError(TrendStockError):
    """Raised when analysis fails."""
    
    def __init__(self, message: str, strategy: str = None):
        self.strategy = strategy
        super().__init__(
            message=message,
            error_code="ANALYSIS_ERROR",
            status_code=500
        )


class RateLimitError(TrendStockError):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(
            message=message,
            error_code="RATE_LIMIT_EXCEEDED",
            status_code=429
        )


class ConfigurationError(TrendStockError):
    """Raised when configuration is invalid."""
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            status_code=500
        )
