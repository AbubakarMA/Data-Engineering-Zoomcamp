SELECT DISTINCT
    location_id,    
    zone_name,
    service_zone
FROM {{ ref('stg_taxi_zones') }}