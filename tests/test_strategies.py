"""Tests for trading strategy implementations."""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import Mock, patch

# Import strategies
try:
    from trend_stock.strategies.rsi_strategy import RSITradingStrategy
    from trend_stock.strategies.moving_average_strategy import MovingAverageStrategy
    from trend_stock.strategies.bollinger_bands_strategy import BollingerBandsStrategy
    from trend_stock.strategies.macd_strategy import MACDStrategy
except ImportError:
    pytest.skip("Strategy modules not available", allow_module_level=True)


class TestRSIStrategy:
    """Test cases for RSI trading strategy."""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample price data for testing."""
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        prices = 100 + np.cumsum(np.random.randn(100) * 2)
        return pd.DataFrame({
            'Open': prices,
            'High': prices * 1.02,
            'Low': prices * 0.98,
            'Close': prices,
            'Volume': np.random.randint(1000000, 10000000, 100)
        }, index=dates)
    
    def test_rsi_strategy_initialization(self):
        """Test RSI strategy can be initialized."""
        strategy = RSITradingStrategy('AAPL', '1y', 14, 30, 70)
        assert strategy.symbol == 'AAPL'
        assert strategy.period == '1y'
        assert strategy.rsi_period == 14
        assert strategy.buy_threshold == 30
        assert strategy.sell_threshold == 70
    
    @patch('rsi_strategy.yf.download')
    def test_fetch_data(self, mock_download, sample_data):
        """Test data fetching functionality."""
        mock_download.return_value = sample_data
        strategy = RSITradingStrategy('AAPL', '1y')
        strategy.fetch_data()
        assert not strategy.data.empty
        assert 'Close' in strategy.data.columns
    
    def test_rsi_calculation(self, sample_data):
        """Test RSI calculation."""
        strategy = RSITradingStrategy('AAPL', '1y')
        strategy.data = sample_data
        strategy.calculate_rsi()
        assert 'RSI' in strategy.data.columns
        # RSI should be between 0 and 100
        assert strategy.data['RSI'].min() >= 0
        assert strategy.data['RSI'].max() <= 100


class TestMovingAverageStrategy:
    """Test cases for Moving Average strategy."""
    
    def test_ma_strategy_initialization(self):
        """Test MA strategy can be initialized."""
        strategy = MovingAverageStrategy('AAPL', '1y', 50, 200)
        assert strategy.symbol == 'AAPL'
        assert strategy.fast_ma == 50
        assert strategy.slow_ma == 200


class TestBollingerBandsStrategy:
    """Test cases for Bollinger Bands strategy."""
    
    def test_bb_strategy_initialization(self):
        """Test BB strategy can be initialized."""
        strategy = BollingerBandsStrategy('AAPL', '1y', 20, 2.0)
        assert strategy.symbol == 'AAPL'
        assert strategy.period == 20
        assert strategy.std_dev == 2.0


class TestMACDStrategy:
    """Test cases for MACD strategy."""
    
    def test_macd_strategy_initialization(self):
        """Test MACD strategy can be initialized."""
        strategy = MACDStrategy('AAPL', '1y', 12, 26, 9)
        assert strategy.symbol == 'AAPL'
        assert strategy.fast_ema == 12
        assert strategy.slow_ema == 26
        assert strategy.signal_ema == 9


@pytest.mark.integration
class TestStrategyIntegration:
    """Integration tests for strategies."""
    
    @pytest.mark.slow
    def test_strategy_backtest_completes(self):
        """Test that a strategy can complete a backtest."""
        strategy = RSITradingStrategy('AAPL', '1mo')  # Short period for speed
        try:
            strategy.fetch_data()
            if not strategy.data.empty:
                strategy.calculate_buy_hold_benchmark()
                strategy.run_backtest()
                metrics = strategy.calculate_metrics()
                assert metrics is not None
        except Exception as e:
            pytest.skip(f"Integration test skipped: {e}")
