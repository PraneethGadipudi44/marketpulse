# 📈 MarketPulse — Financial Data Lakehouse

> **Live Dashboard →** [marketpulse.streamlit.app](https://marketpulse.streamlit.app)

An end-to-end data engineering platform for S&P 500 financial analytics.  
Ingests daily market data, processes it through a Bronze/Silver/Gold Medallion architecture,  
applies FinBERT NLP sentiment scoring, and serves it via a live Streamlit dashboard.

---

## Architecture

```
  yfinance API (OHLCV)          Yahoo Finance RSS + FinBERT
        │                                    │
        └──────────────┬─────────────────────┘
                       │  GitHub Actions (daily cron, 6PM ET)
                       ▼
  ┌────────────────────────────────────────────────────────┐
  │               BRONZE LAYER (Parquet)                   │
  │  ohlcv.parquet  │  indices.parquet  │  sentiment.parquet│
  └────────────────────────┬───────────────────────────────┘
                           │  dbt-DuckDB
                           ▼
  ┌────────────────────────────────────────────────────────┐
  │              SILVER LAYER — transformations            │
  │  MA-20/50  │  RSI-14  │  Bollinger Bands  │  Deduped  │
  └────────────────────────┬───────────────────────────────┘
                           │  dbt aggregations
                           ▼
  ┌────────────────────────────────────────────────────────┐
  │                GOLD LAYER — analytics-ready            │
  │  sector_performance  │  stock_snapshot  │  pipeline_health│
  └────────────────────────┬───────────────────────────────┘
                           │
                           ▼
                 Streamlit Community Cloud
                 (live public dashboard)
```

---

## Tech Stack

| Component | Technology |
|---|---|
| **Ingestion** | Python 3.11, yfinance, feedparser |
| **NLP / Sentiment** | FinBERT (ProsusAI/finbert via HuggingFace) |
| **Analytical Engine** | DuckDB |
| **Transformations** | dbt-core + dbt-duckdb |
| **Data Quality** | dbt tests (not_null, accepted_values, accepted_range) |
| **Orchestration** | GitHub Actions (daily cron) |
| **Dashboard** | Streamlit + Plotly |
| **IaC** | Terraform |
| **Storage** | Apache Parquet (Bronze/Silver/Gold) |

---

## Dashboard Pages

| Page | Description |
|---|---|
| **Market Overview** | Sector heatmap, daily return KPIs, stock-level table |
| **Stock Analysis** | Candlestick chart, Bollinger Bands, RSI-14, news sentiment |
| **Sector Deep Dive** | Cumulative returns, RSI comparison, sentiment by sector |
| **Pipeline Health** | Architecture diagram, data quality metrics, dbt test status |

---

## Running Locally

```bash
# 1. Clone and set up environment
git clone https://github.com/praneethgadipudi/marketpulse.git
cd marketpulse
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Run ingestion (fetches ~1 year of data)
python -m ingestion.pipeline

# 3. Run dbt transformations
cd dbt_project
dbt run --profiles-dir .
dbt test --profiles-dir .
cd ..

# 4. Export Gold layer to Parquet
python scripts/export_gold.py

# 5. Launch dashboard
streamlit run dashboard/app.py
```

---

## Data Quality

- **dbt tests** run after every pipeline execution
- Tests cover: `not_null` on key columns, `accepted_values` for categorical fields, `accepted_range` for RSI-14 (0–100)
- Pipeline Health dashboard page shows live quality metrics and test status

---

## Project Structure

```
marketpulse/
├── .github/workflows/        # CI + daily pipeline (GitHub Actions)
├── ingestion/                # Bronze ingestion (yfinance + FinBERT)
├── dbt_project/
│   └── models/
│       ├── bronze/           # Raw typed views
│       ├── silver/           # Cleaned + technical indicators
│       └── gold/             # Analytics aggregates
├── dashboard/
│   ├── app.py                # Streamlit entry point
│   └── pages/                # 4-page dashboard
├── scripts/                  # Gold → Parquet export
├── terraform/                # IaC
├── tests/                    # pytest unit tests
└── data/                     # bronze / silver / gold Parquet files
```

---

## About

Built by **[Naga Sai Praneeth Gadipudi](https://linkedin.com/in/praneethgadipudi)**  
Azure Data Engineer @ Broadridge Financial Solutions  
Certifications: Azure DP-203 · AWS SAA · GCP Professional Data Engineer

[![CI](https://github.com/praneethgadipudi/marketpulse/actions/workflows/ci.yml/badge.svg)](https://github.com/praneethgadipudi/marketpulse/actions)
