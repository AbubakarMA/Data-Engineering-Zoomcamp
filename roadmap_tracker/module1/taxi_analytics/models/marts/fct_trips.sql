{{ config(
    materialized='incremental',
    unique_key='trip_id'
) }}

SELECT DISTINCT
    -- Use COALESCE to ensure no NULLs break the MD5 hash
    MD5(
        COALESCE(CAST(vendor_id AS VARCHAR), '') || 
        COALESCE(CAST(tpep_pickup_datetime AS VARCHAR), '') || 
        COALESCE(CAST(tpep_dropoff_datetime AS VARCHAR), '') || 
        COALESCE(CAST(pickup_location_id AS VARCHAR), '') || 
        COALESCE(CAST(dropoff_location_id AS VARCHAR), '') || 
        COALESCE(CAST(total_amount AS VARCHAR), '') ||
        COALESCE(CAST(passenger_count AS VARCHAR), '') ||
        COALESCE(CAST(trip_distance AS VARCHAR), '')
    ) as trip_id,
    vendor_id,
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    pickup_location_id,
    dropoff_location_id,
    total_amount,
    passenger_count
FROM {{ ref('stg_taxi_trips') }}

{% if is_incremental() %}
  WHERE tpep_pickup_datetime > (SELECT MAX(tpep_pickup_datetime) FROM {{ this }})
{% endif %}