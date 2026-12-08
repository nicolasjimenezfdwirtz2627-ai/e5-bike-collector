import logging
import os
import time
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values
import requests
import pandas as pd

USER_AGENT = "E5-BikeCollector/1.0"
REQUEST_TIMEOUT = 15
SCHEMA_PATH = Path(__file__).parent / "schema.sql"
LOG_PATH = Path(__file__).parent / "logs" / "collector.log"


def setup_logging() -> logging.Logger:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("collector")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        file_handler = logging.FileHandler(LOG_PATH)
        file_handler.setFormatter(formatter)
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
    return logger


def get_config() -> dict:
    gbfs_url = os.getenv(
        "GBFS_URL", "https://api.citybik.es/gbfs/2/bicicorunha/gbfs.json"
    )
    raw_db_url = os.getenv(
        "DATABASE_URL", "postgresql://bikes:bikes@localhost:5432/bikes"
    )
    # psycopg2 expects postgresql:// instead of postgresql+psycopg2://
    db_url = raw_db_url.replace("postgresql+psycopg2://", "postgresql://", 1)
    every_seconds = int(os.getenv("EVERY_SECONDS", "300"))
    return {
        "gbfs_url": gbfs_url,
        "db_url": db_url,
        "every_seconds": every_seconds,
    }


def wait_for_db(db_url: str, logger: logging.Logger, retry_delay: int = 3):
    while True:
        try:
            conn = psycopg2.connect(db_url)
            conn.autocommit = True
            logger.info("Connected to PostgreSQL.")
            return conn
        except psycopg2.OperationalError as exc:
            logger.warning("Database not ready (%s). Retrying in %ss...", exc, retry_delay)
            time.sleep(retry_delay)


def init_schema(conn, logger: logging.Logger) -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(sql)
    logger.info("Database schema verified.")


def fetch_json(url: str) -> dict:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def discover_feeds(gbfs_url: str) -> tuple[dict[str, str], int]:
    index = fetch_json(gbfs_url)
    ttl = int(index.get("ttl", 60))
    data = index.get("data", {})
    # Pick the first available language block (e.g., "en" or "es")
    lang_block = next(iter(data.values()), {})
    feeds = {f["name"]: f["url"] for f in lang_block.get("feeds", [])}
    if "station_information" not in feeds or "station_status" not in feeds:
        raise ValueError(f"Missing required feeds in gbfs.json: {list(feeds.keys())}")
    return feeds, ttl


def sync_stations(conn, station_info_url: str, logger: logging.Logger) -> int:
    payload = fetch_json(station_info_url)
    stations = payload.get("data", {}).get("stations", [])
    rows = [
        (
            str(s["station_id"]),
            s.get("name"),
            s.get("lat"),
            s.get("lon"),
            s.get("capacity"),
        )
        for s in stations
    ]
    if not rows:
        return 0

    query = """
        INSERT INTO stations (station_id, name, lat, lon, capacity)
        VALUES %s
        ON CONFLICT (station_id) DO UPDATE SET
            name = EXCLUDED.name,
            lat = EXCLUDED.lat,
            lon = EXCLUDED.lon,
            capacity = EXCLUDED.capacity;
    """
    with conn.cursor() as cur:
        execute_values(cur, query, rows)
    logger.info("Synced %d stations into database.", len(rows))
    return len(rows)

def collect(config, connection, logger):
    import traceback

    try:
        url = fetch_json(config["gbfs_url"])["data"]["en"]["feeds"][5]["url"]
        status = fetch_json(url)["data"]["stations"]
        df_status = pd.json_normalize(status)
        df_status["last_reported"] = pd.to_datetime(df_status["last_reported"], unit = "s", utc = True)

        rows_received = len(df_status)
        rows_updated = 0

        for ind, row in df_status.iterrows():
            rows = [
                    (str(row["station_id"]),
                    row["last_reported"],
                    row["num_bikes_available"],
                    row["num_docks_available"],
                    row["is_renting"],
                    row["is_returning"])
                ]
            query = ("INSERT INTO station_status (station_id, last_reported, num_bikes_available, num_docks_available, is_renting, is_returning)" +
                "VALUES %s ON CONFLICT (station_id, last_reported) DO NOTHING")
            try:
                with connection.cursor() as cur:
                    execute_values(cur, query, rows)
                    rows_updated += 1
            except Exception as e:
                traceback.print_exc()
                print(e)
                logger.error(f"There has been an error inserting the row {rows}.")

        logger.info(f"Succesfully saved {rows_updated} rows out of {rows_received} rows.")
    except Exception as e:
        traceback.print_exc()
        print(e)
        logger.error("There has been an error trying to get the data.")

def main() -> None:
    logger = setup_logging()
    config = get_config()
    logger.info(
        "Starting collector (GBFS_URL=%s, EVERY_SECONDS=%s)",
        config["gbfs_url"],
        config["every_seconds"],
    )

    conn = wait_for_db(config["db_url"], logger)
    init_schema(conn, logger)

    feeds, ttl = discover_feeds(config["gbfs_url"])
    logger.info("Discovered feeds (ttl=%ss): %s", ttl, list(feeds.keys()))

    sync_stations(conn, feeds["station_information"], logger)
    logger.info("Start-up complete. Ready for collection rounds (Issue #6).")

    collecting = True
    start = time.time()
    next_update = start + (60 * 60)
    stop = start + (24 * 60 * 60)

    while collecting:
        if time.time() > next_update:
            sync_stations(conn, feeds["station_information"], logger)
            next_update = next_update + (60 * 60)
        collect(config, conn, logger)
        time.sleep(config["every_seconds"])
        if time.time() > stop:
            collecting = False

    conn.close()


if __name__ == "__main__":
    main()