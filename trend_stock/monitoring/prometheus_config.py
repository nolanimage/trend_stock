"""
Prometheus metrics configuration.
"""

from prometheus_flask_exporter import PrometheusMetrics
from flask import Flask


def init_prometheus(app: Flask) -> PrometheusMetrics:
    """
    Initialize Prometheus metrics for Flask app.
    
    Args:
        app: Flask application
        
    Returns:
        PrometheusMetrics instance
    """
    metrics = PrometheusMetrics(app)
    
    # Add custom metrics
    # Only register info metric if not already registered
    try:
        metrics.info('app_info', 'Application information', version='1.0.0')
    except ValueError:
        # Metric already registered, skip
        pass
    
    return metrics
