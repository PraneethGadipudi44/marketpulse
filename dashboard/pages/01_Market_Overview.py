"""Page 1: Market Overview — sector heatmap + index performance."""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from dashboard.utils.data_loader import load_sector_performance, load_stock_snapshot

st.set_page_config(page_title="Market Overview", page_icon="🌐", layout="wide")
st.title("🌐 Market Overview")

sector_df = load_sector_performance()
snapshot_df = load_stock_snapshot()

if sector_df.empty or snapshot_df.empty:
    st.warning("No data available yet. Run the pipeline first: `python -m ingestion.pipeline`")
    st.stop()

sector_df["trade_date"] = pd.to_datetime(sector_df["trade_date"])
snapshot_df["trade_date"] = pd.to_datetime(snapshot_df["trade_date"])

latest_date = sector_df["trade_date"].max()
latest_sector = sector_df[sector_df["trade_date"] == latest_date]
latest_snapshot = snapshot_df

st.caption(f"Data as of {latest_date.strftime('%B %d, %Y')}")

# ── Top KPI row ──────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
gainers = (latest_snapshot["daily_return_pct"] > 0).sum()
losers = (latest_snapshot["daily_return_pct"] < 0).sum()
avg_return = latest_snapshot["daily_return_pct"].mean()
positive_sentiment = (latest_snapshot["avg_sentiment_score"] > 0).sum()

col1.metric("Stocks Tracked", len(latest_snapshot))
col2.metric("Gainers / Losers", f"{gainers} / {losers}")
col3.metric("Avg Daily Return", f"{avg_return:.2f}%", delta=f"{avg_return:.2f}%")
col4.metric("Positive Sentiment", f"{positive_sentiment} / {len(latest_snapshot)}")

st.divider()

# ── Sector Heatmap ────────────────────────────────────────────────────────────
st.subheader("Sector Performance Heatmap (Today)")
fig_heat = px.treemap(
    latest_sector,
    path=["sector"],
    values="total_volume",
    color="avg_return_pct",
    color_continuous_scale=["#d32f2f", "#ffffff", "#388e3c"],
    color_continuous_midpoint=0,
    hover_data={"avg_return_pct": ":.2f", "avg_rsi": ":.1f"},
    title="",
)
fig_heat.update_traces(textinfo="label+percent entry")
fig_heat.update_layout(height=400, margin=dict(t=10, b=10))
st.plotly_chart(fig_heat, use_container_width=True)

# ── Sector Rolling 5-day return ───────────────────────────────────────────────
st.subheader("5-Day Rolling Return by Sector")
last_30d = sector_df[sector_df["trade_date"] >= latest_date - pd.Timedelta(days=30)]
fig_line = px.line(
    last_30d,
    x="trade_date",
    y="rolling_5d_return_pct",
    color="sector",
    labels={"rolling_5d_return_pct": "5D Rolling Return (%)", "trade_date": "Date"},
)
fig_line.update_layout(height=380, legend_title="Sector")
st.plotly_chart(fig_line, use_container_width=True)

# ── Stock-level table ─────────────────────────────────────────────────────────
st.subheader("All Stocks — Latest Snapshot")
display = latest_snapshot[[
    "ticker", "sector", "close", "daily_return_pct", "rsi_14",
    "avg_sentiment_score", "news_count"
]].copy()
display.columns = ["Ticker", "Sector", "Close ($)", "Return (%)", "RSI-14", "Sentiment Score", "News Items"]
display = display.sort_values("Return (%)", ascending=False)
st.dataframe(
    display.style
        .format({"Close ($)": "${:.2f}", "Return (%)": "{:.2f}%", "RSI-14": "{:.1f}", "Sentiment Score": "{:.3f}"})
        .background_gradient(subset=["Return (%)"], cmap="RdYlGn", vmin=-3, vmax=3),
    use_container_width=True,
    hide_index=True,
)
