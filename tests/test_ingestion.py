"""Unit tests for ingestion config and data shape validation."""
import pandas as pd
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from ingestion.config import SP500_TICKERS, SECTOR_MAP, INDICES


def test_all_tickers_have_sector():
    missing = [t for t in SP500_TICKERS if t not in SECTOR_MAP]
    assert not missing, f"Tickers missing sector mapping: {missing}"


def test_indices_defined():
    assert len(INDICES) == 3
    assert "^GSPC" in INDICES


def test_ohlcv_schema():
    """Validate expected columns exist when data is present."""
    gold_path = Path(__file__).parent.parent / "data" / "gold" / "gold_stock_snapshot.parquet"
    if not gold_path.exists():
        pytest.skip("Gold data not yet generated — run the pipeline first")

    df = pd.read_parquet(gold_path)
    required_cols = {"ticker", "sector", "close", "daily_return_pct", "rsi_14", "ma_20", "ma_50"}
    missing = required_cols - set(df.columns)
    assert not missing, f"Missing columns in gold snapshot: {missing}"


def test_no_negative_close():
    gold_path = Path(__file__).parent.parent / "data" / "gold" / "gold_stock_snapshot.parquet"
    if not gold_path.exists():
        pytest.skip("Gold data not yet generated")

    df = pd.read_parquet(gold_path)
    neg = df[df["close"] < 0]
    assert len(neg) == 0, f"Found {len(neg)} rows with negative close price"


def test_rsi_range():
    silver_path = Path(__file__).parent.parent / "data" / "silver" / "silver_ohlcv.parquet"
    if not silver_path.exists():
        pytest.skip("Silver data not yet generated")

    df = pd.read_parquet(silver_path)
    rsi = df["rsi_14"].dropna()
    assert (rsi >= 0).all() and (rsi <= 100).all(), "RSI-14 out of [0, 100] range"
