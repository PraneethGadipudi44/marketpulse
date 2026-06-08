-- Silver: deduplicated sentiment with ticker + ingestion date
select
    ticker,
    headline,
    sentiment_label,
    sentiment_score,
    confidence,
    ingested_at,
    -- derive ingestion date for joining to price data
    cast(split_part(ingested_at, 'T', 1) as date) as sentiment_date
from {{ ref('bronze_sentiment') }}
where headline != ''
  and sentiment_label in ('positive', 'negative', 'neutral')
qualify row_number() over (partition by ticker, headline order by ingested_at desc) = 1
