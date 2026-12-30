"""Lấy nến (klines) từ Binance và ghi Parquet vào lớp Bronze, mỗi ngày (UTC) một file."""

import argparse
import logging
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

BASE_URL = "https://data-api.binance.vision/api/v3/klines"
LIMIT = 1000
COLUMNS = [
    "open_time", "open", "high", "low", "close", "volume", "close_time",
    "quote_volume", "trade_count", "taker_buy_base_volume",
    "taker_buy_quote_volume", "ignore",
]

log = logging.getLogger(__name__)


def to_ms(day: date) -> int:
    return int(datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp() * 1000)


def request_with_retry(session, params: dict, max_retries: int = 5) -> list:
    for attempt in range(max_retries):
        wait = 2 ** attempt
        try:
            response = session.get(BASE_URL, params=params, timeout=30)
        except (requests.ConnectionError, requests.Timeout) as error:
            log.warning("Lỗi mạng: %s", error)
        else:
            if response.status_code in (418, 429):  # bị giới hạn tần suất
                wait = int(response.headers.get("Retry-After", wait))
            elif response.status_code < 500:
                response.raise_for_status()  # lỗi 4xx khác: dừng ngay
                return response.json()
            log.warning("HTTP %s", response.status_code)
        time.sleep(wait)
    raise RuntimeError(f"Thất bại sau {max_retries} lần thử: {params}")


def fetch_klines(session, symbol: str, interval: str, start_ms: int, end_ms: int) -> list:
    """Lấy các nến có open_time trong [start_ms, end_ms), tự phân trang."""
    rows = []
    while start_ms < end_ms:
        batch = request_with_retry(session, {
            "symbol": symbol, "interval": interval,
            "startTime": start_ms, "endTime": end_ms - 1, "limit": LIMIT,
        })
        rows.extend(batch)
        if len(batch) < LIMIT:
            break
        start_ms = batch[-1][0] + 1
    return rows


def to_dataframe(rows: list, symbol: str, interval: str, now_ms: int) -> pd.DataFrame:
    """Giữ nguyên giá trị gốc (giá là chuỗi). Ép kiểu để dành cho lớp Silver."""
    df = pd.DataFrame(rows, columns=COLUMNS).drop(columns="ignore")
    df = df[df["close_time"] < now_ms].copy()  # bỏ nến chưa đóng
    df["symbol"] = symbol
    df["interval"] = interval
    df["ingested_at"] = datetime.fromtimestamp(now_ms / 1000, tz=timezone.utc).isoformat()
    return df


def write_bronze(df: pd.DataFrame, root: Path, symbol: str, interval: str) -> list[Path]:
    """Ghi đè theo partition ngày nên chạy lại không tạo dữ liệu trùng."""
    paths = []
    days = pd.to_datetime(df["open_time"], unit="ms", utc=True).dt.date
    for day, group in df.groupby(days):
        folder = root / "binance" / "klines" / f"symbol={symbol}" / f"interval={interval}" / f"date={day}"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "data.parquet"
        temp = folder / "data.parquet.tmp"
        group.to_parquet(temp, index=False)
        temp.replace(path)  # tránh để lại file ghi dở
        paths.append(path)
    return paths


def run(symbol: str, interval: str, start: date, end: date, root: Path, session=None) -> list[Path]:
    """start và end đều được tính (inclusive)."""
    if start > end:
        raise ValueError("start phải nhỏ hơn hoặc bằng end")
    session = session or requests.Session()
    rows = fetch_klines(session, symbol, interval, to_ms(start), to_ms(end + timedelta(days=1)))
    df = to_dataframe(rows, symbol, interval, now_ms=int(time.time() * 1000))
    paths = write_bronze(df, root, symbol, interval)
    log.info("Đã ghi %d dòng vào %d file", len(df), len(paths))
    return paths


def main() -> None:
    yesterday = datetime.now(timezone.utc).date() - timedelta(days=1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--interval", default="1h", choices=["1m", "5m", "15m", "1h", "4h", "1d"])
    parser.add_argument("--start", type=date.fromisoformat, default=yesterday, help="YYYY-MM-DD (UTC)")
    parser.add_argument("--end", type=date.fromisoformat, help="YYYY-MM-DD, mặc định bằng --start")
    parser.add_argument("--out", type=Path, default=Path("data/bronze"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run(args.symbol.upper(), args.interval, args.start, args.end or args.start, args.out)


if __name__ == "__main__":
    main()
