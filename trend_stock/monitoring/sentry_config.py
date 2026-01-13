"""
Sentry error tracking configuration.
"""

import os
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from sentry_sdk.integrations.celery import CeleryIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration


def init_sentry(app=None):
    """
    Initialize Sentry error tracking.
    
    Args:
        app: Flask application (optional)
    """
    sentry_dsn = os.getenv('SENTRY_DSN')
    
    if not sentry_dsn:
        print("⚠️  Sentry DSN not configured. Error tracking disabled.")
        return
    
    integrations = [
        FlaskIntegration(),
        CeleryIntegration(),
        SqlalchemyIntegration(),
    ]
    
    sentry_sdk.init(
        dsn=sentry_dsn,
        integrations=integrations,
        traces_sample_rate=float(os.getenv('SENTRY_TRACES_SAMPLE_RATE', '0.1')),
        environment=os.getenv('ENVIRONMENT', 'development'),
        release=os.getenv('APP_VERSION', '1.0.0'),
    )
    
    if app:
        print("✅ Sentry initialized for Flask app")
    else:
        print("✅ Sentry initialized for Celery")
