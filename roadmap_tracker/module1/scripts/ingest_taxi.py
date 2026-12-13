import logging
import json
import sys
import duckdb
import requests
import time
from pathlib import Path

# --- Structured JSON Logging Configuration ---
class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }
        return json.dumps(log_entry)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JSONFormatter())
logger = logging.getLogger("taxi_ingestion")
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# --- Configuration ---
DATA_DIR = Path("data")
DB_FILE = DATA_DIR / "taxi_trips.duckdb"
TAXI_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"
ZONE_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"


def download_file(url: str, filename: str, max_retries: int = 3) -> Path:
    """Download file with retries."""
    filepath = DATA_DIR / filename
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for attempt in range(max_retries):
        try:
            logger.info(f"Downloading {filename} (attempt {attempt + 1}/{max_retries})")
            response = requests.get(url, stream=True)
            response.raise_for_status()

            with open(filepath, "wb") as f:
                for chunk in response.iter_content(8192):
                    f.write(chunk)

            logger.info(f"Successfully saved {filename}")
            return filepath

        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed for {filename}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise


def load_to_duckdb(taxi_path: Path, zone_path: Path):
    """Load parquet and CSV into DuckDB tables."""
    logger.info(f"Loading data into {DB_FILE}")
    con = duckdb.connect(str(DB_FILE))

    # Load taxi trips
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_taxi_trips AS 
        SELECT * FROM read_parquet('{taxi_path}')
    """)
    trips_count = con.execute("SELECT count(*) FROM raw_taxi_trips").fetchone()[0]
    logger.info(f"Loaded {trips_count:,} rows into raw_taxi_trips")

    # Load zone lookup
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_taxi_zones AS 
        SELECT * FROM read_csv_auto('{zone_path}')
    """)
    zones_count = con.execute("SELECT count(*) FROM raw_taxi_zones").fetchone()[0]
    logger.info(f"Loaded {zones_count:,} rows into raw_taxi_zones")

    con.close()
    logger.info("Ingestion complete")


def main():
    """Main ingestion pipeline."""
    try:
        taxi_file = download_file(TAXI_URL, "yellow_tripdata_2024-01.parquet")
        zone_file = download_file(ZONE_URL, "taxi_zone_lookup.csv")
        load_to_duckdb(taxi_file, zone_file)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()