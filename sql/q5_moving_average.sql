-- Q5. Moving average
-- Question: For station 1, the average number of bikes in the last hour at each moment, by rows (ROWS) and by time (RANGE), around 9 April at 14:00.
-- Use: AVG ... OVER with ROWS and with RANGE. Explain the difference in the comment. Table: sample_status.
-- Comment: (replace this text with your interpretation of the result, in one or two sentences)
SELECT
    station_id, EXTRACT(hour FROM last_reported) AS hour_of_day,
    avg(num_bikes_available) OVER (
            PARTITION BY EXTRACT(hour FROM last_reported)
            ORDER BY last_reported DESC
        ) as average_bikes
FROM sample_stations
WHERE last_reported BETWEEN '2026-04-09 14:00:00' AND '2026-04-09 15:00:00';