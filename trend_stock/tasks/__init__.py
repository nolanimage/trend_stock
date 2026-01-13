"""
Background tasks package.
"""

from trend_stock.tasks.celery_app import celery_app
from trend_stock.tasks.analysis_tasks import analyze_stock_task

__all__ = ['celery_app', 'analyze_stock_task']
