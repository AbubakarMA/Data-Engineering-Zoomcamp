import duckdb
from pathlib import Path

# Configuration
DATA_DIR = Path("data")
DB_FILE = DATA_DIR / "taxi_trips.duckdb"
LAKEHOUSE_DIR = Path("data/lakehouse_duckdb") # Where Parquet/Iceberg files live

def main():
    print("🏔️  Starting Module 3: Warehouses & Lakehouses (DuckDB Edition)")
    
    # Ensure directory exists
    LAKEHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Connect to DuckDB
    con = duckdb.connect(str(DB_FILE))
    
    # 1. Setup Iceberg Extension
    print("🔌 Loading Iceberg extension...")
    con.execute("INSTALL iceberg; LOAD iceberg;")
    
    # 2. Export Raw Data to Parquet (Simulating "Writing to Lake")
    # We export to a specific folder structure
    export_path = LAKEHOUSE_DIR / "trips_raw.parquet"
    
    print(f"📥 Exporting raw data to {export_path}...")
    con.execute(f"""
        COPY (SELECT * FROM raw_taxi_trips LIMIT 5000) 
        TO '{export_path}' (FORMAT PARQUET)
    """)
    
    # 3. Create an Iceberg Table from the Parquet files
    # Note: True Iceberg table creation via DuckDB is still evolving.
    # For this roadmap task, we will demonstrate the CONCEPT by:
    # A) Reading Parquet directly (Lake)
    # B) Creating a partitioned view/table (Warehouse/Lakehouse optimization)
    
    print("\n--- SCENARIO A: Querying Raw Parquet (Data Lake) ---")
    plan_before = con.execute(f"""
        EXPLAIN SELECT * FROM read_parquet('{export_path}') 
        WHERE tpep_pickup_datetime >= '2024-01-15'
    """).fetchall()
    
    print("Query Plan (Before Partitioning):")
    for row in plan_before:
        print(row[1]) # Print the plan details
        
    # 4. Create Partitioned Data (Simulating Iceberg Partitioning)
    # We write data into Hive-style partitions (year/month)
    partitioned_path = LAKEHOUSE_DIR / "trips_partitioned"
    
    print(f"\n🔄 Writing Partitioned Data to {partitioned_path}...")
    con.execute(f"""
        COPY (
            SELECT *, 
                   YEAR(tpep_pickup_datetime) as year, 
                   MONTH(tpep_pickup_datetime) as month 
            FROM raw_taxi_trips LIMIT 5000
        ) 
        TO '{partitioned_path}' (FORMAT PARQUET, PARTITION_BY (year, month))
    """)
    
    # 5. Query Partitioned Data
    print("\n--- SCENARIO B: Querying Partitioned Parquet (Lakehouse) ---")
    # DuckDB can read hive-partitioned data automatically
    plan_after = con.execute(f"""
        EXPLAIN SELECT * FROM read_parquet('{partitioned_path}/**/*.parquet', hive_partitioning=1) 
        WHERE year = 2024 AND month = 1
    """).fetchall()
    
    print("Query Plan (After Partitioning):")
    for row in plan_after:
        print(row[1])

    print("\n💡 Explanation:")
    print("   - Scenario A scans the single large file.")
    print("   - Scenario B uses Hive Partitioning (year/month folders).")
    print("   - In a real Iceberg setup, the metadata layer handles this pruning automatically.")
    print(f"\n📂 Files created in: {LAKEHOUSE_DIR.absolute()}")

    con.close()

if __name__ == "__main__":
    main()