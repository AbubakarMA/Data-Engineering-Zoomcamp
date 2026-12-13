# NYC Taxi Data Pipeline - Modules 1-6

## Prerequisites

- Python 3.9+
- [uv](https://docs.astral.sh/uv/) package manager

## Quick Start

```bash
git clone https://github.com/AbubakarMA/Data-Engineering-Zoomcamp.git
cd Data-Engineering-Zoomcamp/roadmap_tracker/module1
uv sync

# Run full pipeline locally
uv run python scripts/ingest_taxi.py       # Structured JSON logs to stdout
uv run python flows/taxi_flow.py           # Prefect orchestration
cd taxi_analytics && uv run dbt run --profiles-dir . && uv run dbt test --profiles-dir .
```
