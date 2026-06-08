import os
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"

for d in [BRONZE_DIR, SILVER_DIR, GOLD_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# S&P 500 representative tickers by sector (20 liquid names)
SP500_TICKERS = [
    # Technology
    "AAPL", "MSFT", "NVDA", "GOOGL", "META",
    # Financials
    "JPM", "BAC", "GS", "BRK-B", "V",
    # Healthcare
    "JNJ", "UNH", "LLY", "ABT", "MRK",
    # Energy
    "XOM", "CVX",
    # Consumer
    "AMZN", "TSLA", "WMT",
]

SECTOR_MAP = {
    "AAPL": "Technology", "MSFT": "Technology", "NVDA": "Technology",
    "GOOGL": "Technology", "META": "Technology",
    "JPM": "Financials", "BAC": "Financials", "GS": "Financials",
    "BRK-B": "Financials", "V": "Financials",
    "JNJ": "Healthcare", "UNH": "Healthcare", "LLY": "Healthcare",
    "ABT": "Healthcare", "MRK": "Healthcare",
    "XOM": "Energy", "CVX": "Energy",
    "AMZN": "Consumer", "TSLA": "Consumer", "WMT": "Consumer",
}

INDICES = ["^GSPC", "^IXIC", "^DJI"]  # S&P500, NASDAQ, DOW
INDEX_NAMES = {"^GSPC": "S&P 500", "^IXIC": "NASDAQ", "^DJI": "Dow Jones"}
