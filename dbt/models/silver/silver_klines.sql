{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key=['symbol', 'interval_code', 'open_time']
) }}

with new_rows as (
    select * from {{ source('bronze', 'klines') }}
    {% if is_incremental() %}
    where _loaded_at > (select max(_loaded_at) from {{ this }})
    {% endif %}
),

deduped as (
    select * from new_rows
    qualify row_number() over (
        partition by symbol, "INTERVAL", open_time
        order by ingested_at desc, _loaded_at desc
    ) = 1
)

select
    symbol,
    "INTERVAL"                      as interval_code,
    to_timestamp_ntz(open_time, 3)  as open_time,
    to_timestamp_ntz(close_time, 3) as close_time,
    open::number(38, 8)             as open_price,
    high::number(38, 8)             as high_price,
    low::number(38, 8)              as low_price,
    close::number(38, 8)            as close_price,
    volume::number(38, 8)           as volume,
    quote_volume::number(38, 8)     as quote_volume,
    trade_count,
    _loaded_at
from deduped