import pandas as pd


def build_dim_moeda(df: pd.DataFrame) -> pd.DataFrame:
    """
    Dimensão moeda — uma linha por criptomoeda, sem duplicatas.

    Colunas:
      moeda_sk   — surrogate key (chave substituta sequencial)
      id         — identificador natural da CoinGecko (ex: bitcoin)
      symbol     — símbolo (ex: btc)
      name       — nome completo (ex: Bitcoin)
      categoria  — classificação manual por capitalização
    """
    dim = (
        df[["id", "symbol", "name", "market_cap"]]
        .drop_duplicates(subset=["id"])
        .copy()
    )

    # classificação por market cap (usando o valor mais recente)
    dim["categoria"] = dim["market_cap"].apply(_classify_market_cap)
    dim = dim.drop(columns=["market_cap"])

    # surrogate key — índice sequencial imutável
    dim = dim.reset_index(drop=True)
    dim.insert(0, "moeda_sk", dim.index + 1)

    print(f"  dim_moeda: {len(dim)} moedas.")
    return dim


def build_dim_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Dimensão data — uma linha por data de ingestão.

    Colunas:
      data_sk    — surrogate key
      date       — data no formato YYYY-MM-DD
      day        — dia do mês
      month      — mês (número)
      month_name — mês (nome em português)
      year       — ano
      weekday    — dia da semana (nome em português)
      is_weekend — booleano
    """
    datas = pd.to_datetime(df["ingestion_date"].unique())

    MONTHS = {1:'Janeiro',2:'Fevereiro',3:'Março',4:'Abril',5:'Maio',6:'Junho',
              7:'Julho',8:'Agosto',9:'Setembro',10:'Outubro',11:'Novembro',12:'Dezembro'}
    DAYS   = {0:'Segunda',1:'Terça',2:'Quarta',3:'Quinta',4:'Sexta',5:'Sábado',6:'Domingo'}

    records = []
    for d in sorted(datas):
        records.append({
            "date":       str(d.date()),
            "day":        d.day,
            "month":      d.month,
            "month_name": MONTHS[d.month],
            "year":       d.year,
            "weekday":    DAYS[d.weekday()],
            "is_weekend": d.weekday() >= 5,
        })

    dim = pd.DataFrame(records).reset_index(drop=True)
    dim.insert(0, "data_sk", dim.index + 1)

    print(f"  dim_data: {len(dim)} data(s).")
    return dim


def _classify_market_cap(market_cap: float) -> str:
    """Classifica a moeda por capitalização de mercado."""
    if market_cap >= 100_000_000_000:
        return "large_cap"
    elif market_cap >= 1_000_000_000:
        return "mid_cap"
    else:
        return "small_cap"
