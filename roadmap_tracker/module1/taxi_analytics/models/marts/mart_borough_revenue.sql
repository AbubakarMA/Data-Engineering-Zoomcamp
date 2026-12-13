SELECT 
    d.borough,
    SUM(f.total_amount) as total_revenue,
    COUNT(f.trip_id) as total_trips
FROM {{ ref('fct_trips') }} f
JOIN {{ ref('dim_locations') }} d ON f.pickup_location_id = d.location_id
GROUP BY d.borough