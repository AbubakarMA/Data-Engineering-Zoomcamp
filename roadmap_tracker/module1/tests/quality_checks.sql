-- ============================================
-- MODULE 1: SQL QUALITY CHECKS
-- Database: data/taxi_trips.duckdb
-- Table: raw_taxi_trips
-- ============================================

-- CHECK 1: Row Count Validation
-- Expectation: Should return ~3,066,766 rows for Jan 2024 yellow taxi data
SELECT 
    'row_count' AS check_name,
    COUNT(*) AS actual_value,
    CASE 
        WHEN COUNT(*) > 0 THEN 'PASS' 
        ELSE 'FAIL' 
    END AS status
FROM raw_taxi_trips;

-- CHECK 2: Null Check on Critical Columns
-- Expectation: Should return 0 nulls in vendorid, tpep_pickup_datetime, tpep_dropoff_datetime, total_amount
SELECT 
    'null_check_critical_columns' AS check_name,
    SUM(
        CASE WHEN vendorid IS NULL THEN 1 ELSE 0 END +
        CASE WHEN tpep_pickup_datetime IS NULL THEN 1 ELSE 0 END +
        CASE WHEN tpep_dropoff_datetime IS NULL THEN 1 ELSE 0 END +
        CASE WHEN total_amount IS NULL THEN 1 ELSE 0 END
    ) AS null_count,
    CASE 
        WHEN SUM(
            CASE WHEN vendorid IS NULL THEN 1 ELSE 0 END +
            CASE WHEN tpep_pickup_datetime IS NULL THEN 1 ELSE 0 END +
            CASE WHEN tpep_dropoff_datetime IS NULL THEN 1 ELSE 0 END +
            CASE WHEN total_amount IS NULL THEN 1 ELSE 0 END
        ) = 0 THEN 'PASS' 
        ELSE 'FAIL' 
    END AS status
FROM raw_taxi_trips;

-- CHECK 3: Duplicate Check
-- Expectation: Should return 0 duplicate trips based on unique combination of pickup time, dropoff time, and location IDs
SELECT 
    'duplicate_check' AS check_name,
    COUNT(*) - COUNT(DISTINCT CONCAT(
        CAST(tpep_pickup_datetime AS VARCHAR), '_',
        CAST(tpep_dropoff_datetime AS VARCHAR), '_',
        CAST(PULocationID AS VARCHAR), '_',
        CAST(DOLocationID AS VARCHAR)
    )) AS duplicate_count,
    CASE 
        WHEN COUNT(*) = COUNT(DISTINCT CONCAT(
            CAST(tpep_pickup_datetime AS VARCHAR), '_',
            CAST(tpep_dropoff_datetime AS VARCHAR), '_',
            CAST(PULocationID AS VARCHAR), '_',
            CAST(DOLocationID AS VARCHAR)
        )) THEN 'PASS' 
        ELSE 'FAIL' 
    END AS status
FROM raw_taxi_trips;