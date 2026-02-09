.PHONY: run seed test lint format clean docker-up docker-down install dev-install

install:
	pip install -e .

dev-install:
	pip install -e ".[dev]"
	pre-commit install

run: seed
	streamlit run src/dashboard/app.py

seed:
	python -m dashboard.database.seed

test:
	pytest tests/ -v

lint:
	ruff check src/ tests/
	ruff format --check src/ tests/

format:
	ruff check --fix src/ tests/
	ruff format src/ tests/

clean:
	rm -f data/warehouse.duckdb data/warehouse.duckdb.wal
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache .mypy_cache

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down
