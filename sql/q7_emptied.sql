-- Q7. Emptied
-- Question: How many times each station became empty (bikes in the previous snapshot, none in the current one), ranked.
-- Use: LAG and a ranking function. Table: sample_status.
-- Comment: No station was ever emptied.
WITH station_status AS (
  SELECT
    station_id, num_bikes_available,
    LAG(num_bikes_available) OVER (
      PARTITION BY station_id
      ORDER BY last_reported DESC
    ) AS prev_num_bikes_available
  FROM sample_status
)
SELECT
  station_id,
  COUNT(
    CASE
      WHEN prev_num_bikes_available > 0
      AND num_bikes_available = 0
      THEN 1 ELSE NULL
    END
  ) AS times_empty
FROM station_status
GROUP BY station_id
ORDER BY times_empty DESC;