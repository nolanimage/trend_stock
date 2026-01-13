"""
Monitoring package.
"""

from trend_stock.monitoring.sentry_config import init_sentry
from trend_stock.monitoring.prometheus_config import init_prometheus

__all__ = ['init_sentry', 'init_prometheus']
