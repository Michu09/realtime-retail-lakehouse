# Realtime Retail Lakehouse

End-to-end data engineering learning project built with Apache Spark, Apache Airflow 3.0, MinIO, PostgreSQL, Docker Compose, uv, and Ruff.

## Project goal

This project simulates a retail data platform that ingests synthetic e-commerce data, processes it through bronze, silver, and gold layers with Spark, orchestrates workflows with Airflow, stores lake data in MinIO, and serves analytics tables through PostgreSQL.

## Local stack

- Apache Spark
- Apache Airflow 3.0
- MinIO
- PostgreSQL
- Docker Compose
- uv
- Ruff

## Start local environment

```bash
cp .env.example .env
uv sync --all-extras
docker compose --env-file .env build
docker compose --env-file .env up -d