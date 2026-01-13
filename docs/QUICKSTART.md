# Quick Start Guide

Get up and running with the Stock Technical Analysis Platform in 5 minutes!

## Installation

### Option 1: Direct Installation (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/stock-technical-analysis.git
cd stock-technical-analysis

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the web app
python simple_web_app.py
```

### Option 2: Docker

```bash
# Build and run
docker-compose up

# Or manually
docker build -t stock-analysis .
docker run -p 8000:8000 stock-analysis
```

## First Analysis

1. **Open your browser** to `http://localhost:8000`

2. **Enter a stock symbol** (e.g., `AAPL`, `TSLA`, `BTC-USD`)

3. **Select a time period** (default: 2 years)

4. **Click "Analyze Stock"**

5. **Wait for results** (usually 30-60 seconds)

6. **View the results**:
   - See which strategies outperformed buy-and-hold
   - Click "View Chart" for interactive visualizations
   - Download results as CSV

## Command Line Usage

```python
from main import UniversalStockAnalyzer

# Analyze a stock
analyzer = UniversalStockAnalyzer('AAPL', '2y')
analyzer.run_complete_analysis()

# View results
for strategy, results in analyzer.results.items():
    print(f"{strategy}: {results['total_return']:.2f}%")
```

## Common Tasks

### Analyze Multiple Stocks

```python
symbols = ['AAPL', 'MSFT', 'GOOGL']
for symbol in symbols:
    analyzer = UniversalStockAnalyzer(symbol, '1y')
    analyzer.run_complete_analysis()
```

### Custom Strategy Parameters

Edit `config.json`:

```json
{
  "strategy_parameters": {
    "RSI": {
      "buy_threshold": 25,
      "sell_threshold": 75
    }
  }
}
```

### Enable Transaction Costs

```json
{
  "transaction_costs": {
    "commission": 1.0,
    "slippage": 0.001,
    "tax_rate": 0.15
  }
}
```

## Troubleshooting

### "No data available" error
- Check that the symbol is correct
- Try a different time period
- Some symbols may not have sufficient historical data

### Analysis takes too long
- Use shorter time periods for testing
- Enable caching in config.json
- Use parallel processing (enabled by default)

### Port already in use
```bash
# Use a different port
python simple_web_app.py 8080
```

## Next Steps

- Read the [full documentation](README.md)
- Check out [examples](examples/)
- Review [API documentation](docs/API.md)
- Explore [strategy details](docs/STRATEGIES.md)

## Need Help?

- Check [GitHub Issues](https://github.com/yourusername/stock-technical-analysis/issues)
- Join [Discussions](https://github.com/yourusername/stock-technical-analysis/discussions)
- Read the [FAQ](README.md#faq)

Happy analyzing! 📈
