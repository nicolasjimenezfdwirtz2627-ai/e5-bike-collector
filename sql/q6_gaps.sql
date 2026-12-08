-- Q6. Gaps
-- Question: The periods when the collector stored nothing for more than ten minutes, with start, end and duration.
-- Use: LAG. Table: sample_status.
-- Comment: The collector hasn't had a period of over 10 minutes where it wasn't able to store anything.
WITH l_times AS (
  SELECT
    station_id, last_reported,
    LAG(last_reported) OVER (
      PARTITION BY station_id
      ORDER BY last_reported DESC
    ) AS start_time_candidate
  FROM sample_status
),
calculated_durations AS (
  SELECT
    station_id,
    start_time_candidate AS start_time,
    last_reported AS end_time,
    (last_reported - start_time_candidate) AS duration
  FROM l_times
  WHERE start_time_candidate IS NOT NULL
)
SELECT
  start_time, end_time, duration
FROM calculated_durations
WHERE (EXTRACT(HOUR FROM duration) * 60) + EXTRACT(MINUTE FROM duration) > 10;