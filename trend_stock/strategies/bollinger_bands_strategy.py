"""
Bollinger Bands Mean Reversion Strategy
Buy when price touches lower band (oversold)
Sell when price touches upper band (overbought)
Often effective in ranging/sideways markets
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

class BollingerBandsStrategy:
    def __init__(self, symbol='VOO', period='5y', bb_period=20, bb_std=2):
        """
        Initialize Bollinger Bands Strategy
        
        Parameters:
        symbol: Stock symbol
        period: Data period
        bb_period: Bollinger Bands period (default: 20)
        bb_std: Standard deviations for bands (default: 2)
        """
        self.symbol = symbol
        self.period = period
        self.bb_period = bb_period
        self.bb_std = bb_std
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
    
    def calculate_bollinger_bands(self):
        """Calculate Bollinger Bands"""
        # Calculate moving average (middle band)
        self.data['BB_Middle'] = self.data['Close'].rolling(window=self.bb_period).mean()
        
        # Calculate standard deviation
        rolling_std = self.data['Close'].rolling(window=self.bb_period).std()
        
        # Calculate upper and lower bands
        self.data['BB_Upper'] = self.data['BB_Middle'] + (rolling_std * self.bb_std)
        self.data['BB_Lower'] = self.data['BB_Middle'] - (rolling_std * self.bb_std)
        
        # Calculate %B (position within bands)
        self.data['BB_PercentB'] = (self.data['Close'] - self.data['BB_Lower']) / (self.data['BB_Upper'] - self.data['BB_Lower'])
        
        # Calculate Band Width (volatility measure)
        self.data['BB_Width'] = (self.data['BB_Upper'] - self.data['BB_Lower']) / self.data['BB_Middle']
        
    def run_backtest(self):
        """Run Bollinger Bands strategy backtest"""
        if self.data is None:
            self.fetch_data()
        
        self.calculate_bollinger_bands()
        
        # Initialize tracking
        self.cash = self.initial_cash
        self.shares = 0
        self.position = False  # Reset position state
        self.trades = []
        portfolio_values = []
        
        print(f"Running Bollinger Bands Mean Reversion Strategy:")
        print(f"Period: {self.bb_period} days, Std Dev: {self.bb_std}")
        print("Buy: Price touches lower band, Sell: Price touches upper band")
        print("-" * 60)
        
        for i, (date, row) in enumerate(self.data.iterrows()):
            current_price = row['Close']
            upper_band = row['BB_Upper']
            lower_band = row['BB_Lower']
            middle_band = row['BB_Middle']
            percent_b = row['BB_PercentB']
            
            # Calculate portfolio value (always)
            portfolio_value = self.cash + (self.shares * current_price)
            portfolio_values.append(portfolio_value)
            
            # Skip trading logic if Bollinger Bands not yet available
            if pd.isna(upper_band) or pd.isna(lower_band):
                continue
            
            # Buy signal: Price at or below lower band (%B <= 0)
            if percent_b <= 0.05 and not self.position:  # Small buffer to avoid noise
                shares_to_buy = int(self.cash / current_price)
                if shares_to_buy > 0:
                    cost = shares_to_buy * current_price
                    self.cash -= cost
                    self.shares += shares_to_buy
                    self.position = True
                    
                    trade = {
                        'date': date,
                        'action': 'BUY (Lower Band)',
                        'price': current_price,
                        'shares': shares_to_buy,
                        'cost': cost,
                        'upper_band': upper_band,
                        'lower_band': lower_band,
                        'percent_b': percent_b,
                        'cash_remaining': self.cash
                    }
                    self.trades.append(trade)
                    print(f"🟢 BUY (Lower Band): {date.strftime('%Y-%m-%d')} - Price: ${current_price:.2f}")
                    print(f"   Lower Band: ${lower_band:.2f}, %B: {percent_b:.3f}, Shares: {shares_to_buy}")
            
            # Sell signal: Price at or above upper band (%B >= 1)
            elif percent_b >= 0.95:  # Small buffer to avoid noise
                if not self.position or self.shares == 0:
                    continue
                proceeds = self.shares * current_price
                self.cash += proceeds
                
                trade = {
                    'date': date,
                    'action': 'SELL (Upper Band)',
                    'price': current_price,
                    'shares': self.shares,
                    'proceeds': proceeds,
                    'upper_band': upper_band,
                    'lower_band': lower_band,
                    'percent_b': percent_b,
                    'total_cash': self.cash
                }
                self.trades.append(trade)
                print(f"🔴 SELL (Upper Band): {date.strftime('%Y-%m-%d')} - Price: ${current_price:.2f}")
                print(f"   Upper Band: ${upper_band:.2f}, %B: {percent_b:.3f}, Shares: {self.shares}")
                
                self.shares = 0
                self.position = False
            
            # Alternative exit: Return to middle band (mean reversion complete)
            # This can be enabled for more conservative exits
            # elif self.position and abs(percent_b - 0.5) < 0.1:  # Near middle band
            #     # Optional: Sell when returning to middle
            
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
        print(f"BOLLINGER BANDS STRATEGY RESULTS - {self.symbol}")
        print("="*60)
        
        print(f"Period: {self.period}")
        print(f"Initial Capital: ${self.initial_cash:,.2f}")
        print(f"Bollinger Period: {self.bb_period} days")
        print(f"Standard Deviations: {self.bb_std}")
        print(f"Strategy: Buy at lower band, Sell at upper band")
        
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
            print("✅ Bollinger Bands Strategy OUTPERFORMED Buy & Hold")
        else:
            print("❌ Bollinger Bands Strategy UNDERPERFORMED Buy & Hold")
        
        print("\n" + "-"*40)
        print("TRADE HISTORY")
        print("-"*40)
        for i, trade in enumerate(self.trades):
            action_color = "🟢" if "BUY" in trade['action'] else "🔴"
            print(f"{i+1}. {action_color} {trade['action']} on {trade['date'].strftime('%Y-%m-%d')}: "
                  f"${trade['price']:.2f} (%B: {trade['percent_b']:.3f})")


def test_bb_parameters(symbol='VOO', period='2y'):
    """Test different Bollinger Bands parameters"""
    
    print(f"TESTING BOLLINGER BANDS PARAMETERS - {symbol}")
    print("="*60)
    
    # Different parameter combinations
    bb_combinations = [
        (10, 1.5),  # Tight bands, frequent signals
        (10, 2.0),  # Tight bands, standard deviation
        (20, 1.5),  # Standard period, tight bands
        (20, 2.0),  # Classic Bollinger Bands
        (20, 2.5),  # Wide bands, fewer signals
        (30, 2.0),  # Longer period
        (50, 2.0),  # Very long period
    ]
    
    results = []
    
    for bb_period, bb_std in bb_combinations:
        print(f"\nTesting {bb_period}-day BB with {bb_std} std dev...")
        
        try:
            strategy = BollingerBandsStrategy(symbol, period, bb_period, bb_std)
            strategy.fetch_data()
            strategy.calculate_buy_hold_benchmark()
            strategy.run_backtest()
            metrics = strategy.calculate_metrics()
            
            if metrics:
                excess_return = metrics['strategy']['total_return'] - metrics['buy_hold']['total_return']
                results.append({
                    'bb_period': bb_period,
                    'bb_std': bb_std,
                    'total_return': metrics['strategy']['total_return'],
                    'excess_return': excess_return,
                    'sharpe_ratio': metrics['strategy']['sharpe_ratio'],
                    'max_drawdown': metrics['strategy']['max_drawdown'],
                    'num_trades': metrics['strategy']['num_trades']
                })
                
                print(f"✅ {bb_period}d/{bb_std}σ: {metrics['strategy']['total_return']:.2f}% return, {excess_return:.2f}% excess")
        
        except Exception as e:
            print(f"❌ Error testing {bb_period}/{bb_std}: {e}")
    
    # Display results
    if results:
        print(f"\n" + "="*80)
        print("BOLLINGER BANDS PARAMETER RESULTS")
        print("="*80)
        
        # Sort by excess return
        results.sort(key=lambda x: x['excess_return'], reverse=True)
        
        print(f"{'Period':<8} {'Std Dev':<8} {'Total Ret':<10} {'Excess Ret':<11} {'Sharpe':<7} {'Max DD':<8} {'Trades':<7}")
        print("-"*70)
        
        for result in results:
            print(f"{result['bb_period']:<8} {result['bb_std']:<8} {result['total_return']:<10.2f} "
                  f"{result['excess_return']:<11.2f} {result['sharpe_ratio']:<7.3f} "
                  f"{result['max_drawdown']:<8.2f} {result['num_trades']:<7.0f}")
        
        # Best combination
        best = results[0]
        print(f"\n🏆 BEST BB PARAMETERS: {best['bb_period']} days, {best['bb_std']} std dev")
        print(f"   Total Return: {best['total_return']:.2f}%")
        print(f"   Excess Return: {best['excess_return']:.2f}%")
    
    return results


def main():
    """Main function to test Bollinger Bands strategy"""
    print("Bollinger Bands Mean Reversion Strategy Backtester")
    print("="*60)
    
    # Test classic Bollinger Bands
    strategy = BollingerBandsStrategy('VOO', '2y', 20, 2.0)
    strategy.fetch_data()
    strategy.calculate_buy_hold_benchmark()
    strategy.run_backtest()
    strategy.print_results()
    
    # Test different parameters
    print("\n" + "="*70)
    test_bb_parameters('VOO', '2y')


if __name__ == "__main__":
    main() 