"""
Environment variable configuration management.
Validates and provides type-safe access to environment variables.
"""

import os
from typing import Optional, Any
from pathlib import Path


class EnvConfig:
    """Production-grade environment configuration manager."""
    
    # Application settings
    APP_NAME: str = os.getenv("APP_NAME", "Stock Technical Analysis")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    WEB_PORT: int = int(os.getenv("WEB_PORT", os.getenv("PORT", "8000")))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: str = os.getenv("LOG_DIR", "./logs")
    
    # Directories
    RESULTS_DIR: str = os.getenv("RESULTS_DIR", "./results")
    CACHE_DIR: str = os.getenv("CACHE_DIR", "./cache")
    
    # Performance
    MAX_WORKERS: int = int(os.getenv("MAX_WORKERS", "4"))
    ENABLE_CACHING: bool = os.getenv("ENABLE_CACHING", "true").lower() == "true"
    ENABLE_PARALLEL: bool = os.getenv("ENABLE_PARALLEL", "true").lower() == "true"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", os.urandom(32).hex())
    _allowed_origins_str = os.getenv("ALLOWED_ORIGINS", "*")
    ALLOWED_ORIGINS: list = _allowed_origins_str.split(",") if _allowed_origins_str != "*" else ["*"]
    
    # Rate limiting
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
    
    # API settings
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "300"))  # 5 minutes
    MAX_SYMBOL_LENGTH: int = int(os.getenv("MAX_SYMBOL_LENGTH", "20"))
    
    # Data source
    YFINANCE_TIMEOUT: int = int(os.getenv("YFINANCE_TIMEOUT", "30"))
    YFINANCE_RETRIES: int = int(os.getenv("YFINANCE_RETRIES", "3"))
    
    @classmethod
    def validate(cls) -> dict[str, Any]:
        """
        Validate environment configuration.
        
        Returns:
            Dictionary with validation results
        """
        errors = []
        warnings = []
        
        # Validate port
        if not (1 <= cls.PORT <= 65535):
            errors.append(f"Invalid PORT: {cls.PORT}. Must be between 1 and 65535.")
        
        # Validate directories
        for dir_name, dir_path in [
            ("RESULTS_DIR", cls.RESULTS_DIR),
            ("CACHE_DIR", cls.CACHE_DIR),
            ("LOG_DIR", cls.LOG_DIR),
        ]:
            try:
                Path(dir_path).mkdir(parents=True, exist_ok=True)
            except Exception as e:
                errors.append(f"Cannot create {dir_name} at {dir_path}: {e}")
        
        # Security warnings
        if cls.ENVIRONMENT == "production":
            if cls.DEBUG:
                warnings.append("DEBUG mode is enabled in production!")
            if cls.SECRET_KEY == os.urandom(32).hex():
                warnings.append("Using default SECRET_KEY in production! Set SECRET_KEY environment variable.")
            if "*" in cls.ALLOWED_ORIGINS:
                warnings.append("CORS is open to all origins in production!")
        
        # Validate log level
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if cls.LOG_LEVEL.upper() not in valid_log_levels:
            errors.append(f"Invalid LOG_LEVEL: {cls.LOG_LEVEL}. Must be one of {valid_log_levels}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
        }
    
    @classmethod
    def get_summary(cls) -> dict[str, Any]:
        """Get a summary of current configuration (safe for logging)."""
        return {
            "app_name": cls.APP_NAME,
            "app_version": cls.APP_VERSION,
            "environment": cls.ENVIRONMENT,
            "debug": cls.DEBUG,
            "host": cls.HOST,
            "port": cls.PORT,
            "log_level": cls.LOG_LEVEL,
            "max_workers": cls.MAX_WORKERS,
            "rate_limit_enabled": cls.RATE_LIMIT_ENABLED,
        }


# Create instance
config = EnvConfig()
