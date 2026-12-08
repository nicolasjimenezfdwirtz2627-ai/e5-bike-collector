-- Q1. Latest status
-- Question: For each station, its latest snapshot with the name and the percentage of the station that is full.
-- Use: ROW_NUMBER.
-- Comment: All stations share the latest snapshot at 2026-04-12 23:55:00 UTC; four stations (Ciudad Vieja, Obelisco, Os Mallos, and Oza) are completely full at 100%, while stations like Mesoiro (33.33%) are around a third full.
WITH ranked AS (
    SELECT
        station_id,
        last_reported,
        num_bikes_available,
        num_docks_available,
        ROW_NUMBER() OVER (
            PARTITION BY station_id
            ORDER BY last_reported DESC
        ) AS rn
    FROM sample_status
)
SELECT
    s.station_id,
    s.name,
    r.last_reported,
    r.num_bikes_available,
    s.capacity,
    ROUND(100.0 * r.num_bikes_available / NULLIF(s.capacity, 0), 2) AS pct_full
FROM ranked r
JOIN sample_stations s USING (station_id)
WHERE r.rn = 1
ORDER BY pct_full DESC, s.name;