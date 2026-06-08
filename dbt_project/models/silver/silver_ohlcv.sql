-- Silver: cleaned + technical indicators (20/50-day MA, RSI-14, Bollinger Bands)
with base as (
    select * from {{ ref('bronze_ohlcv') }}
    where close is not null and volume > 0
),

with_ma as (
    select
        *,
        avg(close) over (
            partition by ticker order by trade_date
            rows between 19 preceding and current row
        ) as ma_20,
        avg(close) over (
            partition by ticker order by trade_date
            rows between 49 preceding and current row
        ) as ma_50,
        stddev(close) over (
            partition by ticker order by trade_date
            rows between 19 preceding and current row
        ) as std_20
    from base
),

with_bollinger as (
    select
        *,
        ma_20 + 2 * std_20 as bb_upper,
        ma_20 - 2 * std_20 as bb_lower
    from with_ma
),

-- RSI: simplified using avg gain/loss over 14 periods
gains as (
    select
        ticker,
        trade_date,
        greatest(close - lag(close) over (partition by ticker order by trade_date), 0) as gain,
        greatest(lag(close) over (partition by ticker order by trade_date) - close, 0) as loss
    from base
),

rsi as (
    select
        ticker,
        trade_date,
        100 - (100 / (1 + (
            avg(gain) over (partition by ticker order by trade_date rows between 13 preceding and current row) /
            nullif(avg(loss) over (partition by ticker order by trade_date rows between 13 preceding and current row), 0)
        ))) as rsi_14
    from gains
),

final as (
    select
        b.trade_date,
        b.ticker,
        b.sector,
        b.open,
        b.high,
        b.low,
        b.close,
        b.volume,
        round(b.ma_20, 4)       as ma_20,
        round(b.ma_50, 4)       as ma_50,
        round(b.bb_upper, 4)    as bb_upper,
        round(b.bb_lower, 4)    as bb_lower,
        round(r.rsi_14, 2)      as rsi_14,
        round(
            (b.close - lag(b.close) over (partition by b.ticker order by b.trade_date))
            / nullif(lag(b.close) over (partition by b.ticker order by b.trade_date), 0) * 100,
            4
        ) as daily_return_pct,
        b.ingested_at
    from with_bollinger b
    left join rsi r using (ticker, trade_date)
)

select * from final
