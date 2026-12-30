from datetime import date

import pyarrow.parquet as pq

from src.ingestion.binance_klines import run, to_dataframe, to_ms

HOUR = 3_600_000


def candle(open_time):
    return [open_time, "1", "2", "0.5", "1.5", "10", open_time + HOUR - 1, "15", 3, "5", "7", "0"]


class FakeResponse:
    status_code = 200
    headers = {}

    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


class FakeSession:
    def get(self, url, params, timeout):
        first = -(-params["startTime"] // HOUR) * HOUR  # căn lên đầu giờ
        times = range(first, params["endTime"] + 1, HOUR)
        return FakeResponse([candle(t) for t in times][: params["limit"]])


def test_pagination_partition_and_rerun(tmp_path):
    args = ("BTCUSDT", "1h", date(2025, 1, 1), date(2025, 2, 28), tmp_path, FakeSession())
    run(*args)
    paths = run(*args)
    assert len(paths) == 59
    assert len(list(tmp_path.rglob("*.parquet"))) == 59
    assert sum(pq.ParquetFile(p).metadata.num_rows for p in paths) == 59 * 24


def test_open_candle_is_dropped():
    start = to_ms(date(2025, 1, 1))
    df = to_dataframe([candle(start), candle(start + HOUR)], "BTCUSDT", "1h", now_ms=start + HOUR + 1)
    assert len(df) == 1
