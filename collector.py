import logging
import os
import time
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values
import requests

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
    conn.close()


if __name__ == "__main__":
    main()