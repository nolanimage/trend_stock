"""
Health check API endpoints.
"""

from flask_restx import Resource, Namespace
from trend_stock.utils.health import get_system_health, get_app_info, check_dependencies

ns = Namespace('health', description='Health check operations')


@ns.route('')
class Health(Resource):
    @ns.doc('health_check')
    def get(self):
        """Basic health check."""
        return {
            'status': 'healthy',
            'timestamp': get_system_health()['timestamp']
        }


@ns.route('/detailed')
class HealthDetailed(Resource):
    @ns.doc('health_detailed')
    def get(self):
        """Detailed health check with metrics."""
        return {
            'app': get_app_info(),
            'system': get_system_health(),
            'dependencies': check_dependencies(),
        }
