from datetime import datetime, timedelta, timezone

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

BUCKET = "crypto-pipeline-ngoc-2026"
DBT = "/home/airflow/dbt_venv/bin/dbt"
# Ngày cần lấy: hôm trước ngày chạy
DAY = "{{ ((dag_run.logical_date or dag_run.run_after) - macros.timedelta(days=1)) | ds }}"

with DAG(
    dag_id="crypto_daily",
    schedule="0 1 * * *",
    start_date=datetime(2026, 12, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
):
    ingest = BashOperator(
        task_id="ingest_to_s3",
        bash_command=f"""
            set -e
            cd /opt/airflow
            TMP=$(mktemp -d)
            python -m src.ingestion.binance_klines --start {DAY} --out "$TMP"
            python -m src.ingestion.s3_upload --bucket {BUCKET} --root "$TMP"
            rm -rf "$TMP"
        """,
    )

    load = BashOperator(
        task_id="load_bronze",
        bash_command=f"cd /opt/airflow/dbt && {DBT} run-operation load_bronze",
    )

    transform = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd /opt/airflow/dbt && {DBT} build",
    )

    ingest >> load >> transform