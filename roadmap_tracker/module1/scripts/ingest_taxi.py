import duckdb
import requests
import os
import time
from pathlib import Path

# --- Configuration ---
DATA_DIR = Path("data")
DB_FILE = DATA_DIR / "taxi_trips.duckdb"

# URLs for January 2024 Yellow Taxi data
TAXI_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"
ZONE_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"

def download_file(url, filename):
    """Downloads a file with simple retry logic."""
    filepath = DATA_DIR / filename
    
    # Skip if already downloaded
    if filepath.exists():
        print(f"✅ {filename} already exists. Skipping download.")
        return filepath

    print(f"⬇️  Downloading {filename}...")
    
    # Retry logic (Module 1 Requirement)
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()  # Fail on 404/500 errors
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"✅ Saved {filename}")
            return filepath
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"⏳ Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise Exception(f"Failed to download {filename} after {max_retries} attempts.")

def main():
    # 1. Setup Directory
    DATA_DIR.mkdir(exist_ok=True)
    
    # 2. Download Data (Ingestion)
    taxi_path = download_file(TAXI_URL, "yellow_tripdata_2024-01.parquet")
    zone_path = download_file(ZONE_URL, "taxi_zone_lookup.csv")
    
    # 3. Load into DuckDB
    print(f"\n🚀 Loading data into {DB_FILE}...")
    
    # Connect to DuckDB (creates file if it doesn't exist)
    con = duckdb.connect(str(DB_FILE))
    
    # Load Taxi Trips
    # We use CREATE OR REPLACE to ensure idempotency (safe to rerun)
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_taxi_trips AS 
        SELECT * FROM read_parquet('{taxi_path}')
    """)
    
    # Load Zone Lookup
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_taxi_zones AS 
        SELECT * FROM read_csv_auto('{zone_path}')
    """)
    
    # 4. Basic Validation (Row Counts)
    taxi_count = con.execute("SELECT count(*) FROM raw_taxi_trips").fetchone()[0]
    zone_count = con.execute("SELECT count(*) FROM raw_taxi_zones").fetchone()[0]
    
    print("\n--- Ingestion Complete ---")
    print(f"🚕 Taxi Trips: {taxi_count:,} rows")
    print(f"📍 Zones:      {zone_count:,} rows")
    print(f"💾 Database:   {DB_FILE.absolute()}")
    
    con.close()

if __name__ == "__main__":
    main()