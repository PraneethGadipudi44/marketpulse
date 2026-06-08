-- Gold: daily sector-level performance aggregates for heatmap + trend charts
with latest_prices as (
    select
        sector,
        ticker,
        trade_date,
        close,
        daily_return_pct,
        volume,
        rsi_14
    from {{ ref('silver_ohlcv') }}
),

sector_daily as (
    select
        trade_date,
        sector,
        round(avg(daily_return_pct), 4)    as avg_return_pct,
        round(sum(volume), 0)              as total_volume,
        round(avg(close), 2)               as avg_price,
        round(avg(rsi_14), 2)              as avg_rsi,
        count(distinct ticker)             as ticker_count
    from latest_prices
    group by trade_date, sector
),

-- 5-day rolling sector return (week-over-week view)
with_rolling as (
    select
        *,
        round(
            sum(avg_return_pct) over (
                partition by sector order by trade_date
                rows between 4 preceding and current row
            ), 4
        ) as rolling_5d_return_pct
    from sector_daily
)

select * from with_rolling
order by trade_date desc, sector
