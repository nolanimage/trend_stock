# 📈 Stock Technical Analysis & Backtesting Platform

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

A comprehensive, production-ready platform for backtesting technical trading strategies against buy-and-hold benchmarks. Supports stocks, ETFs, cryptocurrencies, and international markets with a modern web interface, REST API, and Docker deployment.

## ✨ Features

### 🎯 Core Capabilities
- **Multi-Strategy Backtesting**: Test RSI, Moving Average, Bollinger Bands, and MACD strategies
- **Universal Symbol Support**: Works with any stock, ETF, or cryptocurrency (AAPL, TSLA, BTC-USD, 2800.HK, etc.)
- **Performance Metrics**: Comprehensive analysis including Sharpe ratio, max drawdown, volatility, and more
- **Advanced Risk Metrics**: VaR, CVaR, Sortino ratio, Calmar ratio, Information ratio
- **Transaction Cost Modeling**: Realistic backtesting with commission, slippage, and tax calculations
- **Redis Caching**: Fast repeated analyses with intelligent result caching
- **Background Job Processing**: Celery-powered asynchronous analysis tasks

### 🌐 Web Interface
- **Modern UI**: Beautiful, responsive design with interactive charts
- **Interactive Charts**: Plotly-powered visualizations with buy/sell signals
- **Real-time Analysis**: Background processing with status updates
- **Trade History**: Detailed transaction logs for each strategy
- **Export Capabilities**: Download results as CSV files

### 🔌 REST API
- **Versioned API**: `/api/v1/` endpoints with OpenAPI/Swagger documentation
- **Health Checks**: System and dependency health monitoring
- **Async Analysis**: Submit analysis jobs and track progress
- **Comprehensive Documentation**: Auto-generated API docs at `/api/v1/docs`

### 🏗️ Production Features
- **Database Integration**: PostgreSQL/SQLite with SQLAlchemy ORM
- **Background Jobs**: Celery + Redis for asynchronous task processing
- **Monitoring**: Prometheus metrics and Sentry error tracking
- **Docker Support**: Full containerization with Docker Compose
- **Structured Logging**: File rotation and error logging
- **Health Monitoring**: System health checks and metrics
- **API Versioning**: RESTful API with versioning support

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Docker and Docker Compose (optional, for containerized deployment)
- Redis (optional, for caching and background jobs)

### Installation

1. **Clone the repository**
```bash
git clone git@github.com:nolanimage/trend_stock.git
cd trend_stock
```

