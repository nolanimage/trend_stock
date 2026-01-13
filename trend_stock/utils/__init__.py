"""Utility modules for the platform."""

# Lazy imports to avoid filesystem timeout issues
# Import only when needed, not at module level

__all__ = [
    'CacheManager',
    'ConfigManager',
    'RiskMetrics',
    'TransactionCosts',
]

def _lazy_import(name):
    """Lazy import helper to avoid filesystem timeouts."""
    if name == 'CacheManager':
        from .cache_manager import CacheManager
        return CacheManager
    elif name == 'ConfigManager':
        from .config_manager import ConfigManager
        return ConfigManager
    elif name == 'RiskMetrics':
        from .risk_metrics import RiskMetrics
        return RiskMetrics
    elif name == 'TransactionCosts':
        from .transaction_costs import TransactionCosts
        return TransactionCosts
    return None

# Make imports available but lazy
def __getattr__(name):
    if name in __all__:
        return _lazy_import(name)
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
