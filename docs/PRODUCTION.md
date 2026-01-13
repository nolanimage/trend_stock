# Production Deployment Guide

This guide covers deploying the Stock Technical Analysis platform to production.

## Prerequisites

- Python 3.8+ or Docker
- Environment variables configured
- SSL/TLS certificates (for HTTPS)
- Reverse proxy (nginx recommended)

## Quick Start

### Using Docker (Recommended)

```bash
# Build production image
docker build -f Dockerfile.production -t trend-stock:latest .

# Run with docker-compose
docker-compose -f docker-compose.production.yml up -d

# Check logs
docker-compose -f docker-compose.production.yml logs -f
```

### Using Python Directly

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export ENVIRONMENT=production
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
export DEBUG=false

# Start application
python scripts/start_production.py
```

## Environment Configuration

### Required Variables

Create a `.env` file or set environment variables:

```bash
# Application
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=<generate-secure-key>

# Server
HOST=0.0.0.0
PORT=8000

# Security
ALLOWED_ORIGINS=https://yourdomain.com
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=60

# Logging
LOG_LEVEL=INFO
LOG_DIR=./logs
```

### Generating Secret Key

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Production Features

### 1. Structured Logging

- Logs to `./logs/app.log` (rotating, 10MB per file, 5 backups)
- Error logs to `./logs/errors.log`
- Console output for INFO level and above
- JSON-formatted logs for log aggregation systems

### 2. Health Checks

- `/health` - Basic health check
- `/health/detailed` - Detailed system metrics
- `/info` - Application information

### 3. Error Handling

- Custom exception handling
- Proper HTTP status codes
- Error logging with context
- User-friendly error messages

### 4. Security

- CORS configuration
- Rate limiting (configurable)
- Input validation
- Secret key management
- Non-root Docker user

### 5. Monitoring

- Request logging
- Performance metrics
- System health monitoring
- Dependency checks

## Deployment Options

### Option 1: Docker with nginx

```nginx
# nginx.conf
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Option 2: Systemd Service

Create `/etc/systemd/system/trend-stock.service`:

```ini
[Unit]
Description=Stock Technical Analysis Platform
After=network.target

[Service]
Type=simple
User=appuser
WorkingDirectory=/opt/trend-stock
Environment="ENVIRONMENT=production"
Environment="SECRET_KEY=your-secret-key"
ExecStart=/usr/bin/python3 /opt/trend-stock/scripts/start_production.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable trend-stock
sudo systemctl start trend-stock
sudo systemctl status trend-stock
```

### Option 3: Kubernetes

See `k8s/` directory for Kubernetes manifests.

## Performance Tuning

### Worker Configuration

```bash
export MAX_WORKERS=8  # Adjust based on CPU cores
export ENABLE_PARALLEL=true
export ENABLE_CACHING=true
```

### Rate Limiting

```bash
export RATE_LIMIT_PER_MINUTE=120  # Adjust based on needs
```

### Caching

Results are cached automatically. Cache directory: `./cache`

## Monitoring

### Health Check Endpoints

```bash
# Basic health
curl http://localhost:8000/health

# Detailed metrics
curl http://localhost:8000/health/detailed

# App info
curl http://localhost:8000/info
```

### Log Monitoring

```bash
# View logs
tail -f logs/app.log

# View errors
tail -f logs/errors.log

# Search logs
grep "ERROR" logs/app.log
```

## Backup and Recovery

### Important Directories

- `./results/` - Analysis results
- `./cache/` - Cached data (can be regenerated)
- `./logs/` - Application logs

### Backup Script

```bash
#!/bin/bash
BACKUP_DIR="/backups/trend-stock"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p "$BACKUP_DIR/$DATE"
cp -r results "$BACKUP_DIR/$DATE/"
cp -r cache "$BACKUP_DIR/$DATE/"

# Keep last 7 days
find "$BACKUP_DIR" -type d -mtime +7 -exec rm -rf {} +
```

## Troubleshooting

### Application Won't Start

1. Check configuration:
   ```bash
   python -c "from src.utils.env_config import config; print(config.validate())"
   ```

2. Check logs:
   ```bash
   tail -f logs/app.log
   ```

3. Verify dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### High Memory Usage

1. Reduce workers:
   ```bash
   export MAX_WORKERS=2
   ```

2. Disable caching (if not needed):
   ```bash
   export ENABLE_CACHING=false
   ```

### Rate Limiting Issues

1. Adjust rate limits:
   ```bash
   export RATE_LIMIT_PER_MINUTE=120
   ```

2. Disable if needed (not recommended):
   ```bash
   export RATE_LIMIT_ENABLED=false
   ```

## Security Checklist

- [ ] SECRET_KEY is set and secure
- [ ] DEBUG is set to false
- [ ] ALLOWED_ORIGINS is configured
- [ ] Rate limiting is enabled
- [ ] HTTPS is configured (via reverse proxy)
- [ ] Non-root user in Docker
- [ ] Logs don't contain sensitive data
- [ ] Environment variables are secure
- [ ] Dependencies are up to date

## Scaling

### Horizontal Scaling

Run multiple instances behind a load balancer:

```bash
# Instance 1
PORT=8000 python scripts/start_production.py

# Instance 2
PORT=8001 python scripts/start_production.py

# Instance 3
PORT=8002 python scripts/start_production.py
```

### Vertical Scaling

Increase resources:

```bash
export MAX_WORKERS=16
export API_TIMEOUT=600
```

## Support

For issues or questions:
- Check logs: `logs/app.log` and `logs/errors.log`
- Review health endpoint: `/health/detailed`
- Check system resources: `htop` or `docker stats`