2. **Create a virtual environment** (recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Running the Application

#### Option 1: Local Development (SQLite)

```bash
# Set environment variables
export REDIS_URL="redis://localhost:6379/0"  # Optional, for caching
export SECRET_KEY="your-secret-key-here"

# Initialize database
python scripts/initialize_database.py

# Run the web application
python -m trend_stock
```

The application will be available at `http://localhost:8000`

#### Option 2: Docker Deployment (Recommended for Production)

```bash
# Start all services (PostgreSQL, Redis, Prometheus, etc.)
docker-compose up -d

# Initialize database
docker-compose exec web python scripts/initialize_database.py

# Run migrations
docker-compose exec web alembic upgrade head

# View logs
docker-compose logs -f
```

Services will be available at:
- Web Application: `http://localhost:8000`
- API Documentation: `http://localhost:8000/api/v1/docs`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (if enabled)

#### Option 3: Using Makefile

```bash
# Start full Docker environment
make docker-full

# Run locally
make run

# Run production server
make production

# View logs
make docker-logs
```

## 📖 Usage

### Web Interface

1. Open `http://localhost:8000` in your browser
2. Enter a stock symbol (e.g., `AAPL`, `TSLA`, `2800.HK`)
3. Select a time period (1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, max)
4. Click "Analyze" to start the analysis
5. View results with interactive charts and download CSV reports

### REST API

#### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

#### Start Analysis
```bash
curl -X POST http://localhost:8000/api/v1/analysis/analyze \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "period": "1y"}'
```

#### Get Analysis Results
```bash
curl http://localhost:8000/api/v1/analysis/1/results
```

#### API Documentation
Visit `http://localhost:8000/api/v1/docs` for interactive API documentation.

### Python API

```python
from trend_stock.main import UniversalStockAnalyzer

# Create analyzer
analyzer = UniversalStockAnalyzer('AAPL', '1y', './results')

# Run complete analysis
success = analyzer.run_complete_analysis()

# Access results
results = analyzer.get_results()
```

## 🎯 Supported Strategies

### 1. RSI (Relative Strength Index)
- **Entry**: RSI < 30 (oversold)
- **Exit**: RSI > 70 (overbought)
- **Parameters**: 14-period RSI

### 2. Moving Average Crossover
- **Entry**: Short MA crosses above Long MA (golden cross)
- **Exit**: Short MA crosses below Long MA (death cross)
- **Parameters**: 50-day and 200-day moving averages

### 3. Bollinger Bands
- **Entry**: Price touches lower band (oversold)
- **Exit**: Price touches upper band (overbought)
- **Parameters**: 20-period MA with 2 standard deviations

### 4. MACD (Moving Average Convergence Divergence)
- **Entry**: MACD line crosses above signal line
- **Exit**: MACD line crosses below signal line
- **Parameters**: 12, 26, 9 periods

## 📊 Performance Metrics

Each strategy analysis includes:

- **Total Return**: Percentage gain/loss
- **Excess Return**: Performance vs buy-and-hold
- **Sharpe Ratio**: Risk-adjusted return
- **Max Drawdown**: Largest peak-to-trough decline
- **Volatility**: Standard deviation of returns
- **Number of Trades**: Total buy/sell transactions
- **Win Rate**: Percentage of profitable trades
- **VaR/CVaR**: Value at Risk metrics
- **Sortino Ratio**: Downside risk-adjusted return
- **Calmar Ratio**: Return vs max drawdown

## 🏗️ Project Structure

```
trend_stock/
├── trend_stock/           # Main Python package
│   ├── api/              # REST API endpoints
│   │   └── v1/           # API version 1
│   ├── database/         # Database models and configuration
│   ├── strategies/       # Trading strategy implementations
│   ├── tasks/            # Celery background tasks
│   ├── utils/            # Utility functions
│   ├── monitoring/       # Monitoring and metrics
│   ├── app.py            # Main Flask application
│   └── main.py           # Core analysis engine
├── scripts/              # Utility scripts
├── tests/                # Test suite
├── docs/                 # Documentation
├── examples/             # Example scripts
├── templates/            # Web templates
├── config/               # Configuration files
├── alembic/              # Database migrations
├── docker-compose.yml    # Docker services
├── Dockerfile            # Docker image
└── requirements.txt      # Python dependencies
```

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/trend_stock
# Or leave unset to use SQLite

# Redis (for caching and Celery)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Application
SECRET_KEY=your-secret-key-here
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
PORT=8000

# Monitoring
SENTRY_DSN=your-sentry-dsn  # Optional

# API
ALLOWED_ORIGINS=*
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=60
```

### Database Setup

```bash
# Initialize database
python scripts/initialize_database.py

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Test specific component
python tests/test_all_functions.py

# Test with Docker services
docker-compose up -d
python tests/test_all_functions.py
```

## 🐳 Docker

### Services

- **web**: Web application (Flask)
- **postgres**: PostgreSQL database
- **redis**: Redis cache and message broker
- **celery_worker**: Background job worker
- **celery_beat**: Scheduled task scheduler
- **prometheus**: Metrics collection
- **grafana**: Metrics visualization (optional)

### Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild containers
docker-compose build --no-cache

# Execute commands in container
docker-compose exec web python scripts/initialize_database.py
```

## 📈 Monitoring

### Prometheus Metrics

Metrics are available at `http://localhost:9090/metrics`:
- HTTP request metrics
- Application info
- System health metrics

### Health Checks

```bash
# Basic health check
curl http://localhost:8000/api/v1/health

# Detailed health check
curl http://localhost:8000/api/v1/health/detailed
```

### Logging

Logs are stored in the `logs/` directory:
- `app.log`: General application logs
- `errors.log`: Error logs only

## 🔐 Security

- Environment-based configuration
- Secret key management
- CORS configuration
- Rate limiting
- Input validation
- SQL injection protection (SQLAlchemy ORM)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for detailed guidelines.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **yfinance**: Stock market data
- **pandas**: Data manipulation
- **plotly**: Interactive visualizations
- **Flask**: Web framework
- **Celery**: Background job processing
- **PostgreSQL**: Database
- **Redis**: Caching and message broker

## 📚 Documentation

- [API Documentation](docs/API.md)
- [Production Guide](docs/PRODUCTION.md)
- [Docker Setup](docs/DOCKER.md)
- [Testing Guide](docs/TESTING_GUIDE.md)
- [Project Structure](docs/PROJECT_STRUCTURE.md)

## 🐛 Troubleshooting

### Database Connection Issues

If you encounter database connection errors:
- Ensure PostgreSQL is running (if using PostgreSQL)
- Check `DATABASE_URL` environment variable
- Use SQLite for local testing (unset `DATABASE_URL`)

### Redis Connection Issues

If Redis is not available:
- The application will work without Redis (caching disabled)
- Background jobs require Redis
- Start Redis: `docker-compose up -d redis`

### Docker Build Timeout

If Docker builds timeout:
- This is a known macOS filesystem issue
- Try building in stages
- Or test locally with Docker services running

## 🚀 Roadmap

- [ ] Additional trading strategies
- [ ] Real-time data streaming
- [ ] Portfolio optimization
- [ ] Machine learning integration
- [ ] Mobile app
- [ ] Advanced charting features

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ for traders and developers**
