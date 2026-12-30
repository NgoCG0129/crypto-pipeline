{% macro load_bronze() %}
  {% set sql %}
    COPY INTO CRYPTO.BRONZE.KLINES
      FROM @CRYPTO.BRONZE.BINANCE_STAGE
      FILE_FORMAT = (TYPE = PARQUET)
      PATTERN = '.*[.]parquet'
      MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
      INCLUDE_METADATA = (_source_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
  {% endset %}
  {% do run_query(sql) %}
{% endmacro %}