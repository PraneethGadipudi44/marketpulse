"""
Fetch Yahoo Finance RSS headlines per ticker, score with FinBERT, write to Bronze.
FinBERT (ProsusAI/finbert) is a free HuggingFace model fine-tuned for financial sentiment.
"""
import logging
from datetime import datetime

import feedparser
import pandas as pd
from transformers import pipeline

from ingestion.config import BRONZE_DIR, SP500_TICKERS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

RSS_URL = "https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US"
MAX_HEADLINES = 10  # per ticker


def load_finbert():
    log.info("Loading FinBERT model (first run downloads ~400MB)")
    return pipeline(
        "text-classification",
        model="ProsusAI/finbert",
        tokenizer="ProsusAI/finbert",
        device=-1,  # CPU
    )


def fetch_headlines(ticker: str) -> list[dict]:
    url = RSS_URL.format(ticker=ticker)
    feed = feedparser.parse(url)
    headlines = []
    for entry in feed.entries[:MAX_HEADLINES]:
        headlines.append({
            "ticker": ticker,
            "title": entry.get("title", ""),
            "published": entry.get("published", ""),
            "link": entry.get("link", ""),
        })
    return headlines


def score_headlines(headlines: list[dict], classifier) -> list[dict]:
    if not headlines:
        return []
    texts = [h["title"] for h in headlines]
    results = classifier(texts, truncation=True, max_length=512)
    label_map = {"positive": 1.0, "negative": -1.0, "neutral": 0.0}
    for h, r in zip(headlines, results):
        h["sentiment_label"] = r["label"].lower()
        h["sentiment_score"] = label_map.get(r["label"].lower(), 0.0) * r["score"]
        h["confidence"] = r["score"]
    return headlines


def run():
    classifier = load_finbert()
    all_records = []

    for ticker in SP500_TICKERS:
        log.info("Fetching headlines: %s", ticker)
        headlines = fetch_headlines(ticker)
        if not headlines:
            log.warning("No headlines for %s", ticker)
            continue
        scored = score_headlines(headlines, classifier)
        all_records.extend(scored)

    if not all_records:
        log.warning("No sentiment records collected")
        return

    df = pd.DataFrame(all_records)
    df["ingested_at"] = datetime.utcnow().isoformat()
    out = BRONZE_DIR / "news_sentiment.parquet"
    df.to_parquet(out, index=False)
    log.info("Wrote %d sentiment rows → %s", len(df), out)


if __name__ == "__main__":
    run()
