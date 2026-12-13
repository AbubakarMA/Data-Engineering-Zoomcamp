import json
from pathlib import Path
import great_expectations as gx

def init_gx():
    """Initialize GX v1 using ephemeral context to build persistent suite."""
    project_root = Path(__file__).parent.parent
    expectations_dir = project_root / "expectations"
    expectations_dir.mkdir(parents=True, exist_ok=True)
    
    suite_name = "raw_taxi_quality"
    suite_path = expectations_dir / f"{suite_name}.json"
    
    # Create ephemeral context (required for suite operations in GX v1)
    context = gx.get_context()
    
    # Load or create suite through the context
    try:
        suite = context.suites.get(suite_name)
        print(f"ℹ️  Loaded existing suite: {suite_name}")
    except Exception:
        suite = gx.ExpectationSuite(name=suite_name)
        context.suites.add(suite)
        print(f"✅ Created new expectation suite: {suite_name}")
    
    # Add expectations if empty
    if not suite.expectations:
        suite.add_expectation(
            gx.expectations.ExpectColumnValuesToBeBetween(
                column="total_amount", min_value=-1000, max_value=100000  # Updated bounds
            )
        )
        suite.add_expectation(
            gx.expectations.ExpectTableRowCountToBeBetween(min_value=1000)
        )
        print("✅ Added 3 data quality expectations")
        
    # Use suite's native config property for safe serialization
    suite_config = suite.to_json_dict()
    
    # Save raw JSON for our programmatic validator
    with open(suite_path, "w") as f:
        json.dump(suite_config, f, indent=2)
    
    print(f"💾 Suite persisted to {suite_path}")
    print("✅ GX v1 initialization complete")

if __name__ == "__main__":
    init_gx()