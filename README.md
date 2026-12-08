# E5 · Bike collector

Members: **A** = (name, GitHub user) · **B** = (name, GitHub user)

Project board: (link) · Merged pull requests: (link to the Pull requests tab with the filter `is:pr is:merged`)

## 1. How to run

(Steps to start PostgreSQL and the collector with Docker, and to run the notebooks. Someone who has never seen the project must be able to follow them.)

## 2. The feed

Fill in this table and copy it to the README.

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

(How the collector runs in Docker, what happens after an error or a reboot, where the data and the log are.)

## 5. 24-hour check

(The query that counts snapshots per hour, its result as a table, and the explanation of any hour with fewer rows than expected. The end of the log is in `logs/collector_sample.log`.)

## 6. Analysis

(One or two lines per question with the main result. The queries are in `sql/` and the results in `notebooks/E5_analysis.ipynb`.)

## 7. Use of AI

(Tools you used, for what, and how you checked the results.)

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
| Collaboration | (link to the board) · (link to the merged pull requests) |
