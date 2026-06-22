import pandas as pd


def build_fato_precos(
    df: pd.DataFrame,
    dim_moeda: pd.DataFrame,
    dim_data: pd.DataFrame,
) -> pd.DataFrame:
    """
    Tabela fato de preços — uma linha por moeda por dia.

    Cada linha representa o preço de uma criptomoeda em uma data específica.
    As chaves estrangeiras apontam para dim_moeda e dim_data (surrogate keys).

    Colunas:
      preco_sk                  — surrogate key da fato
      moeda_sk                  — FK para dim_moeda
      data_sk                   — FK para dim_data
      current_price_usd         — preço em USD
      market_cap                — capitalização de mercado
      total_volume              — volume negociado em 24h
      price_change_pct_24h      — variação percentual em 24h
      circulating_supply        — oferta circulante
    """
    fato = df.copy()

    # join com dim_moeda para pegar moeda_sk
    fato = fato.merge(
        dim_moeda[["moeda_sk", "id"]],
        on="id",
        how="left"
    )

    # join com dim_data para pegar data_sk
    fato = fato.merge(
        dim_data[["data_sk", "date"]],
        left_on="ingestion_date",
        right_on="date",
        how="left"
    )

    # selecionar e renomear colunas finais
    fato = fato[[
        "moeda_sk",
        "data_sk",
        "current_price_usd",
        "market_cap",
        "total_volume",
        "price_change_percentage_24h",
        "circulating_supply",
    ]].copy()

    fato = fato.rename(columns={
        "price_change_percentage_24h": "price_change_pct_24h"
    })

    # surrogate key da fato
    fato = fato.reset_index(drop=True)
    fato.insert(0, "preco_sk", fato.index + 1)

    # garantir tipos corretos
    fato["moeda_sk"]             = fato["moeda_sk"].astype(int)
    fato["data_sk"]              = fato["data_sk"].astype(int)
    fato["current_price_usd"]    = fato["current_price_usd"].astype(float)
    fato["market_cap"]           = fato["market_cap"].astype(float)
    fato["total_volume"]         = fato["total_volume"].astype(float)
    fato["price_change_pct_24h"] = fato["price_change_pct_24h"].astype(float)
    fato["circulating_supply"]   = fato["circulating_supply"].astype(float)

    print(f"  fato_precos: {len(fato)} registros.")
    return fato
