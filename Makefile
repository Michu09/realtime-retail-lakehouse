.PHONY: setup build up down restart logs ps format lint test generate-batch spark-smoke

setup:
	cp -n .env.example .env || true
	uv venv
	uv sync --all-extras

build:
	docker compose --env-file .env build

up:
	docker compose --env-file .env up -d

down:
	docker compose --env-file .env down

restart:
	docker compose --env-file .env down
	docker compose --env-file .env up -d

logs:
	docker compose --env-file .env logs -f

ps:
	docker compose --env-file .env ps

format:
	uv run ruff format .

check:
	uv run ruff check .

test:
	uv run pytest


spark-smoke:
	docker exec -it retail-spark-master /opt/spark/bin/spark-submit \
		--master spark://spark-master:7077 \
		--conf spark.driver.extraJavaOptions="-Divy.cache.dir=/tmp -Divy.home=/tmp" \
		--conf spark.executorEnv.PYTHONPATH=/opt/project/src \
		--conf spark.driverEnv.PYTHONPATH=/opt/project/src \
		/opt/project/src/retail_lakehouse/jobs/bronze_ingest.py

clean-raw:
	rm -rf data/local_raw/*

generate-small:

	uv run generate-retail-data batch \
		--output-dir data/local_raw \
		--start-date 2026-01-01 \
		--end-date 2026-01-02 \
		--customers 50 \
		--products 20 \
		--orders 100 \
		--clickstream-events 500 \
		--inventory-events 50

generate-medium:

	uv run generate-retail-data batch \
		--output-dir data/local_raw \
		--start-date 2026-01-01 \
		--end-date 2026-01-07 \
		--customers 1000 \
		--products 250 \
		--orders 5000 \
		--clickstream-events 20000 \
		--inventory-events 1000

generate-large:

	uv run generate-retail-data batch \
		--output-dir data/local_raw \
		--start-date 2026-01-01 \
		--end-date 2026-01-31 \
		--customers 10000 \
		--products 1000 \
		--orders 100000 \
		--clickstream-events 500000 \
		--inventory-events 20000

inspect-raw:

	find data/local_raw -type f