.PHONY: help install dev-install test lint format clean run production docker-build docker-run docker-full init-db migrate

help:
	@echo "Available commands:"
	@echo "  make install          - Install production dependencies"
	@echo "  make dev-install      - Install development dependencies"
	@echo "  make test             - Run tests"
	@echo "  make lint             - Run linters"
	@echo "  make format           - Format code with black"
	@echo "  make clean            - Clean build artifacts"
	@echo "  make run              - Run development server"
	@echo "  make production       - Run production server"
	@echo "  make docker-full      - Start full Docker environment"
	@echo "  make init-db          - Initialize database"
	@echo "  make migrate          - Run database migrations"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install

test:
	pytest --cov=. --cov-report=html --cov-report=term

lint:
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	mypy . --ignore-missing-imports || true

format:
	black .

clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf dist
	rm -rf build

run:
	python -m trend_stock

production:
	python scripts/start_production.py

docker-full:
	docker-compose up -d
	@echo "Waiting for services to start..."
	@sleep 10
	@echo "Initializing database..."
	docker-compose exec -T web python scripts/initialize_database.py || true
	@echo "✅ Services started!"
	@echo "Web: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/api/v1/docs"
	@echo "Grafana: http://localhost:3000"

docker-stop:
	docker-compose down

docker-logs:
	docker-compose logs -f

init-db:
	python scripts/initialize_database.py

migrate:
	python scripts/migrate_database.py

docker-build:
	docker build -f Dockerfile -t trend-stock:latest .

docker-run:
	docker run -p 8000:8000 trend-stock:latest
