"""
Celery application configuration.
"""

from celery import Celery
import os

# Create Celery app
celery_app = Celery(
    'trend_stock',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
    include=['src.tasks.analysis_tasks']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,  # 10 minutes
    task_soft_time_limit=540,  # 9 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    result_expires=3600,  # 1 hour
)

# Periodic tasks (Celery Beat)
celery_app.conf.beat_schedule = {
    'cleanup-old-analyses': {
        'task': 'src.tasks.maintenance_tasks.cleanup_old_analyses',
        'schedule': 86400.0,  # Daily
    },
    'warm-cache': {
        'task': 'src.tasks.maintenance_tasks.warm_cache',
        'schedule': 3600.0,  # Hourly
    },
}
