select
    symbol,
    to_date(open_time)              as trade_date,
    min_by(open_price, open_time)   as open_price,
    max(high_price)                 as high_price,
    min(low_price)                  as low_price,
    max_by(close_price, open_time)  as close_price,
    sum(volume)                     as volume,
    sum(quote_volume)               as quote_volume,
    sum(trade_count)                as trade_count,
    count(*)                        as candle_count
from {{ ref('silver_klines') }}
where interval_code = '1h'
group by 1, 2