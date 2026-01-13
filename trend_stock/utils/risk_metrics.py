import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, List, Tuple

class RiskMetrics:
    """Advanced risk metrics calculator"""
    
    def __init__(self, confidence_level: float = 0.95):
        self.confidence_level = confidence_level
    
    def calculate_var(self, returns: pd.Series, confidence_level: float = None) -> float:
        """Calculate Value at Risk (VaR)"""
        if confidence_level is None:
            confidence_level = self.confidence_level
        
        # Historical VaR
        var_percentile = (1 - confidence_level) * 100
        var = np.percentile(returns, var_percentile)
        return var
    
    def calculate_cvar(self, returns: pd.Series, confidence_level: float = None) -> float:
        """Calculate Conditional Value at Risk (CVaR) / Expected Shortfall"""
        if confidence_level is None:
            confidence_level = self.confidence_level
        
        var = self.calculate_var(returns, confidence_level)
        cvar = returns[returns <= var].mean()
        return cvar
    
    def calculate_sortino_ratio(self, returns: pd.Series, risk_free_rate: float = 0.0) -> float:
        """Calculate Sortino Ratio (downside deviation)"""
        excess_returns = returns - risk_free_rate
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0:
            return np.inf if excess_returns.mean() > 0 else -np.inf
        
        downside_deviation = np.sqrt(np.mean(downside_returns ** 2))
        
        if downside_deviation == 0:
            return np.inf if excess_returns.mean() > 0 else -np.inf
        
        sortino_ratio = excess_returns.mean() / downside_deviation
        return sortino_ratio
    
    def calculate_calmar_ratio(self, returns: pd.Series, risk_free_rate: float = 0.0) -> float:
        """Calculate Calmar Ratio (annualized return / max drawdown)"""
        cumulative_returns = (1 + returns).cumprod()
        max_drawdown = self.calculate_max_drawdown(cumulative_returns)
        
        if max_drawdown == 0:
            return np.inf if returns.mean() > 0 else -np.inf
        
        # Annualized return
        annualized_return = (1 + returns.mean()) ** 252 - 1
        calmar_ratio = annualized_return / abs(max_drawdown)
        return calmar_ratio
    
    def calculate_max_drawdown(self, cumulative_returns: pd.Series) -> float:
        """Calculate maximum drawdown"""
        rolling_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - rolling_max) / rolling_max
        max_drawdown = drawdown.min()
        return max_drawdown
    
    def calculate_information_ratio(self, strategy_returns: pd.Series, benchmark_returns: pd.Series) -> float:
        """Calculate Information Ratio"""
        active_returns = strategy_returns - benchmark_returns
        tracking_error = active_returns.std()
        
        if tracking_error == 0:
            return np.inf if active_returns.mean() > 0 else -np.inf
        
        information_ratio = active_returns.mean() / tracking_error
        return information_ratio
    
    def calculate_ulcer_index(self, returns: pd.Series) -> float:
        """Calculate Ulcer Index (measure of downside risk)"""
        cumulative_returns = (1 + returns).cumprod()
        drawdown = self.calculate_drawdown_series(cumulative_returns)
        ulcer_index = np.sqrt(np.mean(drawdown ** 2))
        return ulcer_index
    
    def calculate_drawdown_series(self, cumulative_returns: pd.Series) -> pd.Series:
        """Calculate drawdown series"""
        rolling_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - rolling_max) / rolling_max
        return drawdown
    
    def calculate_gain_to_pain_ratio(self, returns: pd.Series) -> float:
        """Calculate Gain-to-Pain Ratio"""
        gains = returns[returns > 0].sum()
        losses = abs(returns[returns < 0].sum())
        
        if losses == 0:
            return np.inf if gains > 0 else 0
        
        gain_to_pain = gains / losses
        return gain_to_pain
    
    def calculate_all_metrics(self, returns: pd.Series, benchmark_returns: pd.Series = None) -> Dict[str, float]:
        """Calculate all risk metrics"""
        metrics = {}
        
        # Basic metrics
        metrics['volatility'] = returns.std() * np.sqrt(252)
        metrics['sharpe_ratio'] = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        metrics['max_drawdown'] = self.calculate_max_drawdown((1 + returns).cumprod())
        
        # Advanced metrics
        metrics['var_95'] = self.calculate_var(returns, 0.95)
        metrics['cvar_95'] = self.calculate_cvar(returns, 0.95)
        metrics['sortino_ratio'] = self.calculate_sortino_ratio(returns)
        metrics['calmar_ratio'] = self.calculate_calmar_ratio(returns)
        metrics['ulcer_index'] = self.calculate_ulcer_index(returns)
        metrics['gain_to_pain'] = self.calculate_gain_to_pain_ratio(returns)
        
        # Information ratio if benchmark provided
        if benchmark_returns is not None:
            metrics['information_ratio'] = self.calculate_information_ratio(returns, benchmark_returns)
        
        return metrics 