"""
Fetch OHLCV data for configured tickers and write to Bronze layer as Parquet.
Designed to run daily via GitHub Actions.
"""
import logging
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

from ingestion.config import BRONZE_DIR, SP500_TICKERS, SECTOR_MAP, INDICES, INDEX_NAMES

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def fetch_ohlcv(tickers: list[str], period: str = "1y") -> pd.DataFrame:
    log.info("Fetching OHLCV for %d tickers (period=%s)", len(tickers), period)
    raw = yf.download(tickers, period=period, auto_adjust=True, progress=False)

    # Flatten multi-index columns → (field, ticker) → long format
    records = []
    for ticker in tickers:
        try:
            df = raw.xs(ticker, axis=1, level=1).copy()
            df["ticker"] = ticker
            df["sector"] = SECTOR_MAP.get(ticker, "Unknown")
            df.index.name = "date"
            df = df.reset_index()
            df.columns = [c.lower() for c in df.columns]
            records.append(df)
        except KeyError:
            log.warning("No data for %s, skipping", ticker)

    if not records:
        raise RuntimeError("No OHLCV data fetched")

    combined = pd.concat(records, ignore_index=True)
    combined["ingested_at"] = datetime.utcnow().isoformat()
    return combined


def fetch_indices(period: str = "1y") -> pd.DataFrame:
    log.info("Fetching index data")
    raw = yf.download(INDICES, period=period, auto_adjust=True, progress=False)
    records = []
    for symbol in INDICES:
        try:
            df = raw.xs(symbol, axis=1, level=1).copy()
            df["symbol"] = symbol
            df["name"] = INDEX_NAMES[symbol]
            df.index.name = "date"
            df = df.reset_index()
            df.columns = [c.lower() for c in df.columns]
            records.append(df)
        except KeyError:
            log.warning("No data for index %s", symbol)

    combined = pd.concat(records, ignore_index=True)
    combined["ingested_at"] = datetime.utcnow().isoformat()
    return combined


def write_bronze(df: pd.DataFrame, name: str) -> Path:
    out = BRONZE_DIR / f"{name}.parquet"
    df.to_parquet(out, index=False)
    log.info("Wrote %d rows → %s", len(df), out)
    return out


def run():
    ohlcv = fetch_ohlcv(SP500_TICKERS)
    write_bronze(ohlcv, "ohlcv")

    indices = fetch_indices()
    write_bronze(indices, "indices")

    log.info("Bronze ingestion complete")


if __name__ == "__main__":
    run()
