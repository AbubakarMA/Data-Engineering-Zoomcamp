SELECT 
    VendorID as vendor_id,
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    PULocationID as pickup_location_id,
    DOLocationID as dropoff_location_id,
    total_amount,
    passenger_count,
    trip_distance  -- Added this column
FROM {{ source('raw_nyc', 'raw_taxi_trips') }}