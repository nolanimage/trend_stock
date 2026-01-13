"""
Database configuration and initialization.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool
from sqlalchemy.ext.declarative import declarative_base
import os

db = SQLAlchemy()

# Create Base for Alembic
Base = declarative_base()


def init_db(app: Flask) -> None:
    """
    Initialize database with Flask app.
    
    Args:
        app: Flask application instance
    """
    database_url = os.getenv(
        'DATABASE_URL',
        f"sqlite:///{os.path.join(os.getcwd(), 'trend_stock.db')}"
    )
    
    # Configure database
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'poolclass': QueuePool,
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
    }
    
    # Initialize SQLAlchemy
    db.init_app(app)
    
    # Create tables
    with app.app_context():
        db.create_all()
        # Set Base metadata for Alembic
        Base.metadata = db.metadata


def get_db_engine():
    """Get database engine for direct queries."""
    database_url = os.getenv(
        'DATABASE_URL',
        f"sqlite:///{os.path.join(os.getcwd(), 'trend_stock.db')}"
    )
    return create_engine(database_url, pool_pre_ping=True)
