# Crypto Market Analytics Pipeline

Binance → Python → S3 → Snowflake → dbt → Metabase (điều phối bằng Airflow).

## Bước 1: ingestion ra Parquet (local)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.ingestion.binance_klines                      # hôm qua (UTC)
python -m src.ingestion.binance_klines --start 2026-01-01 --end 2026-01-31   # backfill
python -m pytest
```
