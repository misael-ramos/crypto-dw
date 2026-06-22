import time
import boto3
from config.settings import (
    AWS_DW_BUCKET, AWS_REGION, ATHENA_DATABASE,
    ATHENA_OUTPUT_LOCATION, S3_DIM_MOEDA, S3_DIM_DATA, S3_FATO_PRECOS
)


def run_query(athena_client, query: str) -> str:
    """Executa uma query no Athena e aguarda o resultado."""
    response = athena_client.start_query_execution(
        QueryString=query,
        QueryExecutionContext={"Database": ATHENA_DATABASE},
        ResultConfiguration={"OutputLocation": ATHENA_OUTPUT_LOCATION},
    )
    execution_id = response["QueryExecutionId"]

    while True:
        result = athena_client.get_query_execution(QueryExecutionId=execution_id)
        status = result["QueryExecution"]["Status"]["State"]
        if status in ("SUCCEEDED", "FAILED", "CANCELLED"):
            break
        time.sleep(2)

    if status != "SUCCEEDED":
        reason = result["QueryExecution"]["Status"].get("StateChangeReason", "")
        raise Exception(f"Query falhou: {status} — {reason}")

    return execution_id


def run():
    athena = boto3.client("athena", region_name=AWS_REGION)

    print("Criando tabela dim_moeda...")
    run_query(athena, f"""
    CREATE EXTERNAL TABLE IF NOT EXISTS {ATHENA_DATABASE}.dim_moeda (
        moeda_sk   INT,
        id         STRING,
        symbol     STRING,
        name       STRING,
        categoria  STRING
    )
    STORED AS PARQUET
    LOCATION 's3://{AWS_DW_BUCKET}/{S3_DIM_MOEDA}/'
    TBLPROPERTIES ('parquet.compress'='SNAPPY');
    """)

    print("Criando tabela dim_data...")
    run_query(athena, f"""
    CREATE EXTERNAL TABLE IF NOT EXISTS {ATHENA_DATABASE}.dim_data (
        data_sk    INT,
        date       STRING,
        day        INT,
        month      INT,
        month_name STRING,
        year       INT,
        weekday    STRING,
        is_weekend BOOLEAN
    )
    STORED AS PARQUET
    LOCATION 's3://{AWS_DW_BUCKET}/{S3_DIM_DATA}/'
    TBLPROPERTIES ('parquet.compress'='SNAPPY');
    """)

    print("Criando tabela fato_precos...")
    run_query(athena, f"""
    CREATE EXTERNAL TABLE IF NOT EXISTS {ATHENA_DATABASE}.fato_precos (
        preco_sk             INT,
        moeda_sk             INT,
        data_sk              INT,
        current_price_usd    DOUBLE,
        market_cap           DOUBLE,
        total_volume         DOUBLE,
        price_change_pct_24h DOUBLE,
        circulating_supply   DOUBLE
    )
    STORED AS PARQUET
    LOCATION 's3://{AWS_DW_BUCKET}/{S3_FATO_PRECOS}/'
    TBLPROPERTIES ('parquet.compress'='SNAPPY');
    """)

    print("\nSetup do Athena concluído!")
    print(f"  Tabelas criadas em: {ATHENA_DATABASE}")
    print(f"  dim_moeda | dim_data | fato_precos")


if __name__ == "__main__":
    run()
