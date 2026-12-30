select symbol, trade_date
from {{ ref('fct_ohlcv_daily') }}
group by 1, 2
having count(*) > 1