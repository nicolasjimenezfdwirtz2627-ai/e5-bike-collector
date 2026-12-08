CREATE TABLE IF NOT EXISTS stations (
    station_id text PRIMARY KEY,
    name text,
    lat double precision,
    lon double precision,
    capacity int
);

CREATE TABLE IF NOT EXISTS station_status (
    station_id text REFERENCES stations(station_id),
    last_reported timestamptz,
    num_bikes_available int,
    num_docks_available int,
    is_renting boolean,
    is_returning boolean,
    PRIMARY KEY (station_id, last_reported)
);