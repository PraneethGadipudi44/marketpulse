"""
Fetch Yahoo Finance RSS headlines per ticker and score sentiment.

Scorer selection (automatic):
  - If torch + transformers are available: uses ProsusAI/finbert (FinBERT)
  - Fallback: uses VADER (vaderSentiment), zero-install, runs everywhere

GitHub Actions uses FinBERT. Local dev uses VADER automatically.
"""
import logging
from datetime import datetime

import feedparser
import pandas as pd

from ingestion.config import BRONZE_DIR, SP500_TICKERS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

RSS_URL = "https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US"
MAX_HEADLINES = 10


def _load_scorer():
    """Return (score_fn, model_name). Falls back to VADER if torch unavailable."""
    try:
        from transformers import pipeline as hf_pipeline
        classifier = hf_pipeline(
            "text-classification",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert",
            device=-1,
        )
        label_map = {"positive": 1.0, "negative": -1.0, "neutral": 0.0}

        def finbert_score(texts):
            results = classifier(texts, truncation=True, max_length=512)
            return [
                {
                    "sentiment_label": r["label"].lower(),
                    "sentiment_score": label_map.get(r["label"].lower(), 0.0) * r["score"],
                    "confidence": r["score"],
                }
                for r in results
            ]

        log.info("Using FinBERT scorer")
        return finbert_score, "finbert"

    except Exception:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        analyzer = SentimentIntensityAnalyzer()

        def vader_score(texts):
            out = []
            for t in texts:
                vs = analyzer.polarity_scores(t)
                compound = vs["compound"]
                if compound >= 0.05:
                    label, conf = "positive", abs(compound)
                elif compound <= -0.05:
                    label, conf = "negative", abs(compound)
                else:
                    label, conf = "neutral", 1 - abs(compound)
                out.append({
                    "sentiment_label": label,
                    "sentiment_score": compound,
                    "confidence": round(conf, 4),
                })
            return out

        log.info("Using VADER scorer (FinBERT not available locally)")
        return vader_score, "vader"


def fetch_headlines(ticker: str) -> list[dict]:
    url = RSS_URL.format(ticker=ticker)
    feed = feedparser.parse(url)
    return [
        {
            "ticker": ticker,
            "title": e.get("title", ""),
            "published": e.get("published", ""),
            "link": e.get("link", ""),
        }
        for e in feed.entries[:MAX_HEADLINES]
        if e.get("title")
    ]


def run():
    scorer, model_name = _load_scorer()
    all_records = []

    for ticker in SP500_TICKERS:
        log.info("Fetching headlines: %s", ticker)
        headlines = fetch_headlines(ticker)
        if not headlines:
            log.warning("No headlines for %s", ticker)
            continue

        texts = [h["title"] for h in headlines]
        scores = scorer(texts)

        for h, s in zip(headlines, scores):
            all_records.append({**h, **s, "model": model_name})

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
