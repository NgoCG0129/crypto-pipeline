with returns as (
    select
        symbol, trade_date, close_price, volume,
        close_price / nullif(lag(close_price) over (
            partition by symbol order by trade_date), 0) - 1 as daily_return
    from {{ ref('fct_ohlcv_daily') }}
)

select
    *,
    avg(close_price) over (
        partition by symbol order by trade_date
        rows between 6 preceding and current row) as ma_7d,
    stddev(daily_return) over (
        partition by symbol order by trade_date
        rows between 6 preceding and current row) as volatility_7d
from returns