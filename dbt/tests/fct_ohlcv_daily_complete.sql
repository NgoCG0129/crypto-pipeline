{{ config(severity='warn') }}

select * from {{ ref('fct_ohlcv_daily') }}
where candle_count <> 24