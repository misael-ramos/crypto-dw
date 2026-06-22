import io
import boto3
import pandas as pd
from config.settings import AWS_SOURCE_BUCKET, AWS_REGION, S3_SOURCE_PREFIX


def list_parquet_files(s3_client) -> list[str]:
    """Lista todos os arquivos Parquet na camada processed do crypto-pipeline."""
    response = s3_client.list_objects_v2(
        Bucket=AWS_SOURCE_BUCKET,
        Prefix=S3_SOURCE_PREFIX + "/"
    )
    files = [
        obj["Key"]
        for obj in response.get("Contents", [])
        if obj["Key"].endswith(".parquet")
    ]
    print(f"  {len(files)} arquivo(s) Parquet encontrado(s).")
    return files


def read_parquet_from_s3(s3_client, key: str) -> pd.DataFrame:
    """Lê um arquivo Parquet do S3 e retorna como DataFrame."""
    obj = s3_client.get_object(Bucket=AWS_SOURCE_BUCKET, Key=key)
    buffer = io.BytesIO(obj["Body"].read())
    return pd.read_parquet(buffer)


def extract_all() -> pd.DataFrame:
    """
    Lê todos os Parquets do crypto-pipeline e retorna um
    DataFrame consolidado com todos os dias disponíveis.
    """
    s3 = boto3.client("s3", region_name=AWS_REGION)
    files = list_parquet_files(s3)

    if not files:
        raise ValueError("Nenhum arquivo encontrado no S3. Execute o crypto-pipeline primeiro.")

    frames = [read_parquet_from_s3(s3, key) for key in files]
    df = pd.concat(frames, ignore_index=True)

    print(f"  Total: {len(df)} registros de {df['ingestion_date'].nunique()} dia(s).")
    return df
