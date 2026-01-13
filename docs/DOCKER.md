# Docker Guide

Complete guide for running the Stock Technical Analysis Platform with Docker.

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Start the application
docker-compose up

# Or run in background
docker-compose up -d

# Stop the application
docker-compose down
```

### Using Docker Directly

```bash
# Build the image
docker build -t stock-analysis .

# Run the container
docker run -p 8000:8000 stock-analysis

# Run with custom port
docker run -p 3000:8000 stock-analysis
```

## Docker Compose Configuration

The `docker-compose.yml` file includes:
- Web service on port 8000
- Volume mounts for results and cache
- Environment variable configuration

## Environment Variables

Create a `.env` file or set environment variables:

```bash
WEB_PORT=8000
CACHE_DIR=./cache
RESULTS_DIR=./results
```

## Building Custom Images

```bash
# Build with no cache
docker build --no-cache -t stock-analysis .

# Build with specific tag
docker build -t stock-analysis:v1.0.0 .
```

## Troubleshooting

### Port Already in Use
```bash
# Use a different port
docker run -p 3000:8000 stock-analysis
```

### Permission Issues
```bash
# Fix volume permissions
sudo chown -R $USER:$USER results/ cache/
```

### Container Won't Start
```bash
# Check logs
docker-compose logs

# Rebuild
docker-compose build --no-cache
```

## Production Deployment

For production, consider:
- Using a reverse proxy (nginx)
- Setting up SSL/TLS
- Using environment variables for secrets
- Implementing health checks
- Setting resource limits
