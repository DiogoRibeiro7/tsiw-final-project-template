"""Usage:
python -m project_worker         runs without stopping (in production and in docker compose)
python -m project_worker --once  processes the pending tasks and exits (tests and CI)
"""

from __future__ import annotations

import argparse
import logging
import os
import time

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from project_worker.tasks import process_one

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("worker")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    url = os.environ["DATABASE_URL"]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    engine = create_engine(url, pool_pre_ping=True)
    WorkerSession = sessionmaker(bind=engine, expire_on_commit=False)
    interval = float(os.environ.get("WORKER_INTERVAL", "2"))
    logger.info("Worker started")
    while True:
        with WorkerSession() as session:
            worked = process_one(session)
        if not worked:
            if args.once:
                logger.info("No pending tasks, exiting")
                return
            time.sleep(interval)


if __name__ == "__main__":
    main()
