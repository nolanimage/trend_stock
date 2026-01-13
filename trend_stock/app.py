#!/usr/bin/env python3
"""
Professional-grade Flask web application with database, Celery, and monitoring.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import modules directly to avoid __init__.py issues
import importlib.util

# Import logger
_logger_path = project_root / "src" / "utils" / "logger.py"
if _logger_path.exists():
    spec = importlib.util.spec_from_file_location("logger", str(_logger_path))
    logger_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(logger_module)
    logger = logger_module.setup_logger(enable_file_logging=False)
else:
    import logging
    logger = logging.getLogger(__name__)

# Import config
_config_path = project_root / "src" / "utils" / "env_config.py"
if _config_path.exists():
    spec = importlib.util.spec_from_file_location("env_config", str(_config_path))
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)
    config = config_module.config
else:
    raise ImportError("Cannot import config")

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['DEBUG'] = config.DEBUG

# Initialize database
from trend_stock.database.db import init_db
init_db(app)

# Initialize monitoring
from trend_stock.monitoring.sentry_config import init_sentry
from trend_stock.monitoring.prometheus_config import init_prometheus

init_sentry(app)
metrics = init_prometheus(app)

# Setup middleware
from trend_stock.utils.middleware import setup_middleware
setup_middleware(app)

# Register API v1
from trend_stock.api.v1 import api_v1
app.register_blueprint(api_v1)

# Keep old routes for backward compatibility
from web_app import app as old_app

# Copy old routes
@app.route('/')
def index():
    """Main page - redirect to old app for now"""
    from flask import render_template
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_stock_legacy():
    """Legacy analyze endpoint - redirects to API"""
    from flask import request, jsonify
    from trend_stock.database.db import db
    from trend_stock.database.models import Analysis
    from trend_stock.tasks.analysis_tasks import analyze_stock_task
    from trend_stock.utils.validators import validate_symbol, validate_period
    from datetime import datetime
    
    data = request.get_json()
    try:
        symbol = validate_symbol(data.get('symbol', ''))
        period = validate_period(data.get('period', '2y'))
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    
    # Create analysis
    analysis = Analysis(symbol=symbol, period=period, status='pending')
    db.session.add(analysis)
    db.session.commit()
    
    # Start task
    task = analyze_stock_task.delay(analysis.id, symbol, period)
    analysis.job_id = task.id
    db.session.commit()
    
    return jsonify({
        'message': f'Analysis started for {symbol}',
        'analysis_id': f"{symbol}_{period}",
        'status': 'running',
        'id': analysis.id,
        'job_id': task.id
    })

@app.route('/status/<analysis_id>')
def get_analysis_status_legacy(analysis_id):
    """Legacy status endpoint"""
    from flask import jsonify
    from trend_stock.database.db import db
    from trend_stock.database.models import Analysis
    
    # Try to find by ID first
    try:
        analysis = Analysis.query.get(int(analysis_id))
    except ValueError:
        # Try to find by symbol_period format
        parts = analysis_id.split('_')
        if len(parts) >= 2:
            symbol = parts[0]
            period = '_'.join(parts[1:])
            analysis = Analysis.query.filter_by(symbol=symbol, period=period).order_by(Analysis.created_at.desc()).first()
        else:
            analysis = None
    
    if not analysis:
        return jsonify({'status': 'not_found'}), 404
    
    if analysis.status == 'completed':
        results = {}
        for result in analysis.results:
            results[result.strategy_name] = {
                'total_return': result.total_return,
                'excess_return': result.excess_return,
                'sharpe_ratio': result.sharpe_ratio,
                'max_drawdown': result.max_drawdown,
                'num_trades': result.num_trades,
                'trade_history': result.trade_history,
            }
        
        return jsonify({
            'status': 'completed',
            'results': {
                'symbol': analysis.symbol,
                'period': analysis.period,
                'results': results,
                'timestamp': analysis.completed_at.isoformat() if analysis.completed_at else None,
            }
        })
    elif analysis.status == 'failed':
        return jsonify({
            'status': 'failed',
            'error': analysis.error_message or 'Unknown error'
        })
    else:
        return jsonify({'status': analysis.status})

# Health endpoints
from trend_stock.utils.health import get_system_health, get_app_info, check_dependencies

@app.route('/health')
def health():
    """Health check endpoint."""
    from flask import jsonify
    return jsonify({
        'status': 'healthy',
        'timestamp': get_system_health()['timestamp'],
    })

@app.route('/health/detailed')
def health_detailed():
    """Detailed health check."""
    from flask import jsonify
    return jsonify({
        'app': get_app_info(),
        'system': get_system_health(),
        'dependencies': check_dependencies(),
    })

@app.route('/info')
def info():
    """Application info."""
    from flask import jsonify
    return jsonify(get_app_info())

if __name__ == '__main__':
    logger.info(f"Starting {config.APP_NAME} v{config.APP_VERSION}")
    logger.info(f"Environment: {config.ENVIRONMENT}")
    logger.info(f"Database: {os.getenv('DATABASE_URL', 'sqlite:///trend_stock.db')}")
    
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG,
        threaded=True,
    )
