#!/usr/bin/env python3
"""
Web Interface for Universal Stock Technical Analysis Tool
Simple Flask app for browser-based stock analysis
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from datetime import datetime
from trend_stock.main import UniversalStockAnalyzer
import threading
import time
import numpy as np
import plotly.graph_objects as go
import plotly.utils
from plotly.subplots import make_subplots

app = Flask(__name__)

# Store analysis results
analysis_cache = {}
analysis_status = {}

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_stock():
    """API endpoint to analyze a stock"""
    
    data = request.get_json()
    symbol = data.get('symbol', '').upper().strip()
    period = data.get('period', '2y')
    
    if not symbol:
        return jsonify({'error': 'Please provide a stock symbol'}), 400
    
    # Check if analysis is already running
    analysis_id = f"{symbol}_{period}"
    if analysis_id in analysis_status and analysis_status[analysis_id] == 'running':
        return jsonify({'error': 'Analysis already running for this symbol'}), 400
    
    # Start analysis in background
    analysis_status[analysis_id] = 'running'
    
    def run_analysis():
        try:
            analyzer = UniversalStockAnalyzer(symbol, period, './results')
            success = analyzer.run_complete_analysis()
            
            # Clean NaN values for JSON serialization while preserving strategy structure
            def clean_nan_values(obj):
                import math
                if isinstance(obj, dict):
                    cleaned_dict = {}
                    for k, v in obj.items():
                        cleaned_dict[k] = clean_nan_values(v)
                    return cleaned_dict
                elif isinstance(obj, list):
                    return [clean_nan_values(item) for item in obj]
                elif isinstance(obj, (int, float)):
                    if obj is None:
                        return None
                    try:
                        if math.isnan(obj) or str(obj).lower() == 'nan' or obj != obj:
                            return None
                        elif math.isinf(obj):
                            return None
                        return obj
                    except (TypeError, ValueError):
                        return obj
                else:
                    return obj
            
            if success:
                cleaned_results = clean_nan_values(analyzer.results)
                analysis_cache[analysis_id] = {
                    'symbol': symbol,
                    'period': period,
                    'results': cleaned_results,
                    'timestamp': datetime.now().isoformat(),
                    'status': 'completed'
                }
                analysis_status[analysis_id] = 'completed'
            else:
                analysis_status[analysis_id] = 'failed'
                
        except Exception as e:
            analysis_status[analysis_id] = 'failed'
            analysis_cache[analysis_id] = {
                'error': str(e),
                'status': 'failed'
            }
    
    # Run in background thread
    thread = threading.Thread(target=run_analysis)
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'message': f'Analysis started for {symbol}',
        'analysis_id': analysis_id,
        'status': 'running'
    })

@app.route('/status/<analysis_id>')
def get_analysis_status(analysis_id):
    """Get analysis status"""
    
    status = analysis_status.get(analysis_id, 'not_found')
    
    # Debug logging
    print(f"Status check for {analysis_id}: {status}")
    
    if status == 'completed' and analysis_id in analysis_cache:
        print(f"Returning completed results for {analysis_id}")
        return jsonify({
            'status': status,
            'results': analysis_cache[analysis_id]
        })
    elif status == 'failed' and analysis_id in analysis_cache:
        return jsonify({
            'status': status,
            'error': analysis_cache[analysis_id].get('error', 'Unknown error')
        })
    else:
        return jsonify({'status': status})

@app.route('/download/<analysis_id>')
def download_results(analysis_id):
    """Download analysis results as CSV"""
    
    if analysis_id not in analysis_cache:
        return jsonify({'error': 'Analysis not found'}), 404
    
    symbol = analysis_cache[analysis_id]['symbol']
    file_path = f'./results/{symbol}_comprehensive_analysis.csv'
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return jsonify({'error': 'Results file not found'}), 404

@app.route('/chart/<analysis_id>/<strategy_name>')
def get_chart(analysis_id, strategy_name):
    """Generate interactive chart for a specific strategy"""
    try:
        # Check if analysis exists
        if analysis_id not in analysis_cache:
            return jsonify({'error': 'Analysis not found'}), 404
        
        results = analysis_cache[analysis_id]
        if strategy_name not in results['results']:
            return jsonify({'error': 'Strategy not found'}), 404
        
        # Get symbol and period from analysis_id
        parts = analysis_id.split('_')
        symbol = parts[0]
        period = parts[1] if len(parts) > 1 else '2y'
        
        # Re-run the specific strategy to get detailed data including price history
        analyzer = UniversalStockAnalyzer(symbol, period, './results')
        
        # Get the strategy object
        if strategy_name == 'RSI':
            from trend_stock.strategies.rsi_strategy import RSITradingStrategy
            strategy = RSITradingStrategy(symbol, period)
        elif strategy_name == 'Moving_Average':
            from trend_stock.strategies.moving_average_strategy import MovingAverageStrategy
            strategy = MovingAverageStrategy(symbol, period)
        elif strategy_name == 'Bollinger_Bands':
            from trend_stock.strategies.bollinger_bands_strategy import BollingerBandsStrategy
            strategy = BollingerBandsStrategy(symbol, period)
        elif strategy_name == 'MACD':
            from trend_stock.strategies.macd_strategy import MACDStrategy
            strategy = MACDStrategy(symbol, period)
        else:
            return jsonify({'error': 'Unknown strategy'}), 400
        
        # Run the strategy to get trades and data
        try:
            strategy.run_backtest()
            price_data = strategy.data
            trades = strategy.trades
        except Exception as e:
            return jsonify({'error': f'Strategy execution failed: {str(e)}'}), 500
        
        # Create the chart
        fig = create_strategy_chart(price_data, trades, symbol, strategy_name, period)
        
        # Convert to JSON
        chart_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        
        return jsonify({'chart': chart_json})
        
    except Exception as e:
        return jsonify({'error': f'Chart generation failed: {str(e)}'}), 500

def create_strategy_chart(price_data, trades, symbol, strategy_name, period):
    """Create an interactive Plotly chart showing price and buy/sell points"""
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=[f'{symbol} Price Chart - {strategy_name} Strategy', 'Volume'],
        row_heights=[0.7, 0.3]
    )
    
    # Add candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=price_data.index,
            open=price_data['Open'],
            high=price_data['High'],
            low=price_data['Low'],
            close=price_data['Close'],
            name='Price',
            increasing_line_color='#26a69a',
            decreasing_line_color='#ef5350'
        ),
        row=1, col=1
    )
    
    # Add volume bars
    colors = ['#26a69a' if price_data['Close'].iloc[i] >= price_data['Open'].iloc[i] 
              else '#ef5350' for i in range(len(price_data))]
    
    fig.add_trace(
        go.Bar(
            x=price_data.index,
            y=price_data['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.7
        ),
        row=2, col=1
    )
    
    # Add buy and sell points
    buy_dates = []
    buy_prices = []
    sell_dates = []
    sell_prices = []
    
    for trade in trades:
        trade_date = trade['date']
        trade_price = trade['price']
        
        if trade['action'].upper().startswith('BUY'):
            buy_dates.append(trade_date)
            buy_prices.append(trade_price)
        else:
            sell_dates.append(trade_date)
            sell_prices.append(trade_price)
    
    # Add buy markers
    if buy_dates:
        fig.add_trace(
            go.Scatter(
                x=buy_dates,
                y=buy_prices,
                mode='markers',
                marker=dict(
                    symbol='triangle-up',
                    size=15,
                    color='#4CAF50',
                    line=dict(width=2, color='white')
                ),
                name='Buy Signals',
                hovertemplate='<b>BUY</b><br>' +
                              'Date: %{x}<br>' +
                              'Price: $%{y:.2f}<br>' +
                              '<extra></extra>'
            ),
            row=1, col=1
        )
    
    # Add sell markers
    if sell_dates:
        fig.add_trace(
            go.Scatter(
                x=sell_dates,
                y=sell_prices,
                mode='markers',
                marker=dict(
                    symbol='triangle-down',
                    size=15,
                    color='#F44336',
                    line=dict(width=2, color='white')
                ),
                name='Sell Signals',
                hovertemplate='<b>SELL</b><br>' +
                              'Date: %{x}<br>' +
                              'Price: $%{y:.2f}<br>' +
                              '<extra></extra>'
            ),
            row=1, col=1
        )
    
    # Add strategy-specific indicators
    if strategy_name == 'Moving_Average' and 'MA_50' in price_data.columns:
        fig.add_trace(
            go.Scatter(
                x=price_data.index,
                y=price_data['MA_50'],
                mode='lines',
                name='MA 50',
                line=dict(color='orange', width=1.5)
            ),
            row=1, col=1
        )
        if 'MA_200' in price_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=price_data.index,
                    y=price_data['MA_200'],
                    mode='lines',
                    name='MA 200',
                    line=dict(color='purple', width=1.5)
                ),
                row=1, col=1
            )
    
    elif strategy_name == 'Bollinger_Bands':
        if 'BB_Upper' in price_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=price_data.index,
                    y=price_data['BB_Upper'],
                    mode='lines',
                    name='BB Upper',
                    line=dict(color='rgba(255,0,0,0.3)', width=1),
                    fill=None
                ),
                row=1, col=1
            )
        if 'BB_Lower' in price_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=price_data.index,
                    y=price_data['BB_Lower'],
                    mode='lines',
                    name='BB Lower',
                    line=dict(color='rgba(255,0,0,0.3)', width=1),
                    fill='tonexty',
                    fillcolor='rgba(255,0,0,0.1)'
                ),
                row=1, col=1
            )
        if 'BB_Middle' in price_data.columns:
            fig.add_trace(
                go.Scatter(
                    x=price_data.index,
                    y=price_data['BB_Middle'],
                    mode='lines',
                    name='BB Middle',
                    line=dict(color='blue', width=1)
                ),
                row=1, col=1
            )
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} - {strategy_name} Strategy Analysis ({period})',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        template='plotly_white',
        height=700,
        showlegend=True,
        hovermode='x unified',
        xaxis_rangeslider_visible=False
    )
    
    # Update y-axis for volume
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    return fig

# Create templates directory and HTML template
def create_templates():
    """Create templates directory and HTML file"""
    
    os.makedirs('templates', exist_ok=True)
    
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Universal Stock Technical Analysis</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        :root {
            --primary-color: #2563eb;
            --primary-dark: #1d4ed8;
            --secondary-color: #64748b;
            --success-color: #10b981;
            --danger-color: #ef4444;
            --warning-color: #f59e0b;
            --background: #f8fafc;
            --surface: #ffffff;
            --text-primary: #1e293b;
            --text-secondary: #64748b;
            --border: #e2e8f0;
            --shadow: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
        }
        
        [data-theme="dark"] {
            --primary-color: #3b82f6;
            --primary-dark: #1d4ed8;
            --secondary-color: #94a3b8;
            --success-color: #10b981;
            --danger-color: #ef4444;
            --warning-color: #f59e0b;
            --background: #0f172a;
            --surface: #1e293b;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --border: #334155;
            --shadow: 0 1px 3px 0 rgb(0 0 0 / 0.3), 0 1px 2px -1px rgb(0 0 0 / 0.2);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.3), 0 4px 6px -4px rgb(0 0 0 / 0.2);
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: var(--background);
            color: var(--text-primary);
            line-height: 1.6;
        }
        
        /* Header */
        .header {
            background: var(--surface);
            border-bottom: 1px solid var(--border);
            padding: 1rem 0;
            position: sticky;
            top: 0;
            z-index: 100;
            box-shadow: var(--shadow);
        }
        
        .header-content {
            max-width: 1400px;
            margin: 0 auto;
            padding: 0 2rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 1rem;
        }
        
        .theme-toggle {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 0.5rem;
            padding: 0.5rem;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .theme-toggle:hover {
            background: var(--border);
        }
        
        .theme-toggle svg {
            width: 1.25rem;
            height: 1.25rem;
        }
        
        .logo {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        
        .logo h1 {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--primary-color);
        }
        
        .logo-icon {
            width: 2rem;
            height: 2rem;
            background: var(--primary-color);
            border-radius: 0.5rem;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 700;
        }
        
        .header-subtitle {
            font-size: 0.875rem;
            color: var(--text-secondary);
        }
        
        /* Main Layout */
        .main-container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 2rem;
            display: grid;
            grid-template-columns: 350px 1fr;
            gap: 2rem;
        }
        
        /* Mobile Responsive */
        @media (max-width: 1024px) {
            .main-container {
                grid-template-columns: 1fr;
                gap: 1.5rem;
                padding: 1rem;
            }
            
            .header-content {
                padding: 0 1rem;
            }
            
            .strategy-grid {
                grid-template-columns: 1fr;
            }
            
            .metrics-grid {
                grid-template-columns: repeat(2, 1fr);
            }
        }
        
        @media (max-width: 768px) {
            .main-container {
                padding: 0.5rem;
            }
            
            .metrics-grid {
                grid-template-columns: 1fr;
            }
            
            .strategy-card {
                padding: 1rem;
            }
            
            .trade-item {
                flex-direction: column;
                gap: 0.5rem;
            }
        }
        
        /* Sidebar */
        .sidebar {
            background: var(--surface);
            border-radius: 1rem;
            padding: 1.5rem;
            height: fit-content;
            box-shadow: var(--shadow);
            border: 1px solid var(--border);
        }
        
        .sidebar-section {
            margin-bottom: 2rem;
        }
        
        .sidebar-section:last-child {
            margin-bottom: 0;
        }
        
        .sidebar-title {
            font-size: 1.125rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        /* Analysis Form */
        .analysis-form {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        
        .form-group {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }
        
        .form-label {
            font-size: 0.875rem;
            font-weight: 500;
            color: var(--text-secondary);
        }
        
        .form-input {
            padding: 0.75rem;
            border: 1px solid var(--border);
            border-radius: 0.5rem;
            font-size: 0.875rem;
            transition: all 0.2s;
            background: var(--surface);
        }
        
        .form-input:focus {
            outline: none;
            border-color: var(--primary-color);
            box-shadow: 0 0 0 3px rgb(37 99 235 / 0.1);
        }
        
        .analyze-btn {
            background: var(--primary-color);
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 0.5rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
        }
        
        .analyze-btn:hover {
            background: var(--primary-dark);
        }
        
        .analyze-btn:disabled {
            background: var(--secondary-color);
            cursor: not-allowed;
        }
        
        /* Watchlist */
        .watchlist-add {
            display: flex;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        
        .add-stock-input {
            flex: 1;
            padding: 0.5rem;
            border: 1px solid var(--border);
            border-radius: 0.375rem;
            font-size: 0.875rem;
        }
        
        .add-btn {
            background: var(--success-color);
            color: white;
            border: none;
            padding: 0.5rem 0.75rem;
            border-radius: 0.375rem;
            font-size: 0.875rem;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.2s;
        }
        
        .add-btn:hover {
            background: #059669;
        }
        
        .clear-btn {
            background: var(--danger-color);
            color: white;
            border: none;
            padding: 0.5rem 0.75rem;
            border-radius: 0.375rem;
            font-size: 0.875rem;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.2s;
        }
        
        .clear-btn:hover {
            background: #dc2626;
        }
        
        .stock-grid {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        
        .stock-chip {
            position: relative;
            background: var(--primary-color);
            color: white;
            padding: 0.375rem 0.75rem;
            border-radius: 0.375rem;
            font-size: 0.75rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
            border: none;
        }
        
        .stock-chip:hover {
            background: var(--primary-dark);
        }
        
        .stock-chip.selected {
            background: var(--warning-color);
        }
        
        .stock-chip .remove-btn {
            position: absolute;
            top: -0.25rem;
            right: -0.25rem;
            background: var(--danger-color);
            color: white;
            border: none;
            width: 1rem;
            height: 1rem;
            border-radius: 50%;
            font-size: 0.625rem;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .popular-stocks {
            display: flex;
            flex-wrap: wrap;
            gap: 0.375rem;
        }
        
        .popular-stock {
            background: var(--secondary-color);
            color: white;
            border: none;
            padding: 0.25rem 0.5rem;
            border-radius: 0.25rem;
            font-size: 0.625rem;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .popular-stock:hover {
            background: #475569;
        }
        
        .empty-watchlist {
            text-align: center;
            color: var(--text-secondary);
            font-style: italic;
            padding: 1rem;
            border: 2px dashed var(--border);
            border-radius: 0.5rem;
            background: var(--background);
        }
        
        /* Main Content */
        .main-content {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }
        
        /* Status */
        .status {
            background: var(--surface);
            border-radius: 0.75rem;
            padding: 1rem;
            border: 1px solid var(--border);
            display: none;
            align-items: center;
            gap: 0.75rem;
        }
        
        .status.show {
            display: flex;
        }
        
        .status.running {
            border-color: var(--warning-color);
            background: #fef3c7;
            color: #92400e;
        }
        
        .status.completed {
            border-color: var(--success-color);
            background: #d1fae5;
            color: #065f46;
        }
        
        .status.failed {
            border-color: var(--danger-color);
            background: #fee2e2;
            color: #991b1b;
        }
        
        .status-icon {
            width: 1.25rem;
            height: 1.25rem;
            border-radius: 50%;
        }
        
        .status.running .status-icon {
            background: var(--warning-color);
            animation: pulse 2s infinite;
        }
        
        .status.completed .status-icon {
            background: var(--success-color);
        }
        
        .status.failed .status-icon {
            background: var(--danger-color);
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        /* Results */
        .results {
            opacity: 0;
            transform: translateY(1rem);
            transition: all 0.5s ease;
        }
        
        .results.show {
            opacity: 1;
            transform: translateY(0);
        }
        
        .results-header {
            background: var(--surface);
            border-radius: 0.75rem;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            border: 1px solid var(--border);
            box-shadow: var(--shadow);
        }
        
        .results-title {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--text-primary);
            margin-bottom: 0.5rem;
        }
        
        .results-subtitle {
            color: var(--text-secondary);
            font-size: 0.875rem;
        }
        
        /* Strategy Cards */
        .strategy-grid {
            display: grid;
            gap: 1.5rem;
        }
        
        .strategy-card {
            background: var(--surface);
            border-radius: 0.75rem;
            border: 1px solid var(--border);
            overflow: hidden;
            box-shadow: var(--shadow);
            transition: all 0.2s;
        }
        
        .strategy-card:hover {
            box-shadow: var(--shadow-lg);
            transform: translateY(-0.125rem);
        }
        
        .strategy-header {
            padding: 1.5rem;
            background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
            color: white;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .strategy-info {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        
        .strategy-rank {
            font-size: 2rem;
            font-weight: 700;
        }
        
        .strategy-details h3 {
            font-size: 1.25rem;
            font-weight: 600;
            margin-bottom: 0.25rem;
        }
        
        .performance-badge {
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 500;
            background: rgba(255, 255, 255, 0.2);
        }
        
        .strategy-content {
            padding: 1.5rem;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        
        .metric-card {
            text-align: center;
            padding: 1rem;
            background: var(--background);
            border-radius: 0.5rem;
            border: 1px solid var(--border);
        }
        
        .metric-label {
            font-size: 0.75rem;
            color: var(--text-secondary);
            margin-bottom: 0.25rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        
        .metric-value {
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--text-primary);
        }
        
        .metric-value.positive {
            color: var(--success-color);
        }
        
        .metric-value.negative {
            color: var(--danger-color);
        }
        
        /* Trade History */
        .trade-history {
            margin-top: 1rem;
            padding: 1rem;
            background: var(--background);
            border-radius: 0.5rem;
            border: 1px solid var(--border);
        }
        
        .trade-history-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }
        
        .trade-history-title {
            font-size: 0.875rem;
            font-weight: 600;
            color: var(--text-primary);
        }
        
        .toggle-trades-btn {
            background: var(--secondary-color);
            color: white;
            border: none;
            padding: 0.375rem 0.75rem;
            border-radius: 0.25rem;
            font-size: 0.75rem;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .toggle-trades-btn:hover {
            background: #475569;
        }
        
        .trade-list {
            max-height: 300px;
            overflow-y: auto;
            border: 1px solid var(--border);
            border-radius: 0.375rem;
            background: var(--surface);
        }
        
        .trade-item {
            padding: 0.75rem;
            border-bottom: 1px solid var(--border);
            transition: background-color 0.2s;
        }
        
        .trade-item:hover {
            background: var(--background);
        }
        
        .trade-item:last-child {
            border-bottom: none;
        }
        
        .trade-item.buy {
            border-left: 3px solid var(--success-color);
        }
        
        .trade-item.sell {
            border-left: 3px solid var(--danger-color);
        }
        
        .trade-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }
        
        .trade-action {
            font-weight: 600;
            font-size: 0.875rem;
        }
        
        .trade-action.buy {
            color: var(--success-color);
        }
        
        .trade-action.sell {
            color: var(--danger-color);
        }
        
        .trade-meta {
            display: flex;
            gap: 1rem;
            font-size: 0.75rem;
            color: var(--text-secondary);
        }
        
        .trade-price {
            font-weight: 600;
            color: var(--text-primary);
        }
        
        .download-section {
            text-align: center;
            margin-top: 2rem;
            padding: 1.5rem;
            background: var(--surface);
            border-radius: 0.75rem;
            border: 1px solid var(--border);
        }
        
        .download-btn {
            background: var(--success-color);
            color: white;
            text-decoration: none;
            padding: 0.75rem 1.5rem;
            border-radius: 0.5rem;
            font-weight: 500;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            transition: all 0.2s;
        }
        
        .download-btn:hover {
            background: #059669;
            text-decoration: none;
            color: white;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .main-container {
                grid-template-columns: 1fr;
                padding: 1rem;
            }
            
            .header-content {
                padding: 0 1rem;
            }
            
            .metrics-grid {
                grid-template-columns: repeat(2, 1fr);
            }
            
            .sidebar {
                order: 2;
            }
            
            .main-content {
                order: 1;
            }
        }
        
        /* Utilities */
        .hidden {
            display: none;
        }
        
        .loading {
            animation: pulse 2s infinite;
        }
        
        /* Chart Modal */
        .chart-modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.8);
            backdrop-filter: blur(4px);
        }
        
        .chart-modal-content {
            background-color: var(--surface);
            margin: 2% auto;
            padding: 2rem;
            border: none;
            border-radius: 1rem;
            width: 95%;
            max-width: 1200px;
            height: 90%;
            position: relative;
            box-shadow: var(--shadow-lg);
        }
        
        .chart-modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid var(--border);
        }
        
        .chart-modal-title {
            font-size: 1.5rem;
            font-weight: 600;
            color: var(--text-primary);
        }
        
        .chart-close {
            background: var(--danger-color);
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 0.5rem;
            cursor: pointer;
            font-size: 1rem;
            transition: all 0.2s;
        }
        
        .chart-close:hover {
            background: #dc2626;
        }
        
        .chart-container {
            width: 100%;
            height: calc(100% - 100px);
            background: var(--surface);
            border-radius: 0.5rem;
            border: 1px solid var(--border);
        }
        
        .chart-btn {
            background: var(--primary-color);
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 0.375rem;
            font-size: 0.875rem;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.2s;
            margin-top: 1rem;
        }
        
        .chart-btn:hover {
            background: var(--primary-dark);
        }
        
        .chart-loading {
            display: flex;
            align-items: center;
            justify-content: center;
            height: 400px;
            font-size: 1.1rem;
            color: var(--text-secondary);
        }
        
        .chart-error {
            display: flex;
            align-items: center;
            justify-content: center;
            height: 400px;
            font-size: 1.1rem;
            color: var(--danger-color);
            text-align: center;
        }
    </style>
</head>
<body>
    <!-- Header -->
    <header class="header">
        <div class="header-content">
            <div class="logo">
                <div class="logo-icon">📊</div>
                <div>
                    <h1>Stock Analysis Pro</h1>
                    <div class="header-subtitle">Advanced Technical Analysis Platform</div>
                </div>
            </div>
            <button class="theme-toggle" onclick="toggleTheme()" title="Toggle Dark Mode">
                <svg class="sun-icon" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z" clip-rule="evenodd"></path>
                </svg>
                <svg class="moon-icon" fill="currentColor" viewBox="0 0 20 20" style="display: none;">
                    <path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z"></path>
                </svg>
            </button>
        </div>
    </header>

    <!-- Main Container -->
    <div class="main-container">
        <!-- Sidebar -->
        <aside class="sidebar">
            <!-- Stock Watchlist -->
            <div class="sidebar-section">
                <h2 class="sidebar-title">📋 Watchlist</h2>
                <div class="watchlist-add">
                    <input type="text" id="newStock" class="add-stock-input" 
                           placeholder="Add symbol (e.g., AAPL)" style="text-transform: uppercase;">
                    <button onclick="addStock()" class="add-btn">+</button>
                    <button onclick="clearWatchlist()" class="clear-btn">×</button>
                </div>
                
                <div class="stock-grid" id="stockGrid">
                    <!-- Stock chips will be populated here -->
                </div>
                
                <div>
                    <h3 class="sidebar-title" style="font-size: 0.875rem; margin-bottom: 0.5rem;">🔥 Popular</h3>
                    <div class="popular-stocks">
                        <button onclick="selectStock('AAPL')" class="popular-stock">AAPL</button>
                        <button onclick="selectStock('MSFT')" class="popular-stock">MSFT</button>
                        <button onclick="selectStock('GOOGL')" class="popular-stock">GOOGL</button>
                        <button onclick="selectStock('AMZN')" class="popular-stock">AMZN</button>
                        <button onclick="selectStock('TSLA')" class="popular-stock">TSLA</button>
                        <button onclick="selectStock('NVDA')" class="popular-stock">NVDA</button>
                        <button onclick="selectStock('META')" class="popular-stock">META</button>
                        <button onclick="selectStock('NFLX')" class="popular-stock">NFLX</button>
                        <button onclick="selectStock('2800.HK')" class="popular-stock">2800.HK</button>
                        <button onclick="selectStock('BTC-USD')" class="popular-stock">BTC</button>
                        <button onclick="selectStock('ETH-USD')" class="popular-stock">ETH</button>
                        <button onclick="selectStock('VOO')" class="popular-stock">VOO</button>
                    </div>
                </div>
            </div>

            <!-- Analysis Form -->
            <div class="sidebar-section">
                <h2 class="sidebar-title">🔍 Analysis</h2>
                <form class="analysis-form">
                    <div class="form-group">
                        <label class="form-label">Stock Symbol</label>
                        <input type="text" id="symbol" class="form-input" 
                               placeholder="Enter or select symbol" style="text-transform: uppercase;">
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label">Time Period</label>
                        <select id="period" class="form-input">
                            <option value="1mo">1 Month</option>
                            <option value="3mo">3 Months</option>
                            <option value="6mo">6 Months</option>
                            <option value="1y">1 Year</option>
                            <option value="2y" selected>2 Years</option>
                            <option value="5y">5 Years</option>
                            <option value="10y">10 Years</option>
                        </select>
                    </div>
                    
                    <button type="button" onclick="analyzeStock()" id="analyzeBtn" class="analyze-btn">
                        <span>🚀</span> Analyze Stock
                    </button>
                </form>
            </div>
        </aside>

        <!-- Main Content -->
        <main class="main-content">
            <!-- Status -->
            <div id="status" class="status">
                <div class="status-icon"></div>
                <span id="statusText"></span>
            </div>
            
            <!-- Results -->
            <div id="results" class="results"></div>
        </main>
    </div>

    <!-- Chart Modal -->
    <div id="chartModal" class="chart-modal">
        <div class="chart-modal-content">
            <div class="chart-modal-header">
                <h2 id="chartModalTitle" class="chart-modal-title">Price Chart with Buy/Sell Points</h2>
                <button class="chart-close" onclick="closeChart()">&times; Close</button>
            </div>
            <div id="chartContainer" class="chart-container">
                <div class="chart-loading">📊 Loading chart...</div>
            </div>
        </div>
    </div>

    <script>
        let currentAnalysisId = null;
        let statusCheckInterval = null;
        let watchlist = [];
        let selectedStock = null;
        let currentTheme = localStorage.getItem('theme') || 'light';
        
        // Initialize theme on page load
        document.addEventListener('DOMContentLoaded', function() {
            initTheme();
            loadWatchlist();
        });
        
        // Initialize theme
        function initTheme() {
            document.documentElement.setAttribute('data-theme', currentTheme);
            updateThemeIcon();
        }
        
        // Toggle theme
        function toggleTheme() {
            currentTheme = currentTheme === 'light' ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', currentTheme);
            localStorage.setItem('theme', currentTheme);
            updateThemeIcon();
        }
        
        // Update theme icon
        function updateThemeIcon() {
            const sunIcon = document.querySelector('.sun-icon');
            const moonIcon = document.querySelector('.moon-icon');
            
            if (currentTheme === 'dark') {
                sunIcon.style.display = 'none';
                moonIcon.style.display = 'block';
            } else {
                sunIcon.style.display = 'block';
                moonIcon.style.display = 'none';
            }
        }
        
        function analyzeStock() {
            const symbol = document.getElementById('symbol').value.trim().toUpperCase();
            const period = document.getElementById('period').value;
            
            if (!symbol) {
                alert('Please enter a stock symbol');
                return;
            }
            
            // Disable button and show status
            document.getElementById('analyzeBtn').disabled = true;
            showStatus('running', `Analyzing ${symbol}... This may take a few minutes.`);
            hideResults();
            
            // Start analysis
            fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({symbol: symbol, period: period})
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    showStatus('failed', data.error);
                    document.getElementById('analyzeBtn').disabled = false;
                } else {
                    currentAnalysisId = data.analysis_id;
                    checkStatus();
                }
            })
            .catch(error => {
                showStatus('failed', 'Error starting analysis: ' + error);
                document.getElementById('analyzeBtn').disabled = false;
            });
        }
        
        function checkStatus() {
            if (!currentAnalysisId) return;
            
            statusCheckInterval = setInterval(() => {
                fetch(`/status/${currentAnalysisId}`)
                .then(response => response.json())
                .then(data => {
                    console.log('Status check:', data); // Debug logging
                    if (data.status === 'completed') {
                        clearInterval(statusCheckInterval);
                        showStatus('completed', 'Analysis completed successfully!');
                        showResults(data.results);
                        document.getElementById('analyzeBtn').disabled = false;
                    } else if (data.status === 'failed') {
                        clearInterval(statusCheckInterval);
                        showStatus('failed', 'Analysis failed: ' + (data.error || 'Unknown error'));
                        document.getElementById('analyzeBtn').disabled = false;
                    } else if (data.status === 'running') {
                        showStatus('running', 'Analysis in progress... Please wait.');
                    }
                })
                .catch(error => {
                    console.error('Status check error:', error);
                    clearInterval(statusCheckInterval);
                    showStatus('failed', 'Error checking analysis status: ' + error);
                    document.getElementById('analyzeBtn').disabled = false;
                });
            }, 3000); // Increased interval to 3 seconds
        }
        
        function showStatus(type, message) {
            const statusDiv = document.getElementById('status');
            const statusText = document.getElementById('statusText');
            statusDiv.className = `status ${type} show`;
            statusText.textContent = message;
        }
        
        function hideResults() {
            document.getElementById('results').classList.remove('show');
        }
        
        function showResults(results) {
            const resultsDiv = document.getElementById('results');
            
            if (!results.results || Object.keys(results.results).length === 0) {
                resultsDiv.innerHTML = '<div class="results-header"><h2 class="results-title">No Results Available</h2></div>';
                return;
            }
            
            // Sort strategies by excess return - include ALL valid strategy objects
            const strategies = Object.entries(results.results || {})
                .filter(([name, data]) => {
                    // Only exclude completely null/undefined data - keep everything else
                    return data !== null && data !== undefined;
                })
                .sort(([,a], [,b]) => {
                    // Handle null/undefined values more gracefully
                    const aReturn = (a && a.excess_return !== null && !isNaN(a.excess_return)) ? a.excess_return : -Infinity;
                    const bReturn = (b && b.excess_return !== null && !isNaN(b.excess_return)) ? b.excess_return : -Infinity;
                    return bReturn - aReturn;
                });
            
            let html = `
                <div class="results-header">
                    <h2 class="results-title">Analysis Results for ${results.symbol}</h2>
                    <p class="results-subtitle">Comparing 4 technical analysis strategies against buy-and-hold performance</p>
                </div>
                
                <div class="strategy-grid">
            `;
            
            strategies.forEach(([name, data], index) => {
                const isWinner = data && data.excess_return !== null && !isNaN(data.excess_return) && data.excess_return > 0;
                const rank = index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `${index + 1}`;
                
                // Handle cases where data might be null
                if (!data) {
                    console.log(`Strategy ${name} has null data, skipping...`);
                    return;
                }
                
                html += `
                    <div class="strategy-card">
                        <div class="strategy-header">
                            <div class="strategy-info">
                                <div class="strategy-rank">${rank}</div>
                                <div class="strategy-details">
                                    <h3>${name.replace('_', ' ')}</h3>
                                    <div class="performance-badge">
                                        ${isWinner ? '✅ Outperformed' : '❌ Underperformed'}
                                    </div>
                                </div>
                            </div>
                        </div>
                        
                        <div class="strategy-content">
                            <div class="metrics-grid">
                                <div class="metric-card">
                                    <div class="metric-label">Total Return</div>
                                    <div class="metric-value ${(data.total_return !== null && data.total_return > 0) ? 'positive' : 'negative'}">
                                        ${data.total_return !== null && !isNaN(data.total_return) ? data.total_return.toFixed(2) + '%' : 'N/A'}
                                    </div>
                                </div>
                                <div class="metric-card">
                                    <div class="metric-label">Excess Return</div>
                                    <div class="metric-value ${(data.excess_return !== null && data.excess_return > 0) ? 'positive' : 'negative'}">
                                        ${data.excess_return !== null && !isNaN(data.excess_return) ? data.excess_return.toFixed(2) + '%' : 'N/A'}
                                    </div>
                                </div>
                                <div class="metric-card">
                                    <div class="metric-label">Sharpe Ratio</div>
                                    <div class="metric-value">
                                        ${data.sharpe_ratio !== null && !isNaN(data.sharpe_ratio) ? data.sharpe_ratio.toFixed(3) : 'N/A'}
                                    </div>
                                </div>
                                <div class="metric-card">
                                    <div class="metric-label">Max Drawdown</div>
                                    <div class="metric-value negative">
                                        ${data.max_drawdown !== null && !isNaN(data.max_drawdown) ? data.max_drawdown.toFixed(2) + '%' : 'N/A'}
                                    </div>
                                </div>
                                <div class="metric-card">
                                    <div class="metric-label">Trades</div>
                                    <div class="metric-value">
                                        ${data.num_trades !== null ? data.num_trades : 'N/A'}
                                    </div>
                                </div>
                            </div>
                            
                            <!-- Chart Button -->
                            <button class="chart-btn" onclick="viewChart('${name}')">
                                📈 View Chart
                            </button>
                            
                            ${data.trade_history && data.trade_history.length > 0 ? `
                            <div class="trade-history">
                                <div class="trade-history-header">
                                    <h4 class="trade-history-title">📋 Trade History (${data.trade_history.length} trades)</h4>
                                    <button class="toggle-trades-btn" onclick="toggleTradeHistory('${name}')">
                                        Show Trades
                                    </button>
                                </div>
                                <div class="trade-list" id="trades-${name}" style="display: none;">
                                    ${data.trade_history.map((trade, index) => `
                                        <div class="trade-item ${trade.action.toLowerCase().includes('buy') ? 'buy' : 'sell'}">
                                            <div class="trade-header">
                                                <span class="trade-action ${trade.action.toLowerCase().includes('buy') ? 'buy' : 'sell'}">
                                                    ${trade.action.includes('BUY') ? '🟢 BUY' : '🔴 SELL'}
                                                </span>
                                                <div class="trade-meta">
                                                    <span class="trade-price">$${trade.price}</span>
                                                    <span>${trade.date}</span>
                                                    <span>${trade.shares} shares</span>
                                                </div>
                                            </div>
                                        </div>
                                    `).join('')}
                                </div>
                            </div>
                            ` : ''}
                        </div>
                    </div>
                `;
            });
            
            html += `
                </div>
                
                <div class="download-section">
                    <a href="/download/${currentAnalysisId}" class="download-btn">
                        <span>📊</span> Download Detailed Results (CSV)
                    </a>
                </div>
            `;
            
            resultsDiv.innerHTML = html;
            resultsDiv.classList.add('show');
        }
        
        // Stock Management Functions
        function loadWatchlist() {
            const saved = localStorage.getItem('stockWatchlist');
            if (saved) {
                watchlist = JSON.parse(saved);
                updateWatchlistDisplay();
            } else {
                // Initialize with some default stocks
                watchlist = ['AAPL', 'TSLA', 'MSFT'];
                saveWatchlist();
                updateWatchlistDisplay();
            }
        }
        
        function saveWatchlist() {
            localStorage.setItem('stockWatchlist', JSON.stringify(watchlist));
        }
        
        function addStock() {
            const input = document.getElementById('newStock');
            const symbol = input.value.trim().toUpperCase();
            
            if (!symbol) {
                alert('Please enter a stock symbol');
                return;
            }
            
            if (watchlist.includes(symbol)) {
                alert('Stock already in watchlist');
                return;
            }
            
            watchlist.push(symbol);
            saveWatchlist();
            updateWatchlistDisplay();
            input.value = '';
        }
        
        function removeStock(symbol) {
            watchlist = watchlist.filter(s => s !== symbol);
            saveWatchlist();
            updateWatchlistDisplay();
            
            // Clear selection if removed stock was selected
            if (selectedStock === symbol) {
                selectedStock = null;
                document.getElementById('symbol').value = '';
                updateStockSelection();
            }
        }
        
        function clearWatchlist() {
            if (confirm('Are you sure you want to clear all stocks from your watchlist?')) {
                watchlist = [];
                saveWatchlist();
                updateWatchlistDisplay();
                selectedStock = null;
                document.getElementById('symbol').value = '';
                updateStockSelection();
            }
        }
        
        function selectStock(symbol) {
            selectedStock = symbol;
            document.getElementById('symbol').value = symbol;
            updateStockSelection();
        }
        
        function updateStockSelection() {
            // Update visual selection
            document.querySelectorAll('.stock-chip, .popular-stock').forEach(btn => {
                btn.classList.remove('selected');
            });
            
            if (selectedStock) {
                document.querySelectorAll('.stock-chip, .popular-stock').forEach(btn => {
                    const symbol = btn.dataset.symbol || btn.textContent.trim();
                    if (symbol === selectedStock) {
                        btn.classList.add('selected');
                    }
                });
            }
        }
        
        function updateWatchlistDisplay() {
            const grid = document.getElementById('stockGrid');
            
            if (watchlist.length === 0) {
                grid.innerHTML = '<div class="empty-watchlist">Your watchlist is empty. Add stocks above!</div>';
                return;
            }
            
            grid.innerHTML = watchlist.map(symbol => `
                <button onclick="selectStock('${symbol}')" class="stock-chip" data-symbol="${symbol}">
                    ${symbol}
                    <button onclick="event.stopPropagation(); removeStock('${symbol}')" class="remove-btn">×</button>
                </button>
            `).join('');
            
            updateStockSelection();
        }
        
        function toggleTradeHistory(strategyName) {
            const tradeList = document.getElementById(`trades-${strategyName}`);
            const toggleBtn = tradeList.parentElement.querySelector('.toggle-trades-btn');
            
            if (tradeList.style.display === 'none') {
                tradeList.style.display = 'block';
                toggleBtn.textContent = 'Hide Trades';
            } else {
                tradeList.style.display = 'none';
                toggleBtn.textContent = 'Show Trades';
            }
        }
        
        // Initialize watchlist on page load
        document.addEventListener('DOMContentLoaded', function() {
            loadWatchlist();
        });
        
        // Allow Enter key to trigger analysis
        document.getElementById('symbol').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                analyzeStock();
            }
        });
        
        // Allow Enter key to add stock
        document.addEventListener('DOMContentLoaded', function() {
            document.getElementById('newStock').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    addStock();
                }
            });
        });
        
        // Chart functions
        function viewChart(strategyName) {
            if (!currentAnalysisId) {
                alert('No analysis data available. Please run an analysis first.');
                return;
            }
            
            // Show modal
            const modal = document.getElementById('chartModal');
            const title = document.getElementById('chartModalTitle');
            const container = document.getElementById('chartContainer');
            
            title.textContent = `${strategyName.replace('_', ' ')} Strategy - Price Chart with Buy/Sell Points`;
            container.innerHTML = '<div class="chart-loading">📊 Loading chart...</div>';
            modal.style.display = 'block';
            
            // Fetch chart data
            fetch(`/chart/${currentAnalysisId}/${strategyName}`)
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        container.innerHTML = `<div class="chart-error">❌ Error: ${data.error}</div>`;
                        return;
                    }
                    
                    // Clear container and plot chart
                    container.innerHTML = '';
                    const chartData = JSON.parse(data.chart);
                    Plotly.newPlot(container, chartData.data, chartData.layout, {
                        responsive: true,
                        displayModeBar: true,
                        modeBarButtonsToAdd: ['pan2d', 'zoom2d', 'zoomIn2d', 'zoomOut2d', 'autoScale2d'],
                        modeBarButtonsToRemove: ['lasso2d', 'select2d']
                    });
                })
                .catch(error => {
                    console.error('Chart error:', error);
                    container.innerHTML = `<div class="chart-error">❌ Failed to load chart: ${error}</div>`;
                });
        }
        
        function closeChart() {
            const modal = document.getElementById('chartModal');
            modal.style.display = 'none';
        }
        
        // Close modal when clicking outside
        window.onclick = function(event) {
            const modal = document.getElementById('chartModal');
            if (event.target === modal) {
                closeChart();
            }
        }
        
        // Close modal with Escape key
        document.addEventListener('keydown', function(event) {
            if (event.key === 'Escape') {
                closeChart();
            }
        });
    </script>
</body>
</html>'''
    
    with open('templates/index.html', 'w') as f:
        f.write(html_content)

if __name__ == '__main__':
    import sys
    
    # Get port from command line argument or environment variable
    port = 8000  # default port
    
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("❌ Invalid port number. Using default port 8000.")
    
    # Also check environment variable
    import os
    if 'WEB_PORT' in os.environ:
        try:
            port = int(os.environ['WEB_PORT'])
        except ValueError:
            print("❌ Invalid WEB_PORT environment variable. Using default or command line port.")
    
    # Create templates before starting the app
    create_templates()
    
    print("🌐 Starting web interface...")
    print(f"📱 Access at: http://localhost:{port}")
    
    # For newer Flask versions, we can also ensure templates are created on app context
    with app.app_context():
        create_templates()
    
    app.run(host='0.0.0.0', port=port, debug=True) 