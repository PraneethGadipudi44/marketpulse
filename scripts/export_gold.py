"""
Export Gold-layer DuckDB tables to Parquet so Streamlit can read them without a DB connection.
Runs after `dbt run` in the GitHub Actions pipeline.
"""
import logging
from pathlib import Path
import duckdb

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

ROOT = Path(__file__).parent.parent
DB_PATH = ROOT / "marketpulse.duckdb"
GOLD_DIR = ROOT / "data" / "gold"
SILVER_DIR = ROOT / "data" / "silver"
GOLD_DIR.mkdir(parents=True, exist_ok=True)
SILVER_DIR.mkdir(parents=True, exist_ok=True)

GOLD_TABLES = [
    "gold_sector_performance",
    "gold_stock_snapshot",
    "gold_pipeline_health",
]

SILVER_TABLES = [
    "silver_ohlcv",
    "silver_sentiment",
]


def main():
    con = duckdb.connect(str(DB_PATH))
    for table in GOLD_TABLES:
        out = GOLD_DIR / f"{table}.parquet"
        con.execute(f"COPY main_gold.{table} TO '{out}' (FORMAT PARQUET)")
        log.info("Exported main_gold.%s → %s", table, out)

    for table in SILVER_TABLES:
        out = SILVER_DIR / f"{table}.parquet"
        con.execute(f"COPY main_silver.{table} TO '{out}' (FORMAT PARQUET)")
        log.info("Exported main_silver.%s → %s", table, out)

    con.close()
    log.info("Gold + Silver export complete")


if __name__ == "__main__":
    main()
