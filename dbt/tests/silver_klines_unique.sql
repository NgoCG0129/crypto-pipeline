select symbol, interval_code, open_time
from {{ ref('silver_klines') }}
group by 1, 2, 3
having count(*) > 1