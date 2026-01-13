"""Tests for risk metrics calculations."""

import pytest
import pandas as pd
import numpy as np
from trend_stock.utils.risk_metrics import RiskMetrics


class TestRiskMetrics:
    """Test cases for risk metrics calculations."""
    
    @pytest.fixture
    def sample_returns(self):
        """Create sample returns data."""
        np.random.seed(42)
        return pd.Series(np.random.randn(252) * 0.01, 
                       index=pd.date_range('2023-01-01', periods=252, freq='D'))
    
    @pytest.fixture
    def risk_metrics(self):
        """Create RiskMetrics instance."""
        return RiskMetrics(confidence_level=0.95)
    
    def test_calculate_var(self, risk_metrics, sample_returns):
        """Test Value at Risk calculation."""
        var = risk_metrics.calculate_var(sample_returns)
        assert isinstance(var, (int, float))
        # VaR should be negative (loss)
        assert var <= 0
    
    def test_calculate_cvar(self, risk_metrics, sample_returns):
        """Test Conditional VaR calculation."""
        cvar = risk_metrics.calculate_cvar(sample_returns)
        assert isinstance(cvar, (int, float))
        # CVaR should be <= VaR
        var = risk_metrics.calculate_var(sample_returns)
        assert cvar <= var
    
    def test_calculate_sortino_ratio(self, risk_metrics, sample_returns):
        """Test Sortino ratio calculation."""
        sortino = risk_metrics.calculate_sortino_ratio(sample_returns)
        assert isinstance(sortino, (int, float))
        assert not np.isnan(sortino) or np.isinf(sortino)
    
    def test_calculate_calmar_ratio(self, risk_metrics, sample_returns):
        """Test Calmar ratio calculation."""
        calmar = risk_metrics.calculate_calmar_ratio(sample_returns)
        assert isinstance(calmar, (int, float))
        assert not np.isnan(calmar) or np.isinf(calmar)
    
    def test_calculate_max_drawdown(self, risk_metrics, sample_returns):
        """Test maximum drawdown calculation."""
        cumulative = (1 + sample_returns).cumprod()
        max_dd = risk_metrics.calculate_max_drawdown(cumulative)
        assert isinstance(max_dd, (int, float))
        assert max_dd <= 0  # Drawdown should be negative
    
    def test_calculate_all_metrics(self, risk_metrics, sample_returns):
        """Test calculation of all metrics."""
        metrics = risk_metrics.calculate_all_metrics(sample_returns)
        assert isinstance(metrics, dict)
        assert 'volatility' in metrics
        assert 'sharpe_ratio' in metrics
        assert 'max_drawdown' in metrics
        assert 'var_95' in metrics
        assert 'sortino_ratio' in metrics
