import duckdb
from pathlib import Path

# Configuration
DB_FILE = Path("data/taxi_trips.duckdb")
SQL_FILE = Path("tests/quality_checks.sql")

def run_checks():
    """Execute SQL quality checks and display results"""
    
    if not DB_FILE.exists():
        print(f"❌ Database not found: {DB_FILE}")
        return
    
    if not SQL_FILE.exists():
        print(f"❌ SQL file not found: {SQL_FILE}")
        return
    
    # Read SQL file
    sql_content = SQL_FILE.read_text()
    
    # Split into individual checks (separated by semicolons)
    checks = [check.strip() for check in sql_content.split(';') if check.strip() and not check.strip().startswith('--')]
    
    # Connect to DuckDB
    print(f"🔍 Running quality checks on {DB_FILE}...\n")
    con = duckdb.connect(str(DB_FILE), read_only=True)
    
    try:
        all_passed = True
        
        for i, check_sql in enumerate(checks, 1):
            # Skip empty or comment-only blocks
            if not check_sql or all(line.strip().startswith('--') for line in check_sql.split('\n')):
                continue
                
            try:
                result = con.execute(check_sql).fetchone()
                check_name = result[0]
                value = result[1]
                status = result[2]
                
                status_icon = "✅" if status == "PASS" else "❌"
                print(f"{status_icon} Check {i}: {check_name}")
                print(f"   Value: {value:,}" if isinstance(value, int) else f"   Value: {value}")
                print(f"   Status: {status}\n")
                
                if status == "FAIL":
                    all_passed = False
                    
            except Exception as e:
                print(f"❌ Check {i} failed with error: {e}\n")
                all_passed = False
        
        # Summary
        print("=" * 50)
        if all_passed:
            print("🎉 ALL QUALITY CHECKS PASSED!")
        else:
            print("⚠️  SOME CHECKS FAILED - Review data quality")
        print("=" * 50)
        
    finally:
        con.close()

if __name__ == "__main__":
    run_checks()