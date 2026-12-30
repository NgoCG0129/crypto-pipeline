FROM apache/airflow:3.4.0

RUN pip install --no-cache-dir "apache-airflow==3.4.0" boto3 pandas pyarrow requests

# dbt cài vào môi trường riêng để không xung đột thư viện với Airflow
RUN python -m venv /home/airflow/dbt_venv \
 && /home/airflow/dbt_venv/bin/pip install --no-cache-dir dbt-core==1.12.8 dbt-snowflake==1.12.6