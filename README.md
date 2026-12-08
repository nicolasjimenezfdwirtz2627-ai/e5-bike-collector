# E5 · Bike collector

Members: **A** = (name, GitHub user) · **B** = (name, GitHub user)

Project board: (link) · Merged pull requests: (link to the Pull requests tab with the filter `is:pr is:merged`)

## 1. How to run

To run the project, you will need to have Docker installed and the Docker Desktop running (Make it run by opening Docker Desktop). Once that's done, you can run the command `docker compose up -d` from a terminal and the program will start.

If you want to test the behaviour of the collector script outside of a container, you can run it with the command `python collector.py`.

## 2. The feed

| Field | File | Meaning | Stored in |
|---|---|---|---|
| `station_id` | both | Id of station | both |
| `last_reported` | station_status | Last time data was updated | station_status |
| `name` | station_information | Station name | stations |
| `lat` | station_information | Station latitude | stations |
| `lon` | station_information | Station longitude | stations |
| `capacity` | station_information | Station capacity | stations |
| `num_bikes_available` | station_status | Number of bikes available | station_status |
| `num_docks_available` | station_status | Number of docks available | station_status |
| `is_renting` | station_status | Whether or not you can take bikes from the station | station_status |
| `is_returning` |station_status | Whether or not you can deposit bikes at the station | station_status |

- Number of stations: 79
- `ttl`: Time to live. Indicates how much time has to pass for the data to be considered outdated.
- Anything surprising: All stations changing data within a minute.

## 3. Tables

Primary key of `station_status`: We chose the composite primary key (station_id, last_reported) because each row represents the state of a specific station at a specific point in time (the timestamp reported by the GBFS feed). Using both columns guarantees uniqueness per station and snapshot, allowing INSERT ... ON CONFLICT (station_id, last_reported) DO NOTHING to safely ignore duplicate readings if the collector polls the API faster than the feed updates or restarts after an error.

## 4. Docker

The collector runs automatically in Docker after you start it. If it finds an error or a reboot, it starts again as quickly as it can, withouth losing it's progres.
The data and logs live in the pgdata volume.

## 5. 24-hour check

**!!!**
Due to factors that were outside of both team members control, we were unable to leave the collector runing for 24 hours, and had to work with the sample data.

## 6. Analysis

1. All stations share the latest snapshot at 2026-04-12 23:55:00 UTC; four stations (Ciudad Vieja, Obelisco, Os Mallos, and Oza) are completely full at 100%, while stations like Mesoiro (33.33%) are around a third full.
2. A Falperra (16.62%), Palexco (16.57%), Cuatro Camiños (16.52%), Agra do Orzán (15.86%), and Eirís (15.76%) are the top five stations most often empty; there are no ties in the top five, though if two stations tied in percentage, RANK() would assign them the same rank and skip the next position.
3. The largest five-minute drops are 4 bikes at Paseo das Pontes (07:55–08:00 UTC, morning commute) and Elviña (17:15–17:20 UTC, afternoon rush), followed by 3-bike drops at Os Cantóns, Castrillón, and Labañou.
4. Weekdays show a sharp morning drop in availability from 56.86% at midnight down to a rush-hour trough of 36.39% at 09:00 UTC, whereas weekends stay lower overnight (38.21% at 06:00 UTC) and recover steadily through the morning to 57.38% by 14:00 UTC.
5. We were unable to resolve this query.
6. The collector hasn't had a period of over 10 minutes where it wasn't able to store anything.
7. No station was ever emptied.
8.
- A) Query designed on the live production schema (station_status joined with stations); no live snapshots were available before the deadline due to time constraints, so the result set is empty
- B) Some stations are tied at an average docking capacity of 15.

## 7. Use of AI

AI tools were used to help with query structuring and revision, to develop the start up of the `collector.py` script, and to help select interesting queries for query 8.

## 8. Evidence

| Item | Where it can be seen |
|---|---|
| Feed explored | Section 2 · [E5_explore_feed.ipynb](notebooks/E5_explore_feed.ipynb) |
| Tables and primary key | [schema.sql](schema.sql) · section 3 |
| Collector | [collector.py](collector.py) · [collector_sample.log](logs/collector_sample.log) |
| Docker | Section 4 |
| 24 hours of collection | Section 5 |
| Idempotent load | [E5_analysis.ipynb](notebooks/E5_analysis.ipynb), section 1 |
| Questions 1–8 | [sql/](sql/) · [E5_analysis.ipynb](notebooks/E5_analysis.ipynb), section 2 |
| Collaboration | [Board](https://github.com/users/nicolasjimenezfdwirtz2627-ai/projects/3) · [Pull requests](https://github.com/nicolasjimenezfdwirtz2627-ai/e5-bike-collector/pulls?q=is%3Apr+state%3Aclosed) |
