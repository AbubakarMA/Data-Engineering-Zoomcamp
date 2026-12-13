SELECT 
    LocationID as location_id,
    Borough as borough,
    Zone as zone_name,
    service_zone
FROM {{ source('raw_nyc', 'raw_taxi_zones') }}