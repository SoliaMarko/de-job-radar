"""
DE Job Radar — v0 collector.

Downloads DOU.ua vacancy RSS feeds for data-related categories and stores
them as raw XML snapshots, one folder per day:

    data/raw/2026-12-02/data-engineer.xml

Raw files are never modified: later versions of the pipeline will parse
them, so we can always re-run transformations on the original data.

Only the Python standard library is used — no installs needed.
"""

import logging
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

# Categories as they are named on jobs.dou.ua
CATEGORIES = ["Data Engineer", "Big Data", "Data Science"]

FEED_URL = "https://jobs.dou.ua/vacancies/feeds/?category={category}"
USER_AGENT = "de-job-radar/0.1 (personal learning project)"
REQUEST_TIMEOUT_SEC = 30
PAUSE_BETWEEN_REQUESTS_SEC = 3  # be polite to the server

PROJECT_DIR = Path(__file__).resolve().parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
LOG_FILE = PROJECT_DIR / "logs" / "collect.log"


def setup_logging() -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
    )


def slugify(category: str) -> str:
    # "Data Engineer" -> "data-engineer"
    return category.lower().replace(" ", "-")


def fetch_feed(category: str) -> bytes:
    url = FEED_URL.format(category=urllib.parse.quote(category))
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SEC) as response:
        return response.read()


def collect() -> int:
    """Download all feeds for today. Returns the number of failed categories."""
    day_dir = RAW_DIR / date.today().isoformat()
    day_dir.mkdir(parents=True, exist_ok=True)
    failures = 0

    for i, category in enumerate(CATEGORIES):
        target = day_dir / f"{slugify(category)}.xml"

        # Idempotency: running the script twice a day does not duplicate data
        if target.exists():
            logging.info("skip %s: already collected today", category)
            continue

        if i > 0:
            time.sleep(PAUSE_BETWEEN_REQUESTS_SEC)

        try:
            content = fetch_feed(category)
        except Exception as error:  # network errors, timeouts, HTTP errors
            logging.error("failed %s: %s", category, error)
            failures += 1
            continue

        # Sanity check: an RSS feed must contain <rss
        if b"<rss" not in content[:500]:
            logging.error("failed %s: response is not an RSS feed", category)
            failures += 1
            continue

        target.write_bytes(content)
        items = content.count(b"<item>")
        logging.info("saved %s: %d items -> %s", category, items, target)

    return failures


if __name__ == "__main__":
    setup_logging()
    failed = collect()
    sys.exit(1 if failed else 0)
