-- Q2. Often empty
-- Question: The five stations with the highest percentage of snapshots with no bikes.
-- Use: RANK. Explain in the comment what happens with ties.
-- Comment: A Falperra (16.62%), Palexco (16.57%), Cuatro Camiños (16.52%), Agra do Orzán (15.86%), and Eirís (15.76%) are the top five stations most often empty; there are no ties in the top five, though if two stations tied in percentage, RANK() would assign them the same rank and skip the next position.
WITH station_empty_pct AS (
    SELECT
        s.station_id,
        s.name,
        COUNT(*) AS total_snapshots,
        COUNT(*) FILTER (WHERE st.num_bikes_available = 0) AS empty_snapshots,
        ROUND(
            100.0 * COUNT(*) FILTER (WHERE st.num_bikes_available = 0) / COUNT(*),
            2
        ) AS pct_empty
    FROM sample_status st
    JOIN sample_stations s USING (station_id)
    GROUP BY s.station_id, s.name
),
ranked AS (
    SELECT
        *,
        RANK() OVER (ORDER BY pct_empty DESC) AS rk
    FROM station_empty_pct
)
SELECT
    rk,
    station_id,
    name,
    empty_snapshots,
    total_snapshots,
    pct_empty
FROM ranked
WHERE rk <= 5
ORDER BY rk, name;