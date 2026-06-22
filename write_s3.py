import io
import boto3
import pandas as pd
from config.settings import AWS_DW_BUCKET, AWS_REGION, S3_DIM_MOEDA, S3_DIM_DATA, S3_FATO_PRECOS


def _write_parquet(s3_client, df: pd.DataFrame, s3_key: str):
    """Serializa um DataFrame como Parquet e faz upload para o S3."""
    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False, engine="pyarrow")
    buffer.seek(0)
    s3_client.put_object(
        Bucket=AWS_DW_BUCKET,
        Key=s3_key,
        Body=buffer.getvalue(),
        ContentType="application/octet-stream",
    )
    print(f"  Salvo em: s3://{AWS_DW_BUCKET}/{s3_key}")


def write_all(dim_moeda: pd.DataFrame, dim_data: pd.DataFrame, fato_precos: pd.DataFrame):
    """Salva as três tabelas do DW no S3."""
    s3 = boto3.client("s3", region_name=AWS_REGION)

    _write_parquet(s3, dim_moeda,   f"{S3_DIM_MOEDA}/dim_moeda.parquet")
    _write_parquet(s3, dim_data,    f"{S3_DIM_DATA}/dim_data.parquet")
    _write_parquet(s3, fato_precos, f"{S3_FATO_PRECOS}/fato_precos.parquet")
