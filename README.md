# crypto-dw

Data Warehouse dimensional construído sobre os dados coletados pelo [crypto-pipeline](https://github.com/misael-ramos/crypto-pipeline). Implementa um Star Schema com tabela fato e dimensões, armazenado em AWS S3 e consultável via Amazon Athena.

## 🏗️ Arquitetura — Star Schema

```
           dim_moeda
           (moeda_sk, id, symbol, name, categoria)
                │
                │ FK: moeda_sk
                │
fato_precos ────┼──── dim_data
(preco_sk,      │     (data_sk, date, day, month,
 moeda_sk,      │      month_name, year, weekday,
 data_sk,       │      is_weekend)
 current_price_usd,
 market_cap,
 total_volume,
 price_change_pct_24h,
 circulating_supply)
```

## 📐 Decisões de modelagem

| Decisão | Justificativa |
|---|---|
| Star Schema | Simplicidade de consulta — joins diretos entre fato e dimensões |
| Surrogate Keys | Independência de sistemas externos — `moeda_sk` e `data_sk` não dependem da CoinGecko |
| Parquet no S3 | Formato colunar — leitura eficiente e custo menor no Athena |
| dim_moeda sem SCD | Moedas não mudam de nome/símbolo com frequência — Type 0 suficiente para este projeto |
| categoria na dim_moeda | Evita recalcular no momento da consulta — agregação por large/mid/small_cap sem JOIN extra |

## 🛠️ Stack

- **Python 3.11+** + **Pandas** — transformação dos dados
- **boto3** — leitura e escrita no S3
- **PyArrow** — serialização Parquet
- **Amazon S3** — armazenamento do DW
- **Amazon Athena** — consultas SQL sobre o DW

## 🚀 Como executar

```bash
git clone https://github.com/misael-ramos/crypto-dw.git
cd crypto-dw
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# rodar o pipeline completo
python run.py

# criar tabelas no Athena (apenas uma vez)
python -m src.load.athena_setup
```

## 📁 Estrutura

```
crypto-dw/
├── config/
│   └── settings.py          # configurações centralizadas
├── src/
│   ├── extract/
│   │   └── read_s3.py       # lê Parquets do crypto-pipeline
│   ├── transform/
│   │   ├── dimensions.py    # constrói dim_moeda e dim_data
│   │   └── facts.py         # constrói fato_precos
│   └── load/
│       ├── write_s3.py      # salva tabelas no S3
│       └── athena_setup.py  # cria tabelas externas no Athena
├── queries/
│   └── analysis.sql         # queries analíticas com JOINs e window functions
└── run.py                   # entry point do pipeline
```
