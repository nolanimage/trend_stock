"""
Health check and monitoring utilities.
"""

import os
import psutil
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

# Import directly to avoid __init__.py chain
import sys
from pathlib import Path

# Import logger
_logger_path = Path(__file__).parent / "logger.py"
if _logger_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("logger", str(_logger_path))
    logger_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(logger_module)
    logger = logger_module.logger
else:
    import logging
    logger = logging.getLogger(__name__)

# Import config
_config_path = Path(__file__).parent / "env_config.py"
if _config_path.exists():
    import importlib.util
    spec = importlib.util.spec_from_file_location("env_config", str(_config_path))
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)
    config = config_module.config
else:
    # Fallback
    class Config:
        RESULTS_DIR = "./results"
        CACHE_DIR = "./cache"
        LOG_DIR = "./logs"
        ENVIRONMENT = "development"
    config = Config()


def get_system_health() -> Dict[str, Any]:  # type: ignore
    """
    Get system health metrics.
    
    Returns:
        Dictionary with health metrics
    """
    try:
        process = psutil.Process()
        
        # Memory usage
        memory = process.memory_info()
        memory_mb = memory.rss / 1024 / 1024
        
        # CPU usage
        cpu_percent = process.cpu_percent(interval=0.1)
        
        # Disk usage for results and cache directories
        disk_usage = {}
        for dir_name, dir_path in [
            ("results", config.RESULTS_DIR),
            ("cache", config.CACHE_DIR),
            ("logs", config.LOG_DIR),
        ]:
            try:
                path = Path(dir_path)
                if path.exists():
                    stat = psutil.disk_usage(str(path))
                    disk_usage[dir_name] = {
                        "total_gb": round(stat.total / 1024 / 1024 / 1024, 2),
                        "used_gb": round(stat.used / 1024 / 1024 / 1024, 2),
                        "free_gb": round(stat.free / 1024 / 1024 / 1024, 2),
                        "percent": stat.percent,
                    }
            except Exception as e:
                logger.warning(f"Could not get disk usage for {dir_name}: {e}")
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "memory_mb": round(memory_mb, 2),
            "cpu_percent": round(cpu_percent, 2),
            "disk_usage": disk_usage,
            "environment": config.ENVIRONMENT,
        }
    except Exception as e:
        logger.error(f"Error getting system health: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e),
        }


def get_app_info() -> Dict[str, Any]:
    """
    Get application information.
    
    Returns:
        Dictionary with app information
    """
    return {
        "name": config.APP_NAME,
        "version": config.APP_VERSION,
        "environment": config.ENVIRONMENT,
        "debug": config.DEBUG,
        "features": {
            "caching": config.ENABLE_CACHING,
            "parallel_processing": config.ENABLE_PARALLEL,
            "rate_limiting": config.RATE_LIMIT_ENABLED,
        },
    }


def check_dependencies() -> Dict[str, Any]:
    """
    Check if required dependencies are available.
    
    Returns:
        Dictionary with dependency status
    """
    dependencies = {
        "pandas": False,
        "numpy": False,
        "yfinance": False,
        "plotly": False,
        "flask": False,
    }
    
    for dep in dependencies.keys():
        try:
            __import__(dep)
            dependencies[dep] = True
        except ImportError:
            pass
    
    all_available = all(dependencies.values())
    
    return {
        "status": "ok" if all_available else "missing",
        "dependencies": dependencies,
    }
