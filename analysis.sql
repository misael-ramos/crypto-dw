-- ============================================================
-- crypto-dw — Queries analíticas no Amazon Athena
-- Star Schema: fato_precos ← dim_moeda | dim_data
-- ============================================================


-- 1. Top 10 moedas por market cap (dia mais recente)
SELECT
    m.name,
    m.symbol,
    m.categoria,
    f.current_price_usd,
    f.market_cap,
    ROUND(f.price_change_pct_24h, 2) AS change_24h_pct
FROM fato_precos f
JOIN dim_moeda m ON f.moeda_sk = m.moeda_sk
JOIN dim_data  d ON f.data_sk  = d.data_sk
WHERE d.date = (SELECT MAX(date) FROM dim_data)
ORDER BY f.market_cap DESC
LIMIT 10;


-- 2. Evolução do preço do Bitcoin ao longo dos dias
SELECT
    d.date,
    d.weekday,
    f.current_price_usd,
    ROUND(f.price_change_pct_24h, 2) AS change_24h_pct,
    f.total_volume
FROM fato_precos f
JOIN dim_moeda m ON f.moeda_sk = m.moeda_sk
JOIN dim_data  d ON f.data_sk  = d.data_sk
WHERE m.symbol = 'btc'
ORDER BY d.date;


-- 3. Comparação entre large_cap, mid_cap e small_cap
SELECT
    m.categoria,
    COUNT(DISTINCT m.moeda_sk)            AS qtd_moedas,
    ROUND(AVG(f.current_price_usd), 2)    AS preco_medio_usd,
    ROUND(AVG(f.price_change_pct_24h), 2) AS variacao_media_24h,
    ROUND(SUM(f.market_cap), 0)           AS market_cap_total
FROM fato_precos f
JOIN dim_moeda m ON f.moeda_sk = m.moeda_sk
JOIN dim_data  d ON f.data_sk  = d.data_sk
WHERE d.date = (SELECT MAX(date) FROM dim_data)
GROUP BY m.categoria
ORDER BY market_cap_total DESC;


-- 4. Moedas com maior volume médio de negociação (todos os dias)
SELECT
    m.name,
    m.symbol,
    m.categoria,
    ROUND(AVG(f.total_volume), 0)      AS volume_medio,
    ROUND(AVG(f.current_price_usd), 4) AS preco_medio
FROM fato_precos f
JOIN dim_moeda m ON f.moeda_sk = m.moeda_sk
GROUP BY m.name, m.symbol, m.categoria
ORDER BY volume_medio DESC
LIMIT 10;


-- 5. Ranking diário com window function
SELECT
    d.date,
    m.name,
    m.symbol,
    f.current_price_usd,
    f.market_cap,
    RANK() OVER (
        PARTITION BY d.date
        ORDER BY f.market_cap DESC
    ) AS rank_market_cap
FROM fato_precos f
JOIN dim_moeda m ON f.moeda_sk = m.moeda_sk
JOIN dim_data  d ON f.data_sk  = d.data_sk
ORDER BY d.date DESC, rank_market_cap;


-- 6. Dias com maior volatilidade média do mercado
SELECT
    d.date,
    d.weekday,
    ROUND(AVG(ABS(f.price_change_pct_24h)), 2) AS volatilidade_media,
    COUNT(*)                                    AS qtd_moedas
FROM fato_precos f
JOIN dim_data d ON f.data_sk = d.data_sk
GROUP BY d.date, d.weekday
ORDER BY volatilidade_media DESC;
