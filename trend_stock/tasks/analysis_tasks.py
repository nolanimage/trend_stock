"""
Celery tasks for stock analysis.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from trend_stock.tasks.celery_app import celery_app
from trend_stock.database.db import db
from trend_stock.database.models import Analysis, AnalysisResult, Job

# Import UniversalStockAnalyzer dynamically to avoid filesystem timeout
def get_analyzer():
    """Get UniversalStockAnalyzer class dynamically."""
    import importlib.util
    from pathlib import Path
    
    project_root = Path(__file__).parent.parent.parent
    main_path = project_root / "trend_stock/main.py"
    
    if main_path.exists():
        spec = importlib.util.spec_from_file_location("main", str(main_path))
        main_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(main_module)
        return main_module.UniversalStockAnalyzer
    else:
        raise ImportError("trend_stock/main.py not found")


@celery_app.task(bind=True, name='analyze_stock')
def analyze_stock_task(
    self,
    analysis_id: int,
    symbol: str,
    period: str
) -> Dict[str, Any]:
    """
    Background task to analyze a stock.
    
    Args:
        self: Celery task instance
        analysis_id: Database analysis ID
        symbol: Stock symbol
        period: Time period
        
    Returns:
        Dictionary with analysis results
    """
    from flask import Flask
    from trend_stock.database.db import init_db
    
    # Create Flask app context for database
    app = Flask(__name__)
    init_db(app)
    
    with app.app_context():
        # Update analysis status
        analysis = Analysis.query.get(analysis_id)
        if not analysis:
            return {'error': 'Analysis not found'}
        
        analysis.status = 'running'
        analysis.job_id = self.request.id
        db.session.commit()
        
        # Update job status
        job = Job.query.filter_by(job_id=self.request.id).first()
        if job:
            job.status = 'running'
            job.updated_at = datetime.utcnow()
        else:
            job = Job(
                job_id=self.request.id,
                job_type='analyze_stock',
                status='running',
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.session.add(job)
        db.session.commit()
        
        try:
            # Run analysis (get analyzer dynamically)
            AnalyzerClass = get_analyzer()
            analyzer = AnalyzerClass(symbol, period, './results')
            success = analyzer.run_complete_analysis()
            
            if success:
                # Save results to database
                for strategy_name, strategy_results in analyzer.results.items():
                    if strategy_results and isinstance(strategy_results, dict):
                        result = AnalysisResult(
                            analysis_id=analysis_id,
                            strategy_name=strategy_name,
                            total_return=strategy_results.get('total_return'),
                            excess_return=strategy_results.get('excess_return'),
                            sharpe_ratio=strategy_results.get('sharpe_ratio'),
                            max_drawdown=strategy_results.get('max_drawdown'),
                            volatility=strategy_results.get('volatility'),
                            num_trades=strategy_results.get('num_trades'),
                            win_rate=strategy_results.get('win_rate'),
                            additional_metrics=strategy_results,
                            trade_history=strategy_results.get('trade_history'),
                        )
                        db.session.add(result)
                
                # Update analysis status
                analysis.status = 'completed'
                analysis.completed_at = datetime.utcnow()
                job.status = 'completed'
                job.completed_at = datetime.utcnow()
                job.result = {'success': True, 'strategies': list(analyzer.results.keys())}
                
                db.session.commit()
                
                return {
                    'success': True,
                    'analysis_id': analysis_id,
                    'strategies': list(analyzer.results.keys())
                }
            else:
                raise Exception("Analysis failed")
                
        except Exception as e:
            # Update status to failed
            analysis.status = 'failed'
            analysis.error_message = str(e)
            job.status = 'failed'
            job.error = str(e)
            job.completed_at = datetime.utcnow()
            db.session.commit()
            
            # Re-raise for Celery to track
            raise
