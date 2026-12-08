-- Q8a. Own question of member A (individual)
-- Question: Which stations rank highest by average bike occupancy percentage across the collected snapshots?
-- Use: RANK() window function to rank stations by average occupancy percentage, handling ties properly. Table: station_status.
-- Comment: Query designed on the live production schema (station_status joined with stations); no live snapshots were available before the deadline due to time constraints, so the result set is empty.

WITH station_avg AS (
    SELECT
        st.station_id,
        s.name,
        COUNT(*) AS snapshots,
        ROUND(AVG(100.0 * st.num_bikes_available / NULLIF(s.capacity, 0)), 2) AS avg_pct_full
    FROM station_status st
    JOIN stations s USING (station_id)
    GROUP BY st.station_id, s.name
)
SELECT
    RANK() OVER (ORDER BY avg_pct_full DESC) AS rk,
    station_id,
    name,
    snapshots,
    avg_pct_full
FROM station_avg
ORDER BY rk, name;