-- Q7. Emptied
-- Question: How many times each station became empty (bikes in the previous snapshot, none in the current one), ranked.
-- Use: LAG and a ranking function. Table: sample_status.
-- Comment: (replace this text with your interpretation of the result, in one or two sentences)
SELECT station_id, COUNT(LAG(num_bikes_available) > 0 AND num_bikes_available == 0) as times_empty
FROM sample_status GROUP BY station_id ORDER DESC