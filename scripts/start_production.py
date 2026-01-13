#!/usr/bin/env python3
"""
Production startup script with proper configuration validation and logging.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from trend_stock.utils.logger import setup_logger, logger
from trend_stock.utils.env_config import config, EnvConfig
from web_app import app
from trend_stock.web.production_app import create_production_app


def main():
    """Start the production application."""
    try:
        # Validate configuration
        validation = config.validate()
        if not validation["valid"]:
            print("❌ Configuration validation failed:")
            for error in validation["errors"]:
                print(f"  - {error}")
            sys.exit(1)
        
        if validation["warnings"]:
            print("⚠️  Configuration warnings:")
            for warning in validation["warnings"]:
                print(f"  - {warning}")
        
        # Create production app
        production_app = create_production_app(app)
        
        # Get configuration
        host = config.HOST
        port = config.PORT
        
        logger.info(f"Starting {config.APP_NAME} v{config.APP_VERSION}")
        logger.info(f"Environment: {config.ENVIRONMENT}")
        logger.info(f"Server: http://{host}:{port}")
        logger.info(f"Health check: http://{host}:{port}/health")
        
        # Run application
        production_app.run(
            host=host,
            port=port,
            debug=config.DEBUG,
            threaded=True,
        )
    
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"Failed to start application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
