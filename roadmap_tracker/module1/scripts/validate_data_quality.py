import json
import sys
import logging
import duckdb
import pandas as pd
import great_expectations as gx
from pathlib import Path

# Structured JSON logging
logging.basicConfig(
    level=logging.INFO,
    format=json.dumps({
        "timestamp": "%(asctime)s",
        "level": "%(levelname)s", 
        "message": "%(message)s",
        "module": "data_quality"
    }),
    stream=sys.stdout
)
logger = logging.getLogger("data_quality")

def validate_raw_taxi():
    """Validate raw_taxi_trips by directly executing expectations."""
    try:
        project_root = Path(__file__).parent.parent
        suite_path = project_root / "expectations" / "raw_taxi_quality.json"
        
        if not suite_path.exists():
            logger.error("Expectation suite not found. Run init_gx.py first.")
            sys.exit(1)
        
        # Load suite config
        with open(suite_path) as f:
            suite_config = json.load(f)
        
        # Load data from DuckDB
        db_path = project_root / "data" / "taxi_trips.duckdb"
        con = duckdb.connect(str(db_path))
        df = con.execute("SELECT * FROM raw_taxi_trips").df()
        con.close()
        
        # Execute each expectation directly against the dataframe
        results = []
        for exp_dict in suite_config["expectations"]:
            exp_type = exp_dict["type"]
            kwargs = exp_dict.get("kwargs", {})
            
            try:
                if exp_type == "expect_column_values_to_not_be_null":
                    col = kwargs["column"]
                    null_count = df[col].isnull().sum()
                    success = null_count == 0
                    results.append({"type": exp_type, "success": success, "detail": f"{col}: {null_count} nulls"})
                    
                elif exp_type == "expect_column_values_to_be_between":
                    col = kwargs["column"]
                    min_val = kwargs.get("min_value")
                    max_val = kwargs.get("max_value")
                    mask = (df[col] >= min_val) & (df[col] <= max_val)
                    unexpected = (~mask).sum()
                    success = unexpected == 0
                    results.append({"type": exp_type, "success": success, "detail": f"{col}: {unexpected} out-of-range"})
                    
                elif exp_type == "expect_table_row_count_to_be_between":
                    min_rows = kwargs.get("min_value", 0)
                    row_count = len(df)
                    success = row_count >= min_rows
                    results.append({"type": exp_type, "success": success, "detail": f"Rows: {row_count} (min: {min_rows})"})
                    
                else:
                    logger.warning(f"Skipping unknown expectation: {exp_type}")
                    
            except Exception as e:
                results.append({"type": exp_type, "success": False, "detail": str(e)})
        
        # Determine overall success
        all_success = all(r["success"] for r in results)
        logger.info(json.dumps({"validation_success": all_success}))
        
        if not all_success:
            failed = [r for r in results if not r["success"]]
            logger.error(f"Failed checks: {failed}")
            sys.exit(1)
        else:
            logger.info("All data quality checks passed")
            
    except Exception as e:
        logger.error(f"GX validation error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    validate_raw_taxi()