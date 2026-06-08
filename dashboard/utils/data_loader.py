"""Load Gold-layer Parquet files into DataFrames for the dashboard."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent.parent.parent
GOLD_DIR = ROOT / "data" / "gold"


def _load(name: str) -> pd.DataFrame:
    path = GOLD_DIR / f"{name}.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def load_sector_performance() -> pd.DataFrame:
    return _load("gold_sector_performance")


def load_stock_snapshot() -> pd.DataFrame:
    return _load("gold_stock_snapshot")


def load_pipeline_health() -> pd.DataFrame:
    return _load("gold_pipeline_health")


def load_silver_ohlcv() -> pd.DataFrame:
    path = ROOT / "data" / "silver" / "silver_ohlcv.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def load_silver_sentiment() -> pd.DataFrame:
    path = ROOT / "data" / "silver" / "silver_sentiment.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)
