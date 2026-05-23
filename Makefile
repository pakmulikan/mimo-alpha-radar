.PHONY: install dev test lint type-check clean docker-build docker-up run

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=src/radar --cov-report=term-missing

lint:
	ruff check src/ tests/

type-check:
	mypy src/

format:
	ruff format src/ tests/

clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache htmlcov .coverage dist build *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +

docker-build:
	docker build -t mimo-alpha-radar .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

run:
	python -m radar.main

serve:
	uvicorn radar.api:app --host 0.0.0.0 --port 8000 --reload

all: lint type-check test
