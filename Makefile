.PHONY: setup test run clean ingest

setup:
	pip install -r requirements.txt

test:
	pytest tests/

run:
	docker-compose up --build

ingest:
	python3 -m src.ingest.ingest_data

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
