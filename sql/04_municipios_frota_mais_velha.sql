-- Municípios com pelo menos 100 mil veículos onde a frota é mais velha:
-- onde há mais demanda potencial por peças de reposição.
SELECT
    uf, municipio,
    SUM(qtd)                                                     AS veiculos,
    ROUND(SUM(idade * qtd) / SUM(qtd), 1)                        AS idade_media,
    ROUND(100.0 * SUM(qtd) FILTER (WHERE idade >= 10) / SUM(qtd), 1) AS pct_10_mais,
    SUM(qtd) FILTER (WHERE idade >= 10)                          AS veiculos_10_mais
FROM frota_ano_fabricacao
GROUP BY uf, municipio
HAVING SUM(qtd) >= 100000
ORDER BY pct_10_mais DESC
LIMIT 20;
