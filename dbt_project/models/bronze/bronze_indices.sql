select
    cast(date as date)        as trade_date,
    cast(symbol as varchar)   as symbol,
    cast(name as varchar)     as index_name,
    cast(open as double)      as open,
    cast(high as double)      as high,
    cast(low as double)       as low,
    cast(close as double)     as close,
    cast(volume as bigint)    as volume,
    cast(ingested_at as varchar) as ingested_at
from read_parquet('{{ env_var("BRONZE_DIR", "../../data/bronze") }}/indices.parquet')
