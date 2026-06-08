"""Page 3: Sector deep-dive — comparison, sentiment by sector, correlation."""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from dashboard.utils.data_loader import load_sector_performance, load_stock_snapshot, load_silver_sentiment

st.set_page_config(page_title="Sector Deep Dive", page_icon="🏭", layout="wide")
st.title("🏭 Sector Deep Dive")

sector_df = load_sector_performance()
snapshot_df = load_stock_snapshot()
sentiment_df = load_silver_sentiment()

if sector_df.empty:
    st.warning("No data available yet. Run the pipeline first.")
    st.stop()

sector_df["trade_date"] = pd.to_datetime(sector_df["trade_date"])
sectors = sorted(sector_df["sector"].unique())

selected_sectors = st.multiselect("Compare Sectors", sectors, default=sectors)
if not selected_sectors:
    st.stop()

filtered = sector_df[sector_df["sector"].isin(selected_sectors)]

# ── Cumulative return by sector ───────────────────────────────────────────────
st.subheader("Cumulative Return by Sector (Last 90 Days)")
cutoff = sector_df["trade_date"].max() - pd.Timedelta(days=90)
cum_data = filtered[filtered["trade_date"] >= cutoff].copy()

# Build cumulative product of (1 + daily_return)
cum_rows = []
for sector in selected_sectors:
    s = cum_data[cum_data["sector"] == sector].sort_values("trade_date").copy()
    s["cum_return"] = (1 + s["avg_return_pct"] / 100).cumprod() - 1
    s["cum_return_pct"] = s["cum_return"] * 100
    cum_rows.append(s)

cum_df = pd.concat(cum_rows)
fig_cum = px.line(
    cum_df, x="trade_date", y="cum_return_pct", color="sector",
    labels={"cum_return_pct": "Cumulative Return (%)", "trade_date": "Date"},
)
fig_cum.update_layout(height=380, legend_title="Sector")
st.plotly_chart(fig_cum, use_container_width=True)

st.divider()
col_left, col_right = st.columns(2)

# ── Avg RSI by sector ─────────────────────────────────────────────────────────
with col_left:
    st.subheader("Average RSI by Sector")
    latest_date = sector_df["trade_date"].max()
    rsi_data = sector_df[
        (sector_df["trade_date"] == latest_date) &
        (sector_df["sector"].isin(selected_sectors))
    ].copy()
    rsi_data["rsi_zone"] = rsi_data["avg_rsi"].apply(
        lambda r: "Overbought (>70)" if r > 70 else ("Oversold (<30)" if r < 30 else "Neutral")
    )
    fig_rsi = px.bar(
        rsi_data.sort_values("avg_rsi", ascending=True),
        x="avg_rsi", y="sector", orientation="h",
        color="rsi_zone",
        color_discrete_map={"Overbought (>70)": "#ef5350", "Oversold (<30)": "#26a69a", "Neutral": "#90A4AE"},
        labels={"avg_rsi": "Average RSI-14", "sector": ""},
    )
    fig_rsi.add_vline(x=70, line_dash="dot", line_color="red", line_width=1)
    fig_rsi.add_vline(x=30, line_dash="dot", line_color="green", line_width=1)
    fig_rsi.update_layout(height=300, showlegend=True, margin=dict(t=10))
    st.plotly_chart(fig_rsi, use_container_width=True)

# ── Sentiment by sector ───────────────────────────────────────────────────────
with col_right:
    st.subheader("News Sentiment Score by Sector")
    if not sentiment_df.empty and not snapshot_df.empty:
        sector_lookup = snapshot_df[["ticker", "sector"]].drop_duplicates()
        sent_merged = sentiment_df.merge(sector_lookup, on="ticker", how="left")
        sent_sector = (
            sent_merged[sent_merged["sector"].isin(selected_sectors)]
            .groupby("sector")["sentiment_score"]
            .mean()
            .reset_index()
            .rename(columns={"sentiment_score": "avg_sentiment"})
        )
        fig_sent = px.bar(
            sent_sector.sort_values("avg_sentiment"),
            x="avg_sentiment", y="sector", orientation="h",
            color="avg_sentiment",
            color_continuous_scale=["#d32f2f", "#ffffff", "#388e3c"],
            color_continuous_midpoint=0,
            labels={"avg_sentiment": "Avg Sentiment Score", "sector": ""},
        )
        fig_sent.update_layout(height=300, showlegend=False, margin=dict(t=10))
        st.plotly_chart(fig_sent, use_container_width=True)
    else:
        st.info("Sentiment data not yet available.")

# ── Volume trend ──────────────────────────────────────────────────────────────
st.subheader("Volume Trend by Sector (Last 30 Days)")
vol_data = filtered[filtered["trade_date"] >= sector_df["trade_date"].max() - pd.Timedelta(days=30)]
fig_vol = px.area(
    vol_data, x="trade_date", y="total_volume", color="sector",
    labels={"total_volume": "Total Volume", "trade_date": "Date"},
)
fig_vol.update_layout(height=300, legend_title="Sector")
st.plotly_chart(fig_vol, use_container_width=True)
