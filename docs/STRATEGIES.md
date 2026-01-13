# Trading Strategies Documentation

## Overview

This document describes the technical trading strategies implemented in the platform.

## RSI Strategy

### Description
The Relative Strength Index (RSI) is a momentum oscillator that measures the speed and magnitude of price changes.

### Parameters
- **RSI Period**: Number of periods for RSI calculation (default: 14)
- **Buy Threshold**: RSI value below which to buy (default: 30)
- **Sell Threshold**: RSI value above which to sell (default: 70)

### Trading Logic
1. **Buy Signal**: When RSI falls below buy threshold (oversold condition)
2. **Sell Signal**: When RSI rises above sell threshold (overbought condition)

### Use Cases
- Mean reversion trading
- Identifying overbought/oversold conditions
- Works well in ranging markets

## Moving Average Crossover

### Description
Uses two moving averages to identify trend changes. When the fast MA crosses above the slow MA, it's a bullish signal (Golden Cross). When it crosses below, it's a bearish signal (Death Cross).

### Parameters
- **Fast MA**: Period for fast moving average (default: 50)
- **Slow MA**: Period for slow moving average (default: 200)

### Trading Logic
1. **Buy Signal**: Fast MA crosses above Slow MA (Golden Cross)
2. **Sell Signal**: Fast MA crosses below Slow MA (Death Cross)

### Use Cases
- Trend following
- Identifying major trend changes
- Works well in trending markets

## Bollinger Bands

### Description
Bollinger Bands consist of a middle band (SMA) and two outer bands (standard deviations). Prices tend to revert to the mean.

### Parameters
- **Period**: Moving average period (default: 20)
- **Standard Deviation**: Multiplier for band width (default: 2.0)

### Trading Logic
1. **Buy Signal**: Price touches or goes below lower band
2. **Sell Signal**: Price touches or goes above upper band

### Use Cases
- Mean reversion trading
- Volatility-based entries
- Works well in ranging markets

## MACD Strategy

### Description
Moving Average Convergence Divergence uses the relationship between two EMAs and a signal line to identify momentum changes.

### Parameters
- **Fast EMA**: Period for fast exponential moving average (default: 12)
- **Slow EMA**: Period for slow exponential moving average (default: 26)
- **Signal EMA**: Period for signal line (default: 9)

### Trading Logic
1. **Buy Signal**: MACD line crosses above Signal line
2. **Sell Signal**: MACD line crosses below Signal line

### Use Cases
- Momentum trading
- Trend confirmation
- Works well in trending markets

## Strategy Selection Guide

| Market Condition | Recommended Strategy |
|------------------|---------------------|
| Trending Up | Moving Average, MACD |
| Trending Down | Moving Average, MACD |
| Ranging/Sideways | RSI, Bollinger Bands |
| High Volatility | Bollinger Bands |
| Low Volatility | RSI |

## Performance Considerations

- **Transaction Costs**: All strategies account for transaction costs
- **Slippage**: Consider market impact for large orders
- **Tax Implications**: Long-term vs short-term capital gains
- **Market Regime**: Strategy performance varies by market conditions

## Customization

All strategies can be customized through the `config.json` file or programmatically:

```python
from config_manager import ConfigManager

config = ConfigManager()
config.update_strategy_parameters('RSI', {
    'buy_threshold': 25,
    'sell_threshold': 75,
    'period': 21
})
```
