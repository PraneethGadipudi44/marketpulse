"""Entry point for the full ingestion pipeline."""
import logging
import sys

from ingestion.fetch_stocks import run as run_stocks
from ingestion.fetch_sentiment import run as run_sentiment

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def main():
    log.info("=== MarketPulse ingestion pipeline start ===")
    try:
        run_stocks()
    except Exception as e:
        log.error("Stock ingestion failed: %s", e)
        sys.exit(1)

    try:
        run_sentiment()
    except Exception as e:
        log.warning("Sentiment ingestion failed (non-fatal): %s", e)

    log.info("=== MarketPulse ingestion pipeline complete ===")


if __name__ == "__main__":
    main()
