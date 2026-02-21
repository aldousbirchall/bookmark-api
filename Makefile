.PHONY: install test lint run

install:
	pip install -r requirements.txt

test:
	python -m pytest tests/ -v

lint:
	python -m ruff check src/ tests/

run:
	uvicorn src.app.main:app --reload
