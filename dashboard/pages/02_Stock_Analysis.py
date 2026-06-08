"""Page 2: Individual stock analysis — OHLCV, MA, RSI, Bollinger Bands."""
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from dashboard.utils.data_loader import load_silver_ohlcv, load_silver_sentiment
from ingestion.config import SP500_TICKERS, SECTOR_MAP

st.set_page_config(page_title="Stock Analysis", page_icon="📊", layout="wide")
st.title("📊 Stock Analysis")

ohlcv = load_silver_ohlcv()
sentiment = load_silver_sentiment()

if ohlcv.empty:
    st.warning("No data available yet. Run the pipeline first.")
    st.stop()

ohlcv["trade_date"] = pd.to_datetime(ohlcv["trade_date"])

# ── Sidebar controls ──────────────────────────────────────────────────────────
ticker = st.sidebar.selectbox("Select Ticker", SP500_TICKERS, index=0)
lookback = st.sidebar.selectbox("Lookback Period", ["1 Month", "3 Months", "6 Months", "1 Year"], index=2)

lookback_map = {"1 Month": 30, "3 Months": 90, "6 Months": 180, "1 Year": 365}
days = lookback_map[lookback]

stock = ohlcv[ohlcv["ticker"] == ticker].copy()
stock = stock[stock["trade_date"] >= stock["trade_date"].max() - pd.Timedelta(days=days)]
stock = stock.sort_values("trade_date")

if stock.empty:
    st.error(f"No data for {ticker}")
    st.stop()

sector = SECTOR_MAP.get(ticker, "Unknown")
latest = stock.iloc[-1]

# ── KPI cards ─────────────────────────────────────────────────────────────────
st.subheader(f"{ticker} — {sector}")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Price", f"${latest['close']:.2f}", delta=f"{latest['daily_return_pct']:.2f}%")
col2.metric("RSI-14", f"{latest['rsi_14']:.1f}", help="<30 oversold · >70 overbought")
col3.metric("MA 20", f"${latest['ma_20']:.2f}")
col4.metric("MA 50", f"${latest['ma_50']:.2f}")
col5.metric("Volume", f"{int(latest['volume']):,}")

st.divider()

# ── Candlestick + Bollinger Bands + MA ────────────────────────────────────────
fig = make_subplots(
    rows=3, cols=1,
    shared_xaxes=True,
    row_heights=[0.55, 0.25, 0.20],
    vertical_spacing=0.03,
    subplot_titles=("Price + Bollinger Bands + MA", "Volume", "RSI-14"),
)

fig.add_trace(go.Candlestick(
    x=stock["trade_date"], open=stock["open"], high=stock["high"],
    low=stock["low"], close=stock["close"], name="OHLCV",
    increasing_line_color="#26a69a", decreasing_line_color="#ef5350",
), row=1, col=1)

fig.add_trace(go.Scatter(x=stock["trade_date"], y=stock["ma_20"],
    name="MA 20", line=dict(color="#2196F3", width=1.5)), row=1, col=1)
fig.add_trace(go.Scatter(x=stock["trade_date"], y=stock["ma_50"],
    name="MA 50", line=dict(color="#FF9800", width=1.5)), row=1, col=1)
fig.add_trace(go.Scatter(x=stock["trade_date"], y=stock["bb_upper"],
    name="BB Upper", line=dict(color="gray", width=1, dash="dot")), row=1, col=1)
fig.add_trace(go.Scatter(x=stock["trade_date"], y=stock["bb_lower"],
    name="BB Lower", line=dict(color="gray", width=1, dash="dot"),
    fill="tonexty", fillcolor="rgba(128,128,128,0.08)"), row=1, col=1)

fig.add_trace(go.Bar(x=stock["trade_date"], y=stock["volume"],
    name="Volume", marker_color="rgba(33,150,243,0.5)"), row=2, col=1)

fig.add_trace(go.Scatter(x=stock["trade_date"], y=stock["rsi_14"],
    name="RSI-14", line=dict(color="#9C27B0", width=1.5)), row=3, col=1)
fig.add_hline(y=70, line_color="red", line_dash="dot", line_width=1, row=3, col=1)
fig.add_hline(y=30, line_color="green", line_dash="dot", line_width=1, row=3, col=1)

fig.update_layout(
    height=700, showlegend=True,
    xaxis_rangeslider_visible=False,
    legend=dict(orientation="h", yanchor="bottom", y=1.02),
    margin=dict(t=40, b=20),
)
st.plotly_chart(fig, use_container_width=True)

# ── News Sentiment ─────────────────────────────────────────────────────────────
if not sentiment.empty:
    st.subheader(f"Recent News Sentiment — {ticker}")
    ticker_news = sentiment[sentiment["ticker"] == ticker].copy()
    if not ticker_news.empty:
        ticker_news = ticker_news.sort_values("ingested_at", ascending=False)
        color_map = {"positive": "🟢", "neutral": "🟡", "negative": "🔴"}
        for _, row in ticker_news.head(8).iterrows():
            icon = color_map.get(row["sentiment_label"], "⚪")
            st.markdown(f"{icon} **{row['sentiment_label'].title()}** ({row['confidence']:.0%}) — {row['headline']}")
    else:
        st.caption("No recent news available for this ticker.")
