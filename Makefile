.PHONY: help setup test lint format typecheck clean run-cli run-server perft bench all

help:
	@echo "Available commands:"
	@echo "  make setup      - Install dependencies and setup development environment"
	@echo "  make test       - Run all tests"
	@echo "  make lint       - Run linting with ruff"
	@echo "  make format     - Format code with black"
	@echo "  make typecheck  - Run type checking with mypy"
	@echo "  make clean      - Remove build artifacts and cache"
	@echo "  make run-cli    - Run the chess engine CLI"
	@echo "  make run-uci    - Run the UCI interface"
	@echo "  make run-server - Run the FastAPI server"
	@echo "  make run-web    - Run the Next.js web UI"
	@echo "  make run-all    - Run both server and web UI"
	@echo "  make perft      - Run perft tests"
	@echo "  make bench      - Run performance benchmarks"
	@echo "  make all        - Run format, lint, typecheck, and test"

setup:
	pip3 install -r requirements.txt --quiet
	@echo "✅ Setup complete."

test:
	python3 -m pytest

lint:
	python3 -m ruff check engine/ server/ tests/

format:
	python3 -m black engine/ server/ tests/
	python3 -m ruff check --fix engine/ server/ tests/

typecheck:
	python3 -m mypy engine/ server/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .coverage htmlcov .mypy_cache .ruff_cache
	rm -rf dist build *.egg-info

run-cli:
	python3 -m engine.cli

run-uci:
	python3 -m engine.uci

run-server:
	python3 -m uvicorn server.main:app --reload --host 0.0.0.0 --port 8000

run-web:
	cd web && npm run dev

run-all:
	@echo "Starting backend server and web UI..."
	@make run-server &
	@sleep 2
	@make run-web

perft:
	python3 scripts/run_perft.py

bench:
	python3 scripts/bench_search.py

all: format lint typecheck test