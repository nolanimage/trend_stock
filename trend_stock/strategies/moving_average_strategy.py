"""
Moving Average Crossover Strategy
Golden Cross (50 MA > 200 MA) = Buy Signal
Death Cross (50 MA < 200 MA) = Sell Signal
Often more effective than RSI in trending markets
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class MovingAverageStrategy:
    def __init__(self, symbol='VOO', period='5y', fast_ma=50, slow_ma=200):
        """
        Initialize Moving Average Crossover Strategy
        
        Parameters:
        symbol: Stock symbol
        period: Data period
        fast_ma: Fast moving average period (default: 50)
        slow_ma: Slow moving average period (default: 200)
        """
        self.symbol = symbol
        self.period = period
        self.fast_ma = fast_ma
        self.slow_ma = slow_ma
        self.data = None
        self.trades = []
        self.position = False
        self.cash = 10000
        self.initial_cash = 10000
        self.shares = 0
        
    def fetch_data(self):
        """Fetch historical data"""
        print(f"Fetching data for {self.symbol}...")
        ticker = yf.Ticker(self.symbol)
        self.data = ticker.history(period=self.period)
        print(f"Data fetched: {len(self.data)} trading days")
        return self.data
    
    def calculate_moving_averages(self):
        """Calculate fast and slow moving averages"""
        self.data[f'MA_{self.fast_ma}'] = self.data['Close'].rolling(window=self.fast_ma).mean()
        self.data[f'MA_{self.slow_ma}'] = self.data['Close'].rolling(window=self.slow_ma).mean()
        
        # Calculate crossover signals
        self.data['MA_Signal'] = 0
        self.data['MA_Signal'][self.data[f'MA_{self.fast_ma}'] > self.data[f'MA_{self.slow_ma}']] = 1
        self.data['MA_Signal'][self.data[f'MA_{self.fast_ma}'] <= self.data[f'MA_{self.slow_ma}']] = -1
        
        # Detect crossover points
        self.data['MA_Signal_Change'] = self.data['MA_Signal'].diff()
        
        # Set first signal change to 0 to avoid initial false signals
        self.data['MA_Signal_Change'].iloc[0] = 0
        
    def run_backtest(self):
        """Run the Moving Average crossover strategy backtest"""
        if self.data is None:
            self.fetch_data()
        
        self.calculate_moving_averages()
        
        # Initialize tracking
        self.cash = self.initial_cash
        self.shares = 0
        self.position = False  # Reset position state
        self.trades = []
        portfolio_values = []
        
        print(f"Running Moving Average Crossover Strategy:")
        print(f"Fast MA: {self.fast_ma} days, Slow MA: {self.slow_ma} days")
        print("-" * 50)
        
        for i, (date, row) in enumerate(self.data.iterrows()):
            current_price = row['Close']
            fast_ma = row[f'MA_{self.fast_ma}']
            slow_ma = row[f'MA_{self.slow_ma}']
            signal_change = row['MA_Signal_Change']
            
            # Calculate portfolio value (always)
            portfolio_value = self.cash + (self.shares * current_price)
            portfolio_values.append(portfolio_value)
            
            # Skip trading logic if moving averages are not yet available
            if pd.isna(fast_ma) or pd.isna(slow_ma):
                continue
            
            # Golden Cross - Buy signal
            if signal_change == 2 and not self.position:  # From -1 to 1
                shares_to_buy = int(self.cash / current_price)
                if shares_to_buy > 0:
                    cost = shares_to_buy * current_price
                    self.cash -= cost
                    self.shares += shares_to_buy
                    self.position = True
                    
                    trade = {
                        'date': date,
                        'action': 'BUY (Golden Cross)',
                        'price': current_price,
                        'shares': shares_to_buy,
                        'cost': cost,
                        'fast_ma': fast_ma,
                        'slow_ma': slow_ma,
                        'cash_remaining': self.cash
                    }
                    self.trades.append(trade)
                    print(f"🟢 BUY (Golden Cross): {date.strftime('%Y-%m-%d')} - Price: ${current_price:.2f}")
                    print(f"   Fast MA: ${fast_ma:.2f}, Slow MA: ${slow_ma:.2f}, Shares: {shares_to_buy}")
            
            # Death Cross - Sell signal
            elif signal_change == -2:  # From 1 to -1
                if not self.position or self.shares == 0:
                    continue
                proceeds = self.shares * current_price
                self.cash += proceeds
                
                trade = {
                    'date': date,
                    'action': 'SELL (Death Cross)',
                    'price': current_price,
                    'shares': self.shares,
                    'proceeds': proceeds,
                    'fast_ma': fast_ma,
                    'slow_ma': slow_ma,
                    'total_cash': self.cash
                }
                self.trades.append(trade)
                print(f"🔴 SELL (Death Cross): {date.strftime('%Y-%m-%d')} - Price: ${current_price:.2f}")
                print(f"   Fast MA: ${fast_ma:.2f}, Slow MA: ${slow_ma:.2f}, Shares: {self.shares}")
                
                self.shares = 0
                self.position = False
            
            # Portfolio value is already calculated at the beginning of the loop
        
        self.data['Portfolio_Value'] = portfolio_values
        return self.data
    
    def calculate_buy_hold_benchmark(self):
        """Calculate buy and hold benchmark"""
        if self.data is None:
            return None
        
        initial_price = self.data['Close'].iloc[0]
        shares_buy_hold = self.initial_cash / initial_price
        buy_hold_values = self.data['Close'] * shares_buy_hold
        self.data['Buy_Hold_Value'] = buy_hold_values
        return buy_hold_values
    
    def calculate_metrics(self):
        """Calculate performance metrics"""
        if self.data is None or 'Portfolio_Value' not in self.data.columns:
            return None
        
        # Strategy metrics
        final_value = self.data['Portfolio_Value'].iloc[-1]
        total_return = (final_value - self.initial_cash) / self.initial_cash * 100
        
        # Buy and hold metrics
        buy_hold_final = self.data['Buy_Hold_Value'].iloc[-1]
        buy_hold_return = (buy_hold_final - self.initial_cash) / self.initial_cash * 100
        
        # Risk metrics
        daily_returns = self.data['Portfolio_Value'].pct_change().dropna()
        volatility = daily_returns.std() * np.sqrt(252) * 100
        sharpe_ratio = (daily_returns.mean() * 252) / (daily_returns.std() * np.sqrt(252))
        
        # Buy hold risk metrics
        buy_hold_daily_returns = self.data['Buy_Hold_Value'].pct_change().dropna()
        buy_hold_volatility = buy_hold_daily_returns.std() * np.sqrt(252) * 100
        buy_hold_sharpe = (buy_hold_daily_returns.mean() * 252) / (buy_hold_daily_returns.std() * np.sqrt(252))
        
        # Drawdown
        rolling_max = self.data['Portfolio_Value'].expanding().max()
        drawdown = (self.data['Portfolio_Value'] - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100
        
        buy_hold_rolling_max = self.data['Buy_Hold_Value'].expanding().max()
        buy_hold_drawdown = (self.data['Buy_Hold_Value'] - buy_hold_rolling_max) / buy_hold_rolling_max
        buy_hold_max_drawdown = buy_hold_drawdown.min() * 100
        
        metrics = {
            'strategy': {
                'final_value': final_value,
                'total_return': total_return,
                'volatility': volatility,
                'sharpe_ratio': sharpe_ratio,
                'max_drawdown': max_drawdown,
                'num_trades': len(self.trades)
            },
            'buy_hold': {
                'final_value': buy_hold_final,
                'total_return': buy_hold_return,
                'volatility': buy_hold_volatility,
                'sharpe_ratio': buy_hold_sharpe,
                'max_drawdown': buy_hold_max_drawdown,
                'num_trades': 1
            }
        }
        
        return metrics
    
    def print_results(self):
        """Print detailed results"""
        metrics = self.calculate_metrics()
        if metrics is None:
            print("No results to display. Run backtest first.")
            return
        
        print("\n" + "="*60)
        print(f"MOVING AVERAGE CROSSOVER STRATEGY RESULTS - {self.symbol}")
        print("="*60)
        
        print(f"Period: {self.period}")
        print(f"Initial Capital: ${self.initial_cash:,.2f}")
        print(f"Fast MA: {self.fast_ma} days")
        print(f"Slow MA: {self.slow_ma} days")
        print(f"Strategy: Golden Cross (Buy) / Death Cross (Sell)")
        
        print("\n" + "-"*40)
        print("STRATEGY PERFORMANCE")
        print("-"*40)
        print(f"Final Portfolio Value: ${metrics['strategy']['final_value']:,.2f}")
        print(f"Total Return: {metrics['strategy']['total_return']:.2f}%")
        print(f"Annualized Volatility: {metrics['strategy']['volatility']:.2f}%")
        print(f"Sharpe Ratio: {metrics['strategy']['sharpe_ratio']:.3f}")
        print(f"Maximum Drawdown: {metrics['strategy']['max_drawdown']:.2f}%")
        print(f"Number of Trades: {metrics['strategy']['num_trades']}")
        
        print("\n" + "-"*40)
        print("BUY & HOLD BENCHMARK")
        print("-"*40)
        print(f"Final Portfolio Value: ${metrics['buy_hold']['final_value']:,.2f}")
        print(f"Total Return: {metrics['buy_hold']['total_return']:.2f}%")
        print(f"Annualized Volatility: {metrics['buy_hold']['volatility']:.2f}%")
        print(f"Sharpe Ratio: {metrics['buy_hold']['sharpe_ratio']:.3f}")
        print(f"Maximum Drawdown: {metrics['buy_hold']['max_drawdown']:.2f}%")
        
        print("\n" + "-"*40)
        print("COMPARISON")
        print("-"*40)
        excess_return = metrics['strategy']['total_return'] - metrics['buy_hold']['total_return']
        print(f"Excess Return vs Buy & Hold: {excess_return:.2f}%")
        
        if excess_return > 0:
            print("✅ Moving Average Strategy OUTPERFORMED Buy & Hold")
        else:
            print("❌ Moving Average Strategy UNDERPERFORMED Buy & Hold")
        
        print("\n" + "-"*40)
        print("TRADE HISTORY")
        print("-"*40)
        for i, trade in enumerate(self.trades):
            print(f"{i+1}. {trade['action']} on {trade['date'].strftime('%Y-%m-%d')}: "
                  f"${trade['price']:.2f}")


def test_multiple_ma_combinations(symbol='VOO', period='2y'):
    """Test different MA combinations to find optimal parameters"""
    
    print(f"TESTING MULTIPLE MOVING AVERAGE COMBINATIONS - {symbol}")
    print("="*60)
    
    # Different MA combinations to test
    ma_combinations = [
        (20, 50),   # Short-term
        (50, 100),  # Medium-term  
        (50, 200),  # Classic Golden Cross
        (100, 200), # Long-term
        (10, 30),   # Very short-term
    ]
    
    results = []
    
    for fast_ma, slow_ma in ma_combinations:
        print(f"\nTesting {fast_ma}/{slow_ma} MA combination...")
        
        try:
            strategy = MovingAverageStrategy(symbol, period, fast_ma, slow_ma)
            strategy.fetch_data()
            strategy.calculate_buy_hold_benchmark()
            strategy.run_backtest()
            metrics = strategy.calculate_metrics()
            
            if metrics:
                excess_return = metrics['strategy']['total_return'] - metrics['buy_hold']['total_return']
                results.append({
                    'fast_ma': fast_ma,
                    'slow_ma': slow_ma,
                    'total_return': metrics['strategy']['total_return'],
                    'excess_return': excess_return,
                    'sharpe_ratio': metrics['strategy']['sharpe_ratio'],
                    'max_drawdown': metrics['strategy']['max_drawdown'],
                    'num_trades': metrics['strategy']['num_trades']
                })
                
                print(f"✅ {fast_ma}/{slow_ma}: {metrics['strategy']['total_return']:.2f}% return, {excess_return:.2f}% excess")
        
        except Exception as e:
            print(f"❌ Error testing {fast_ma}/{slow_ma}: {e}")
    
    # Display results
    if results:
        print(f"\n" + "="*80)
        print("MOVING AVERAGE COMBINATIONS RESULTS")
        print("="*80)
        
        # Sort by excess return
        results.sort(key=lambda x: x['excess_return'], reverse=True)
        
        print(f"{'Fast MA':<8} {'Slow MA':<8} {'Total Ret':<10} {'Excess Ret':<11} {'Sharpe':<7} {'Max DD':<8} {'Trades':<7}")
        print("-"*70)
        
        for result in results:
            print(f"{result['fast_ma']:<8} {result['slow_ma']:<8} {result['total_return']:<10.2f} "
                  f"{result['excess_return']:<11.2f} {result['sharpe_ratio']:<7.3f} "
                  f"{result['max_drawdown']:<8.2f} {result['num_trades']:<7.0f}")
        
        # Best combination
        best = results[0]
        print(f"\n🏆 BEST COMBINATION: {best['fast_ma']}/{best['slow_ma']} MA")
        print(f"   Total Return: {best['total_return']:.2f}%")
        print(f"   Excess Return: {best['excess_return']:.2f}%")
    
    return results


def main():
    """Main function to test Moving Average strategy"""
    print("Moving Average Crossover Strategy Backtester")
    print("="*50)
    
    # Test default Golden Cross strategy
    strategy = MovingAverageStrategy('VOO', '2y', 50, 200)
    strategy.fetch_data()
    strategy.calculate_buy_hold_benchmark()
    strategy.run_backtest()
    strategy.print_results()
    
    # Test multiple combinations
    print("\n" + "="*70)
    test_multiple_ma_combinations('VOO', '2y')


if __name__ == "__main__":
    main() 