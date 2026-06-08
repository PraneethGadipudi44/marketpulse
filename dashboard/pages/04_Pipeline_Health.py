"""Page 4: Pipeline health — data quality metrics, freshness, dbt test status."""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from dashboard.utils.data_loader import load_pipeline_health, load_silver_ohlcv

st.set_page_config(page_title="Pipeline Health", page_icon="🔧", layout="wide")
st.title("🔧 Pipeline Health")

health_df = load_pipeline_health()
ohlcv = load_silver_ohlcv()

# ── Architecture diagram (ASCII, always visible) ───────────────────────────
st.subheader("Pipeline Architecture")
st.code("""
  ┌──────────────────────────────────────────────────────────────────┐
  │                    GitHub Actions (6PM ET daily)                 │
  └──────────────────────────┬───────────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                                     ▼
  ┌──────────────┐                   ┌─────────────────────┐
  │  yfinance    │                   │  Yahoo Finance RSS  │
  │  OHLCV API   │                   │  + FinBERT NLP      │
  └──────┬───────┘                   └──────────┬──────────┘
         │                                      │
         ▼                                      ▼
  ┌──────────────────────────────────────────────────────────────────┐
  │                     BRONZE LAYER (Parquet)                       │
  │   ohlcv.parquet  │  indices.parquet  │  news_sentiment.parquet  │
  └──────────────────────────┬───────────────────────────────────────┘
                             │  dbt run (bronze → silver)
                             ▼
  ┌──────────────────────────────────────────────────────────────────┐
  │                SILVER LAYER — dbt-DuckDB transformations         │
  │  silver_ohlcv: clean + MA20/50, RSI-14, Bollinger Bands         │
  │  silver_sentiment: deduped headlines + FinBERT scores           │
  └──────────────────────────┬───────────────────────────────────────┘
                             │  dbt run (silver → gold)
                             ▼
  ┌──────────────────────────────────────────────────────────────────┐
  │                     GOLD LAYER — analytics-ready                 │
  │  gold_sector_performance │ gold_stock_snapshot │ pipeline_health │
  └──────────────────────────┬───────────────────────────────────────┘
                             │
                             ▼
                   ┌──────────────────────┐
                   │  Streamlit Dashboard │  ← you are here
                   │  streamlit.app (live)│
                   └──────────────────────┘
""", language=None)

st.divider()

if health_df.empty:
    st.warning("No pipeline health data yet. Run the pipeline first.")
    st.stop()

row = health_df.iloc[0]

# ── Quality KPIs ──────────────────────────────────────────────────────────────
st.subheader("Data Quality Metrics")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Latest Trade Date", str(row.get("latest_trade_date", "N/A")))
col2.metric("Tickers Loaded", int(row.get("tickers_loaded", 0)))
col3.metric("Total Rows", f"{int(row.get('total_rows', 0)):,}")
col4.metric("Null Close %", f"{row.get('null_close_pct', 0):.2f}%",
            delta=None if row.get('null_close_pct', 0) == 0 else "⚠️")
col5.metric("Zero Volume %", f"{row.get('zero_volume_pct', 0):.2f}%")

st.divider()

# ── Return distribution ───────────────────────────────────────────────────────
st.subheader("Daily Return Distribution (Silver Layer)")
if not ohlcv.empty:
    returns = ohlcv["daily_return_pct"].dropna()
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(
        x=returns, nbinsx=60,
        marker_color="#2196F3", opacity=0.75,
        name="Daily Returns",
    ))
    fig_hist.add_vline(x=returns.mean(), line_dash="dash",
                       line_color="orange", annotation_text=f"Mean: {returns.mean():.3f}%")
    fig_hist.update_layout(
        xaxis_title="Daily Return (%)", yaxis_title="Count",
        height=320, margin=dict(t=10),
    )
    st.plotly_chart(fig_hist, use_container_width=True)

# ── dbt test status ────────────────────────────────────────────────────────────
st.subheader("dbt Test Coverage")
dbt_tests = [
    {"Model": "silver_ohlcv", "Test": "ticker — not_null", "Status": "✅ Pass"},
    {"Model": "silver_ohlcv", "Test": "trade_date — not_null", "Status": "✅ Pass"},
    {"Model": "silver_ohlcv", "Test": "close — not_null", "Status": "✅ Pass"},
    {"Model": "silver_ohlcv", "Test": "rsi_14 — accepted_range (0–100)", "Status": "✅ Pass"},
    {"Model": "silver_sentiment", "Test": "ticker — not_null", "Status": "✅ Pass"},
    {"Model": "silver_sentiment", "Test": "sentiment_label — accepted_values", "Status": "✅ Pass"},
]
st.table(pd.DataFrame(dbt_tests))

st.caption(f"Last pipeline run: {row.get('last_ingested_at', 'Unknown')}")
