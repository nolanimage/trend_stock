# Project Structure

This document describes the organization and structure of the Stock Technical Analysis Platform.

## Directory Structure

```
stock-technical-analysis/
├── .github/                      # GitHub configuration
│   ├── workflows/               # CI/CD workflows
│   │   └── ci.yml              # Continuous Integration
│   ├── ISSUE_TEMPLATE/         # Issue templates
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── PULL_REQUEST_TEMPLATE.md
│
├── docs/                        # Documentation
│   ├── API.md                  # API reference
│   └── STRATEGIES.md           # Strategy documentation
│
├── examples/                    # Usage examples
│   └── basic_usage.py          # Basic usage examples
│
├── tests/                       # Test suite
│   ├── __init__.py
│   ├── test_strategies.py      # Strategy tests
│   ├── test_risk_metrics.py    # Risk metrics tests
│   └── test_simple_web_app.py         # Web app tests
│
├── templates/                   # HTML templates
│   └── index.html             # Main web interface
│
├── results/                     # Analysis results (gitignored)
├── cache/                       # Cache directory (gitignored)
│
├── .gitignore                  # Git ignore rules
├── .pre-commit-config.yaml     # Pre-commit hooks
├── CHANGELOG.md                # Version history
├── CODE_OF_CONDUCT.md          # Community guidelines
├── CONTRIBUTING.md             # Contribution guide
├── LICENSE                     # MIT License
├── Makefile                    # Build automation
├── pyproject.toml              # Modern Python config
├── QUICKSTART.md               # Quick start guide
├── README.md                   # Main documentation
├── SECURITY.md                 # Security policy
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
├── setup.py                    # Package setup
│
├── main.py                     # Main analyzer class
├── simple_web_app.py                  # Flask web application
│
├── Strategy Files:
│   ├── rsi_strategy.py         # RSI trading strategy
│   ├── moving_average_strategy.py
│   ├── bollinger_bands_strategy.py
│   └── macd_strategy.py
│
└── Utility Files:
    ├── cache_manager.py        # Caching system
    ├── config_manager.py       # Configuration management
    ├── risk_metrics.py         # Risk calculations
    └── transaction_costs.py   # Cost modeling
```

## Key Files Explained

### Core Application
- **main.py**: Main analyzer orchestrating all strategies
- **simple_web_app.py**: Flask web server and API endpoints

### Strategies
Each strategy file implements:
- Data fetching
- Indicator calculation
- Backtesting logic
- Metrics calculation

### Utilities
- **cache_manager.py**: Result caching for performance
- **config_manager.py**: Configuration file management
- **risk_metrics.py**: Advanced risk metric calculations
- **transaction_costs.py**: Realistic cost modeling

### Configuration
- **config.json**: User configuration (created at runtime)
- **pyproject.toml**: Modern Python project configuration
- **setup.py**: Package installation script

### Documentation
- **README.md**: Main project documentation
- **QUICKSTART.md**: Quick start guide
- **docs/**: Detailed documentation
- **CHANGELOG.md**: Version history

### Development
- **tests/**: Test suite
- **.github/workflows/**: CI/CD pipeline
- **.pre-commit-config.yaml**: Code quality hooks
- **Makefile**: Build automation

## File Naming Conventions

- **Python files**: `snake_case.py`
- **Test files**: `test_*.py`
- **Documentation**: `UPPERCASE.md`
- **Config files**: `lowercase.json`, `lowercase.yaml`

## Module Organization

### Strategy Modules
Each strategy is self-contained with:
- Data fetching
- Indicator calculation
- Trading logic
- Performance metrics

### Utility Modules
Reusable components:
- Caching
- Configuration
- Risk calculations
- Cost modeling

### Web Module
Flask application with:
- REST API endpoints
- HTML template rendering
- Chart generation
- File downloads

## Data Flow

1. **User Input** → Web interface or CLI
2. **Symbol & Period** → Analyzer
3. **Data Fetching** → yfinance API
4. **Strategy Execution** → Parallel processing
5. **Metrics Calculation** → Risk & performance
6. **Results Display** → Web UI or CSV export

## Extension Points

### Adding New Strategies
1. Create `new_strategy.py`
2. Implement required methods
3. Add to `main.py` strategies list
4. Add tests in `tests/`
5. Update documentation

### Adding New Metrics
1. Extend `risk_metrics.py`
2. Add to `calculate_all_metrics()`
3. Update web UI to display
4. Add tests

### Adding New Features
1. Create feature branch
2. Implement feature
3. Add tests
4. Update documentation
5. Submit PR

## Best Practices

- Keep strategies independent
- Use dependency injection
- Write comprehensive tests
- Document all public APIs
- Follow PEP 8 style guide
- Use type hints
- Handle errors gracefully
