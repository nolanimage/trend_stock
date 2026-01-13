"""
Analysis API endpoints.
"""

from flask_restx import Resource, Namespace, fields
from flask import request
from trend_stock.database.db import db
from trend_stock.database.models import Analysis, AnalysisResult
from trend_stock.utils.validators import validate_symbol, validate_period
from trend_stock.utils.exceptions import ValidationError
from datetime import datetime

# Import task dynamically to avoid circular imports
def get_analyze_task():
    """Get analyze_stock_task function."""
    from trend_stock.tasks.analysis_tasks import analyze_stock_task
    return analyze_stock_task

ns = Namespace('analysis', description='Stock analysis operations')

# Request/Response models
analysis_request = ns.model('AnalysisRequest', {
    'symbol': fields.String(required=True, description='Stock symbol'),
    'period': fields.String(required=True, description='Time period (1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, max)'),
})

analysis_response = ns.model('AnalysisResponse', {
    'id': fields.Integer(description='Analysis ID'),
    'symbol': fields.String(description='Stock symbol'),
    'period': fields.String(description='Time period'),
    'status': fields.String(description='Analysis status'),
    'job_id': fields.String(description='Background job ID'),
    'created_at': fields.DateTime(description='Creation timestamp'),
})

result_model = ns.model('AnalysisResult', {
    'strategy_name': fields.String(description='Strategy name'),
    'total_return': fields.Float(description='Total return percentage'),
    'excess_return': fields.Float(description='Excess return percentage'),
    'sharpe_ratio': fields.Float(description='Sharpe ratio'),
    'max_drawdown': fields.Float(description='Maximum drawdown'),
    'num_trades': fields.Integer(description='Number of trades'),
})


@ns.route('/analyze')
class AnalyzeStock(Resource):
    @ns.expect(analysis_request)
    @ns.marshal_with(analysis_response, code=202)
    @ns.doc('analyze_stock')
    def post(self):
        """Start a stock analysis."""
        data = request.get_json()
        
        try:
            symbol = validate_symbol(data.get('symbol', ''))
            period = validate_period(data.get('period', '2y'))
        except ValidationError as e:
            ns.abort(400, str(e))
        
        # Create analysis record
        analysis = Analysis(
            symbol=symbol,
            period=period,
            status='pending',
            created_at=datetime.utcnow()
        )
        db.session.add(analysis)
        db.session.commit()
        
        # Start background task (handle Redis unavailability gracefully)
        try:
            analyze_task = get_analyze_task()
            task = analyze_task.delay(analysis.id, symbol, period)
            
            # Update analysis with job ID
            analysis.job_id = task.id
            db.session.commit()
        except Exception as e:
            # If Celery/Redis is not available, mark as error
            # In production, this should be handled by a health check
            analysis.status = 'error'
            analysis.error_message = f"Background job system unavailable: {str(e)}"
            db.session.commit()
            # Still return the analysis, but note the issue
            ns.abort(503, "Background job system unavailable. Please ensure Redis is running.")
        
        return {
            'id': analysis.id,
            'symbol': symbol,
            'period': period,
            'status': 'pending',
            'job_id': task.id,
            'created_at': analysis.created_at.isoformat()
        }, 202


@ns.route('/<int:analysis_id>')
@ns.param('analysis_id', 'Analysis ID')
class GetAnalysis(Resource):
    @ns.marshal_with(analysis_response)
    @ns.doc('get_analysis')
    def get(self, analysis_id):
        """Get analysis status and results."""
        analysis = Analysis.query.get_or_404(analysis_id)
        
        results = []
        if analysis.status == 'completed':
            for result in analysis.results:
                results.append({
                    'strategy_name': result.strategy_name,
                    'total_return': result.total_return,
                    'excess_return': result.excess_return,
                    'sharpe_ratio': result.sharpe_ratio,
                    'max_drawdown': result.max_drawdown,
                    'num_trades': result.num_trades,
                })
        
        return {
            'id': analysis.id,
            'symbol': analysis.symbol,
            'period': analysis.period,
            'status': analysis.status,
            'job_id': analysis.job_id,
            'created_at': analysis.created_at.isoformat(),
            'completed_at': analysis.completed_at.isoformat() if analysis.completed_at else None,
            'results': results if results else None,
            'error': analysis.error_message,
        }


@ns.route('/<int:analysis_id>/results')
@ns.param('analysis_id', 'Analysis ID')
class GetAnalysisResults(Resource):
    @ns.marshal_list_with(result_model)
    @ns.doc('get_analysis_results')
    def get(self, analysis_id):
        """Get detailed analysis results."""
        analysis = Analysis.query.get_or_404(analysis_id)
        
        if analysis.status != 'completed':
            ns.abort(404, 'Analysis not completed')
        
        results = []
        for result in analysis.results:
            results.append({
                'strategy_name': result.strategy_name,
                'total_return': result.total_return,
                'excess_return': result.excess_return,
                'sharpe_ratio': result.sharpe_ratio,
                'max_drawdown': result.max_drawdown,
                'volatility': result.volatility,
                'num_trades': result.num_trades,
                'win_rate': result.win_rate,
                'trade_history': result.trade_history,
            })
        
        return results
