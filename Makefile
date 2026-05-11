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

generate-batch:
	uv run generate-retail-data batch \
		--output-dir data/local_raw \
		--start-date 2026-01-01 \
		--end-date 2026-01-07 \
		--customers 1000 \
		--products 250 \
		--orders 5000

spark-smoke:
	docker exec -it retail-spark-master /opt/spark/bin/spark-submit \
		--master spark://spark-master:7077 \
		--conf spark.driver.extraJavaOptions="-Divy.cache.dir=/tmp -Divy.home=/tmp" \
		--conf spark.executorEnv.PYTHONPATH=/opt/project/src \
		--conf spark.driverEnv.PYTHONPATH=/opt/project/src \
		/opt/project/src/retail_lakehouse/jobs/bronze_ingest.py