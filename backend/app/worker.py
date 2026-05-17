import logging
import os
import time

from app.database import SessionLocal
from app.services.metrics_collector import collect_metrics_for_all_accounts

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("metrics-worker")


def run_once():
    db = SessionLocal()
    try:
        created = collect_metrics_for_all_accounts(db)
        logger.info("Collected new snapshots for %s accounts", created)
    finally:
        db.close()


def run_forever():
    interval_seconds = int(os.getenv("METRICS_COLLECTOR_INTERVAL_SECONDS", "3600"))
    run_on_start = os.getenv("METRICS_COLLECTOR_RUN_ON_START", "true").lower() == "true"

    if run_on_start:
        run_once()

    while True:
        time.sleep(max(interval_seconds, 60))
        try:
            run_once()
        except Exception:
            logger.exception("Metrics collector iteration failed")


if __name__ == "__main__":
    run_forever()