select
    cast(ticker as varchar)           as ticker,
    cast(title as varchar)            as headline,
    cast(published as varchar)        as published_raw,
    cast(sentiment_label as varchar)  as sentiment_label,
    cast(sentiment_score as double)   as sentiment_score,
    cast(confidence as double)        as confidence,
    cast(ingested_at as varchar)      as ingested_at
from read_parquet('{{ env_var("BRONZE_DIR", "../../data/bronze") }}/news_sentiment.parquet')
