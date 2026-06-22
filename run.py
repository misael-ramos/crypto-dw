from src.extract.read_s3 import extract_all
from src.transform.dimensions import build_dim_moeda, build_dim_data
from src.transform.facts import build_fato_precos
from src.load.write_s3 import write_all

def run():
    print("=== crypto-dw pipeline ===\n")

    print("1. Extraindo dados do S3...")
    df = extract_all()

    print("\n2. Construindo dimensões...")
    dim_moeda = build_dim_moeda(df)
    dim_data  = build_dim_data(df)

    print("\n3. Construindo tabela fato...")
    fato_precos = build_fato_precos(df, dim_moeda, dim_data)

    print("\n4. Salvando no S3...")
    write_all(dim_moeda, dim_data, fato_precos)

    print("\n=== Pipeline concluído com sucesso! ===")
    print(f"  dim_moeda:   {len(dim_moeda)} linhas")
    print(f"  dim_data:    {len(dim_data)} linhas")
    print(f"  fato_precos: {len(fato_precos)} linhas")

if __name__ == "__main__":
    run()
