# Crypto Market Analytics Pipeline

![CI](https://github.com/NgoCG0129/crypto-pipeline/actions/workflows/ci.yml/badge.svg)

Pipeline ELT chạy hằng ngày, đưa nến 1 giờ BTCUSDT từ Binance đến dashboard.

```mermaid
flowchart LR
  A[Binance API] --> B[Python] --> C[(S3 Bronze)] --> D[(Snowflake Bronze)]
  D --> E[dbt Silver] --> F[dbt Gold] --> G[Metabase]
  H[Airflow] -.điều phối.-> B & D & E
```

**Công nghệ:** Python, AWS S3, Snowflake, dbt, Airflow, Docker, Metabase, GitHub Actions

## Kết quả
![Dashboard](docs/dashboard.png)
![Airflow DAG](docs/airflow.png)

## Quyết định thiết kế
- **Chạy lại an toàn:** S3 ghi đè theo partition ngày, Silver merge theo khóa nên không trùng.
- **Bronze giữ dữ liệu gốc:** việc ép kiểu và khử trùng làm ở Silver.
- **Chất lượng dữ liệu:** dbt test cho giá trị rỗng, khóa trùng và ngày thiếu nến.
- **Phân quyền:** Metabase dùng user riêng, chỉ đọc lớp Gold.
- **Bảo mật:** khóa nằm ngoài repo, Snowflake đọc S3 qua IAM role.

## Hạn chế và hướng phát triển
- Mới có một cặp BTCUSDT.
- Airflow chạy standalone, chỉ phù hợp chạy local.
- CI mới kiểm tra cú pháp dbt, chưa chạy model.
- Chưa dựng hạ tầng bằng Terraform.