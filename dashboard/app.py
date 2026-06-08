"""
MarketPulse — Financial Data Lakehouse Dashboard
Entry point for Streamlit Community Cloud deployment.
"""
import streamlit as st

st.set_page_config(
    page_title="MarketPulse",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
# 📈 MarketPulse — Financial Data Lakehouse

**An end-to-end data engineering platform for S&P 500 market analytics.**

Built with: `Python` · `DuckDB` · `dbt` · `Medallion Architecture` · `FinBERT NLP` · `GitHub Actions CI/CD`

---

### What this project demonstrates

| Layer | Technology | What it does |
|---|---|---|
| **Ingestion** | Python + yfinance | Daily OHLCV + news headlines for 20 S&P 500 stocks |
| **Sentiment** | FinBERT (HuggingFace) | Financial news scored as positive / neutral / negative |
| **Bronze** | Parquet files | Raw data landed with schema enforcement |
| **Silver** | dbt + DuckDB | Cleaned data + RSI-14, Bollinger Bands, 20/50-day MA |
| **Gold** | dbt aggregates | Sector heatmap, stock snapshots, pipeline health metrics |
| **Orchestration** | GitHub Actions | Daily cron pipeline — runs every market day at 6PM ET |
| **Quality** | dbt tests | Not-null, accepted-values, and range checks per layer |
| **IaC** | Terraform | Reproducible environment config |

Use the **sidebar** to navigate between pages.
""")

st.info(
    "Data refreshes daily at 6PM ET via GitHub Actions. "
    "Last pipeline run is visible on the **Pipeline Health** page.",
    icon="ℹ️",
)

st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    st.markdown("#### Source Code")
    st.markdown("[github.com/praneethgadipudi/marketpulse](https://github.com/praneethgadipudi/marketpulse)")
with col2:
    st.markdown("#### Built by")
    st.markdown("[Naga Sai Praneeth Gadipudi — LinkedIn](https://linkedin.com/in/praneethgadipudi)")
