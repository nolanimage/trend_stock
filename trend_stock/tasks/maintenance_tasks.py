"""
Maintenance tasks for Celery Beat.
"""

from datetime import datetime, timedelta
from trend_stock.tasks.celery_app import celery_app
from trend_stock.database.db import db
from trend_stock.database.models import Analysis, Job


@celery_app.task(name='cleanup_old_analyses')
def cleanup_old_analyses():
    """Clean up analyses older than 30 days."""
    from flask import Flask
    from trend_stock.database.db import init_db
    
    app = Flask(__name__)
    init_db(app)
    
    with app.app_context():
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_analyses = Analysis.query.filter(
            Analysis.created_at < cutoff_date
        ).all()
        
        count = len(old_analyses)
        for analysis in old_analyses:
            db.session.delete(analysis)
        
        db.session.commit()
        return {'deleted': count}


@celery_app.task(name='warm_cache')
def warm_cache():
    """Warm cache with popular symbols."""
    # This can be implemented to pre-fetch data for popular symbols
    return {'status': 'completed'}
