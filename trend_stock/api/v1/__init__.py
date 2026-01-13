"""
API v1 endpoints.
"""

from flask import Blueprint
from flask_restx import Api

api_v1 = Blueprint('api_v1', __name__, url_prefix='/api/v1')

rest_api = Api(
    api_v1,
    version='1.0',
    title='Stock Technical Analysis API',
    description='RESTful API for stock technical analysis and backtesting',
    doc='/docs'
)

# Import namespaces
from trend_stock.api.v1.analysis import ns as analysis_ns
from trend_stock.api.v1.health import ns as health_ns

# Register namespaces
rest_api.add_namespace(analysis_ns)
rest_api.add_namespace(health_ns)
