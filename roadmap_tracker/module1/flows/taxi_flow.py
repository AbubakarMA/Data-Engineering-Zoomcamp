from asyncio.log import logger

from prefect import flow, task
import duckdb
import requests
import time
from pathlib import Path

# Configuration
DATA_DIR = Path("data")
DB_FILE = DATA_DIR / "taxi_trips.duckdb"

@task(retries=3, retry_delay_seconds=5, name="Download Data")
def download_file(url: str, filename: str) -> Path:
    """
    Task 1: Download file. 
    Retries are handled by Prefect if this fails.
    """
    filepath = DATA_DIR / filename
    
    # Idempotency: We overwrite the file if it exists to ensure fresh data
    print(f"⬇️ Downloading {filename}...")
    response = requests.get(url, stream=True)
    response.raise_for_status() # This will trigger a retry if 404/500
    
    with open(filepath, 'wb') as f:
        for chunk in response.iter_content(8192):
            f.write(chunk)
            
    return filepath

@task(name="Load to DuckDB")
def load_to_duckdb(taxi_path: Path, zone_path: Path, month: str):
    """
    Task 2: Load data.
    Idempotency: Uses CREATE OR REPLACE to ensure no duplicates on rerun.
    """
    print(f"🚀 Loading {month} data into DuckDB...")
    con = duckdb.connect(str(DB_FILE))
    
    # We create a specific table for the month to simulate historical tracking
    table_name = f"taxi_trips_{month.replace('-', '_')}"
    
    # CREATE OR REPLACE ensures that if we rerun this, we don't get duplicates
    con.execute(f"""
        CREATE OR REPLACE TABLE {table_name} AS 
        SELECT * FROM read_parquet('{taxi_path}')
    """)
    
    # Update the main view for latest data
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_taxi_trips AS 
        SELECT * FROM {table_name}
    """)
    
    count = con.execute(f"SELECT count(*) FROM {table_name}").fetchone()[0]
    print(f"✅ Loaded {count:,} rows into {table_name}")
    con.close()

@flow(name="nyc-taxi-ingestion", log_prints=True)
def taxi_ingestion_flow(month: str = "2024-01"):
    """
    Main Flow: Orchestrates the tasks.
    Schedule: Designed to run monthly.
    """
    # Dynamic URLs based on the month parameter
    base_url = "https://d37ci6vzurychx.cloudfront.net/trip-data"
    taxi_url = f"{base_url}/yellow_tripdata_{month}.parquet"
    zone_url = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
    
    # Define Dependencies: Load depends on Downloads
    taxi_file = download_file(taxi_url, f"yellow_tripdata_{month}.parquet")
    zone_file = download_file(zone_url, "taxi_zone_lookup.csv")
    
    # Pass results to next task
    load_to_duckdb(taxi_file, zone_file, month)

#if __name__ == "__main__":
    # Default execution
    #taxi_ingestion_flow()

#if __name__ == "__main__":
    # Intentionally bad month to cause 404 error
   # taxi_ingestion_flow(month="2024-13") 

if __name__ == "__main__":
    # Backfill February
    taxi_ingestion_flow(month="2024-02") 

@task(name="Validate Data Quality")
def validate_quality():
    """Run Great Expectations checks on newly loaded data."""
    import subprocess
    from pathlib import Path
    
    project_root = Path(__file__).parent.parent
    result = subprocess.run(
        ["uv", "run", "python", "scripts/validate_data_quality.py"],
        capture_output=True, text=True, cwd=str(project_root)
    )
    
    if result.returncode != 0:
        raise ValueError(f"Data quality check failed:\n{result.stderr}")
    
    logger.info("✅ All data quality checks passed")

@flow(name="nyc-taxi-ingestion")
def taxi_ingestion_flow(month: str = "2024-01"):
    taxi_file = download_file(...)
    zone_file = download_file(...)
    load_to_duckdb(taxi_file, zone_file, month)
    validate_quality()  # ← Quality gate blocks bad data from reaching marts