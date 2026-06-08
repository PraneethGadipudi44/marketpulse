-- Gold: latest trading day snapshot per ticker — used for market overview cards
with ranked as (
    select
        *,
        row_number() over (partition by ticker order by trade_date desc) as rn
    from {{ ref('silver_ohlcv') }}
),

latest as (
    select * from ranked where rn = 1
),

-- Join latest avg sentiment score
sentiment_agg as (
    select
        ticker,
        round(avg(sentiment_score), 4) as avg_sentiment_score,
        count(*) as news_count,
        max(sentiment_date) as latest_sentiment_date
    from {{ ref('silver_sentiment') }}
    group by ticker
)

select
    l.trade_date,
    l.ticker,
    l.sector,
    l.open,
    l.high,
    l.low,
    l.close,
    l.volume,
    l.daily_return_pct,
    l.ma_20,
    l.ma_50,
    l.bb_upper,
    l.bb_lower,
    l.rsi_14,
    coalesce(s.avg_sentiment_score, 0) as avg_sentiment_score,
    coalesce(s.news_count, 0)          as news_count,
    s.latest_sentiment_date
from latest l
left join sentiment_agg s using (ticker)
