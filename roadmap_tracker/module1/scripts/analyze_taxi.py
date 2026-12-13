import duckdb
from pathlib import Path

# Path to your existing database
DB_PATH = Path("data/taxi_trips.duckdb")
SQL_PATH = Path("scripts/analyze_taxi.sql")

def main():
    if not DB_PATH.exists():
        print(f"❌ Database not found at {DB_PATH}. Run ingest_taxi.py first.")
        return

    # Connect to the EXISTING database file
    con = duckdb.connect(str(DB_PATH), read_only=True)
    
    try:
        # Read the SQL query
        query = SQL_PATH.read_text()
        
        print("🔍 Running analysis: Joins, Aggregations, and Window Functions...")
        print("-" * 50)
        
        # Execute and print as a table
        result = con.sql(query)
        print(result.df())
        
    except Exception as e:
        print(f"❌ Error running query: {e}")
    finally:
        con.close()

if __name__ == "__main__":
    main()