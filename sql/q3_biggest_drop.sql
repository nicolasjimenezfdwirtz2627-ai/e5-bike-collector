-- Q3. Biggest drop
-- Question: The five largest decreases in the number of bikes between two consecutive snapshots of the same station.
-- Use: LAG, and make sure you only compare snapshots that are five minutes apart.
-- Comment: The largest five-minute drops are 4 bikes at Paseo das Pontes (07:55–08:00 UTC, morning commute) and Elviña (17:15–17:20 UTC, afternoon rush), followed by 3-bike drops at Os Cantóns, Castrillón, and Labañou.
WITH diffs AS (
    SELECT
        st.station_id,
        s.name,
        LAG(st.last_reported) OVER (
            PARTITION BY st.station_id
            ORDER BY st.last_reported
        ) AS prev_reported,
        st.last_reported,
        LAG(st.num_bikes_available) OVER (
            PARTITION BY st.station_id
            ORDER BY st.last_reported
        ) AS prev_bikes,
        st.num_bikes_available AS curr_bikes,
        (
            LAG(st.num_bikes_available) OVER (
                PARTITION BY st.station_id
                ORDER BY st.last_reported
            ) - st.num_bikes_available
        ) AS bike_drop
    FROM sample_status st
    JOIN sample_stations s USING (station_id)
)
SELECT
    station_id,
    name,
    prev_reported,
    last_reported,
    prev_bikes,
    curr_bikes,
    bike_drop
FROM diffs
WHERE last_reported - prev_reported = INTERVAL '5 minutes'
  AND bike_drop > 0
ORDER BY bike_drop DESC, last_reported
LIMIT 5;