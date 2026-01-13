"""
Database models for the application.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from trend_stock.database.db import db

# Use db.Model for Flask-SQLAlchemy
# Base is set in db.py for Alembic compatibility


class User(db.Model):
    """User model for authentication."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    api_key = Column(String(64), unique=True, nullable=True, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    analyses = relationship('Analysis', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'


class Analysis(db.Model):
    """Analysis model for storing analysis requests and results."""
    __tablename__ = 'analyses'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    symbol = Column(String(20), nullable=False, index=True)
    period = Column(String(10), nullable=False)
    status = Column(String(20), default='pending', index=True)  # pending, running, completed, failed
    job_id = Column(String(100), nullable=True, index=True)  # Celery task ID
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    results = relationship('AnalysisResult', backref='analysis', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Analysis {self.symbol} {self.period} - {self.status}>'


class AnalysisResult(db.Model):
    """Analysis result model for storing strategy results."""
    __tablename__ = 'analysis_results'
    
    id = Column(Integer, primary_key=True)
    analysis_id = Column(Integer, ForeignKey('analyses.id'), nullable=False, index=True)
    strategy_name = Column(String(50), nullable=False, index=True)
    
    # Performance metrics
    total_return = Column(Float, nullable=True)
    excess_return = Column(Float, nullable=True)
    sharpe_ratio = Column(Float, nullable=True)
    max_drawdown = Column(Float, nullable=True)
    volatility = Column(Float, nullable=True)
    num_trades = Column(Integer, nullable=True)
    win_rate = Column(Float, nullable=True)
    
    # Additional metrics as JSON
    additional_metrics = Column(JSON, nullable=True)
    
    # Trade history as JSON
    trade_history = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AnalysisResult {self.strategy_name} - {self.analysis_id}>'


class Job(db.Model):
    """Job model for tracking background tasks."""
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(String(100), unique=True, nullable=False, index=True)  # Celery task ID
    job_type = Column(String(50), nullable=False, index=True)
    status = Column(String(20), default='pending', index=True)  # pending, running, completed, failed
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f'<Job {self.job_id} - {self.status}>'
