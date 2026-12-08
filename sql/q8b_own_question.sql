-- Q8b. Own question of member B (individual)
-- Question: What station has on average the most number of docks available?
-- Use: Use AVG for the average.
-- Comment: Some stations are tied at an average docking capacity of 15.
WITH max_d_available AS (
    SELECT station_id, 
        AVG(num_docks_available) OVER (
            PARTITION BY station_id
        ) AS max_available
    FROM sample_status
)
SELECT station_id, max_available as average_available
FROM max_d_available
ORDER BY max_available DESC