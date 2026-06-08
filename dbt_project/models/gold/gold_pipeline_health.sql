-- Gold: pipeline quality metrics — shown on the "Pipeline Health" dashboard page
select
    max(trade_date)                         as latest_trade_date,
    count(distinct ticker)                  as tickers_loaded,
    count(*)                                as total_rows,
    round(
        100.0 * sum(case when close is null then 1 else 0 end) / count(*), 2
    )                                       as null_close_pct,
    round(
        100.0 * sum(case when volume = 0 then 1 else 0 end) / count(*), 2
    )                                       as zero_volume_pct,
    round(avg(daily_return_pct), 4)         as avg_daily_return_pct,
    round(stddev(daily_return_pct), 4)      as stddev_daily_return_pct,
    max(ingested_at)                        as last_ingested_at
from {{ ref('silver_ohlcv') }}
