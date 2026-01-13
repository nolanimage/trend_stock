#!/usr/bin/env python3
"""
Basic usage examples for Stock Technical Analysis Platform.

This script demonstrates common use cases and patterns.
"""

from trend_stock.main import UniversalStockAnalyzer
from trend_stock.strategies.rsi_strategy import RSITradingStrategy
from trend_stock.utils.risk_metrics import RiskMetrics
import pandas as pd


def example_basic_analysis():
    """Example: Run basic analysis on a stock."""
    print("=" * 60)
    print("Example 1: Basic Stock Analysis")
    print("=" * 60)
    
    analyzer = UniversalStockAnalyzer(
        symbol='AAPL',
        period='2y',
        output_dir='./results'
    )
    
    # Test data availability
    if analyzer.test_data_availability():
        # Run complete analysis
        success = analyzer.run_complete_analysis()
        
        if success:
            print("\n✅ Analysis completed successfully!")
            print("\nResults:")
            for strategy_name, results in analyzer.results.items():
                if results:
                    print(f"\n{strategy_name}:")
                    print(f"  Total Return: {results['total_return']:.2f}%")
                    print(f"  Excess Return: {results['excess_return']:.2f}%")
                    print(f"  Sharpe Ratio: {results['sharpe_ratio']:.3f}")
        else:
            print("❌ Analysis failed")
    else:
        print("❌ Data not available for this symbol")


def example_single_strategy():
    """Example: Run a single strategy."""
    print("\n" + "=" * 60)
    print("Example 2: Single Strategy Analysis")
    print("=" * 60)
    
    strategy = RSITradingStrategy(
        symbol='TSLA',
        period='1y',
        rsi_period=14,
        buy_threshold=30,
        sell_threshold=70
    )
    
    # Fetch data
    strategy.fetch_data()
    
    if not strategy.data.empty:
        # Calculate benchmark
        strategy.calculate_buy_hold_benchmark()
        
        # Run backtest
        strategy.run_backtest()
        
        # Calculate metrics
        metrics = strategy.calculate_metrics()
        
        if metrics:
            print("\nStrategy Performance:")
            print(f"  Total Return: {metrics['strategy']['total_return']:.2f}%")
            print(f"  Sharpe Ratio: {metrics['strategy']['sharpe_ratio']:.3f}")
            print(f"  Max Drawdown: {metrics['strategy']['max_drawdown']:.2f}%")
            print(f"  Number of Trades: {metrics['strategy']['num_trades']}")
            
            print("\nBuy & Hold Performance:")
            print(f"  Total Return: {metrics['buy_hold']['total_return']:.2f}%")
            
            print("\nComparison:")
            excess = metrics['strategy']['total_return'] - metrics['buy_hold']['total_return']
            if excess > 0:
                print(f"  ✅ Strategy outperformed by {excess:.2f}%")
            else:
                print(f"  ❌ Strategy underperformed by {abs(excess):.2f}%")


def example_risk_metrics():
    """Example: Calculate advanced risk metrics."""
    print("\n" + "=" * 60)
    print("Example 3: Advanced Risk Metrics")
    print("=" * 60)
    
    # Create sample returns
    import numpy as np
    np.random.seed(42)
    returns = pd.Series(
        np.random.randn(252) * 0.01,
        index=pd.date_range('2023-01-01', periods=252, freq='D')
    )
    
    # Calculate risk metrics
    risk_metrics = RiskMetrics(confidence_level=0.95)
    metrics = risk_metrics.calculate_all_metrics(returns)
    
    print("\nRisk Metrics:")
    print(f"  Volatility: {metrics['volatility']:.2%}")
    print(f"  Sharpe Ratio: {metrics['sharpe_ratio']:.3f}")
    print(f"  Sortino Ratio: {metrics['sortino_ratio']:.3f}")
    print(f"  Calmar Ratio: {metrics['calmar_ratio']:.3f}")
    print(f"  VaR (95%): {metrics['var_95']:.2%}")
    print(f"  CVaR (95%): {metrics['cvar_95']:.2%}")
    print(f"  Max Drawdown: {metrics['max_drawdown']:.2%}")
    print(f"  Ulcer Index: {metrics['ulcer_index']:.3f}")
    print(f"  Gain-to-Pain Ratio: {metrics['gain_to_pain']:.2f}")


def example_multiple_symbols():
    """Example: Analyze multiple symbols."""
    print("\n" + "=" * 60)
    print("Example 4: Multiple Symbol Analysis")
    print("=" * 60)
    
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    results_summary = []
    
    for symbol in symbols:
        print(f"\nAnalyzing {symbol}...")
        analyzer = UniversalStockAnalyzer(symbol, '1y', './results')
        
        if analyzer.test_data_availability():
            analyzer.run_all_strategies()
            
            # Find best strategy
            best_strategy = None
            best_return = -float('inf')
            
            for strategy_name, results in analyzer.results.items():
                if results and results.get('total_return', -float('inf')) > best_return:
                    best_return = results['total_return']
                    best_strategy = strategy_name
            
            if best_strategy:
                results_summary.append({
                    'Symbol': symbol,
                    'Best Strategy': best_strategy,
                    'Return': best_return
                })
    
    # Print summary
    if results_summary:
        print("\n" + "=" * 60)
        print("Summary:")
        print("=" * 60)
        for result in results_summary:
            print(f"{result['Symbol']}: {result['Best Strategy']} - {result['Return']:.2f}%")


if __name__ == '__main__':
    print("Stock Technical Analysis Platform - Usage Examples")
    print("=" * 60)
    
    # Run examples
    try:
        example_basic_analysis()
        example_single_strategy()
        example_risk_metrics()
        example_multiple_symbols()
        
        print("\n" + "=" * 60)
        print("✅ All examples completed!")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()
