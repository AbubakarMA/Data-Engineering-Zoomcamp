FROM python:3.14-slim AS base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc curl && rm -rf /var/lib/apt/lists/*

# Copy uv installer
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy project files
COPY pyproject.toml uv.lock ./
COPY scripts/ ./scripts/
COPY flows/ ./flows/
COPY taxi_analytics/ ./taxi_analytics/
COPY data/taxi_trips.duckdb ./data/taxi_trips.duckdb

# Install dependencies
RUN uv sync --frozen --no-dev

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PREFECT_HOME=/app/prefect
ENV DBT_PROFILES_DIR=/app/taxi_analytics

# Expose Prefect UI port
EXPOSE 4200

# Default command: Run ingestion flow then dbt
CMD ["uv", "run", "python", "-c", "\
    import subprocess, sys; \
    subprocess.run([sys.executable, 'flows/taxi_flow.py'], check=True); \
    subprocess.run(['uv', 'run', 'dbt', 'run', '--profiles-dir', 'taxi_analytics'], cwd='.', check=True); \
    subprocess.run(['uv', 'run', 'dbt', 'test', '--profiles-dir', 'taxi_analytics'], cwd='.', check=True) \
    "]