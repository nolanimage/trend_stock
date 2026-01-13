"""
Production-ready Flask application wrapper.
Integrates logging, error handling, validation, and monitoring.
"""

from flask import Flask, jsonify
import sys
from pathlib import Path

# Import modules directly to avoid __init__.py chain
_base_path = Path(__file__).parent.parent / "utils"

# Import logger
_logger_path = _base_path / "logger.py"
if _logger_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("logger", str(_logger_path))
    logger_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(logger_module)
    setup_logger = logger_module.setup_logger
    logger = logger_module.setup_logger()
else:
    import logging
    setup_logger = lambda **kwargs: logging.getLogger(__name__)
    logger = logging.getLogger(__name__)

# Import config
_config_path = _base_path / "env_config.py"
if _config_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("env_config", str(_config_path))
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)
    config = config_module.config
    EnvConfig = config_module.EnvConfig
else:
    raise ImportError("Cannot import env_config")

# Import middleware
_middleware_path = _base_path / "middleware.py"
if _middleware_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("middleware", str(_middleware_path))
    middleware_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(middleware_module)
    setup_middleware = middleware_module.setup_middleware
else:
    raise ImportError("Cannot import middleware")

# Import health
_health_path = _base_path / "health.py"
if _health_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("health", str(_health_path))
    health_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(health_module)
    get_system_health = health_module.get_system_health
    get_app_info = health_module.get_app_info
    check_dependencies = health_module.check_dependencies
else:
    raise ImportError("Cannot import health")


def create_production_app(base_app: Flask) -> Flask:
    """
    Enhance a Flask app with production features.
    
    Args:
        base_app: Base Flask application
        
    Returns:
        Enhanced Flask application
    """
    # Validate configuration
    validation = config.validate()
    if not validation["valid"]:
        logger.error(f"Configuration validation failed: {validation['errors']}")
        raise RuntimeError(f"Invalid configuration: {validation['errors']}")
    
    if validation["warnings"]:
        for warning in validation["warnings"]:
            logger.warning(warning)
    
    # Set Flask config
    base_app.config["SECRET_KEY"] = config.SECRET_KEY
    base_app.config["DEBUG"] = config.DEBUG
    
    # Setup middleware
    setup_middleware(base_app)
    
    # Add health check endpoints
    @base_app.route("/health")
    def health():
        """Health check endpoint."""
        return jsonify({
            "status": "healthy",
            "timestamp": get_system_health()["timestamp"],
        })
    
    @base_app.route("/health/detailed")
    def health_detailed():
        """Detailed health check endpoint."""
        return jsonify({
            "app": get_app_info(),
            "system": get_system_health(),
            "dependencies": check_dependencies(),
        })
    
    @base_app.route("/info")
    def info():
        """Application information endpoint."""
        return jsonify(get_app_info())
    
    logger.info("Production app configured", extra=config.get_summary())
    
    return base_app
