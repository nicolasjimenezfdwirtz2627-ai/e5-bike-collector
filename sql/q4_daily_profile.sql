-- Q4. Daily profile
-- Question: The average percentage of bikes available for each hour of the day, on weekdays and at weekends, in two columns.
-- Use: Conditional aggregation / AVG FILTER.
-- Comment: Weekdays show a sharp morning drop in availability from 56.86% at midnight down to a rush-hour trough of 36.39% at 09:00 UTC, whereas weekends stay lower overnight (38.21% at 06:00 UTC) and recover steadily through the morning to 57.38% by 14:00 UTC.
SELECT
    EXTRACT(HOUR FROM st.last_reported)::int AS hour_of_day,
    ROUND(
        AVG(100.0 * st.num_bikes_available / NULLIF(s.capacity, 0))
        FILTER (WHERE EXTRACT(ISODOW FROM st.last_reported) BETWEEN 1 AND 5),
        2
    ) AS weekday_avg_pct,
    ROUND(
        AVG(100.0 * st.num_bikes_available / NULLIF(s.capacity, 0))
        FILTER (WHERE EXTRACT(ISODOW FROM st.last_reported) IN (6, 7)),
        2
    ) AS weekend_avg_pct
FROM sample_status st
JOIN sample_stations s USING (station_id)
GROUP BY hour_of_day
ORDER BY hour_of_day;