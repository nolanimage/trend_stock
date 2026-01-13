# API Documentation

Complete API reference for the Stock Technical Analysis Platform.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. For production deployments, consider adding API keys or OAuth.

## Endpoints

### Health Check

#### GET `/health`

Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00"
}
```

#### GET `/health/detailed`

Detailed health check with system metrics.

**Response:**
```json
{
  "app": {
    "name": "Stock Technical Analysis",
    "version": "1.0.0",
    "environment": "production",
    "debug": false,
    "features": {
      "caching": true,
      "parallel_processing": true,
      "rate_limiting": true
    }
  },
  "system": {
    "status": "healthy",
    "timestamp": "2024-01-01T12:00:00",
    "memory_mb": 256.5,
    "cpu_percent": 2.3,
    "disk_usage": {
      "results": {
        "total_gb": 100.0,
        "used_gb": 10.5,
        "free_gb": 89.5,
        "percent": 10.5
      }
    }
  },
  "dependencies": {
    "status": "ok",
    "dependencies": {
      "pandas": true,
      "numpy": true,
      "yfinance": true,
      "plotly": true,
      "flask": true
    }
  }
}
```

#### GET `/info`

Application information.

**Response:**
```json
{
  "name": "Stock Technical Analysis",
  "version": "1.0.0",
  "environment": "production",
  "debug": false,
  "features": {
    "caching": true,
    "parallel_processing": true,
    "rate_limiting": true
  }
}
```

### Stock Analysis

#### POST `/analyze`

Start a stock analysis.

**Request Body:**
```json
{
  "symbol": "AAPL",
  "period": "2y"
}
```

**Parameters:**
- `symbol` (string, required): Stock symbol (e.g., "AAPL", "TSLA", "BTC-USD")
- `period` (string, optional): Time period. Options: "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max". Default: "2y"

**Response:**
```json
{
  "message": "Analysis started for AAPL",
  "analysis_id": "AAPL_2y",
  "status": "running"
}
```

**Status Codes:**
- `200`: Analysis started successfully
- `400`: Invalid input or analysis already running
- `429`: Rate limit exceeded

#### GET `/status/<analysis_id>`

Get analysis status and results.

**Parameters:**
- `analysis_id` (string): Analysis ID returned from `/analyze`

**Response (Running):**
```json
{
  "status": "running"
}
```

**Response (Completed):**
```json
{
  "status": "completed",
  "results": {
    "symbol": "AAPL",
    "period": "2y",
    "timestamp": "2024-01-01T12:00:00",
    "results": {
      "RSI": {
        "total_return": 63.22,
        "excess_return": 57.08,
        "sharpe_ratio": 1.307,
        "max_drawdown": -11.25,
        "num_trades": 18,
        "trade_history": [...]
      },
      "Moving_Average": {...},
      "Bollinger_Bands": {...},
      "MACD": {...}
    }
  }
}
```

**Response (Failed):**
```json
{
  "status": "failed",
  "error": "Error message here"
}
```

#### GET `/chart/<analysis_id>/<strategy_name>`

Get interactive chart data for a strategy.

**Parameters:**
- `analysis_id` (string): Analysis ID
- `strategy_name` (string): Strategy name (RSI, Moving_Average, Bollinger_Bands, MACD)

**Response:**
```json
{
  "chart": "{...plotly JSON...}"
}
```

**Status Codes:**
- `200`: Chart data returned
- `404`: Analysis or strategy not found
- `500`: Chart generation failed

#### GET `/download/<analysis_id>`

Download analysis results as CSV.

**Parameters:**
- `analysis_id` (string): Analysis ID

**Response:**
- CSV file download

**Status Codes:**
- `200`: File downloaded
- `404`: Analysis not found

## Error Responses

All errors follow this format:

```json
{
  "error": "Error message",
  "error_code": "ERROR_CODE",
  "status": "error"
}
```

### Error Codes

- `VALIDATION_ERROR` (400): Input validation failed
- `SYMBOL_NOT_FOUND` (404): Stock symbol not found
- `DATA_FETCH_ERROR` (503): Failed to fetch stock data
- `ANALYSIS_ERROR` (500): Analysis execution failed
- `RATE_LIMIT_EXCEEDED` (429): Too many requests
- `CONFIGURATION_ERROR` (500): Configuration issue
- `INTERNAL_ERROR` (500): Unexpected server error

## Rate Limiting

- Default: 60 requests per minute per IP
- Configurable via `RATE_LIMIT_PER_MINUTE` environment variable
- Rate limit headers:
  - `X-RateLimit-Limit`: Maximum requests
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Reset time (Unix timestamp)

## Examples

### Python

```python
import requests

# Start analysis
response = requests.post('http://localhost:8000/analyze', json={
    'symbol': 'AAPL',
    'period': '2y'
})
data = response.json()
analysis_id = data['analysis_id']

# Check status
import time
while True:
    response = requests.get(f'http://localhost:8000/status/{analysis_id}')
    status_data = response.json()
    
    if status_data['status'] == 'completed':
        results = status_data['results']
        print(f"RSI Return: {results['results']['RSI']['total_return']}%")
        break
    elif status_data['status'] == 'failed':
        print(f"Error: {status_data['error']}")
        break
    
    time.sleep(3)
```

### cURL

```bash
# Start analysis
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "period": "2y"}'

# Check status
curl http://localhost:8000/status/AAPL_2y

# Download results
curl http://localhost:8000/download/AAPL_2y -o results.csv
```

### JavaScript

```javascript
// Start analysis
const response = await fetch('http://localhost:8000/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ symbol: 'AAPL', period: '2y' })
});

const { analysis_id } = await response.json();

// Poll for results
const checkStatus = async () => {
  const res = await fetch(`http://localhost:8000/status/${analysis_id}`);
  const data = await res.json();
  
  if (data.status === 'completed') {
    console.log('Results:', data.results);
  } else if (data.status === 'running') {
    setTimeout(checkStatus, 3000);
  }
};

checkStatus();
```

## Best Practices

1. **Polling**: Check status every 3-5 seconds
2. **Timeout**: Set a maximum wait time (e.g., 5 minutes)
3. **Error Handling**: Always check for error responses
4. **Rate Limiting**: Respect rate limits and implement exponential backoff
5. **Caching**: Cache results locally to avoid redundant requests

## WebSocket Support (Future)

WebSocket support for real-time status updates is planned for future releases.
