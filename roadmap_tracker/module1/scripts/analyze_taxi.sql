WITH trip_details AS (
    SELECT 
        t.total_amount,
        z.Borough
    FROM raw_taxi_trips t
    JOIN raw_taxi_zones z ON t.PULocationID = z.LocationID
),
borough_revenue AS (
    SELECT 
        Borough,
        SUM(total_amount) as total_revenue
    FROM trip_details
    GROUP BY Borough
)
SELECT 
    Borough,
    total_revenue,
    RANK() OVER (ORDER BY total_revenue DESC) as revenue_rank
FROM borough_revenue
ORDER BY revenue_rank;