-- Idade da frota por UF: média ponderada, mediana e % de veículos com 10+ e 20+ anos.
-- Veículos com 10 anos ou mais costumam sair da garantia e da rede de concessionárias,
-- e é aí que a manutenção passa a ser feita com peças do mercado de reposição.
WITH acumulado AS (
    SELECT
        uf, idade, qtd,
        SUM(qtd) OVER (PARTITION BY uf ORDER BY idade) AS acumulado,
        SUM(qtd) OVER (PARTITION BY uf)               AS total_uf
    FROM (SELECT uf, idade, SUM(qtd) AS qtd FROM frota_ano_fabricacao GROUP BY uf, idade)
),
mediana AS (
    SELECT uf, MIN(idade) AS idade_mediana
    FROM acumulado
    WHERE acumulado >= total_uf / 2.0
    GROUP BY uf
)
SELECT
    f.uf,
    SUM(f.qtd)                                                       AS veiculos,
    ROUND(SUM(f.idade * f.qtd) / SUM(f.qtd), 1)                      AS idade_media,
    m.idade_mediana,
    ROUND(100.0 * SUM(f.qtd) FILTER (WHERE f.idade >= 10) / SUM(f.qtd), 1) AS pct_10_mais,
    ROUND(100.0 * SUM(f.qtd) FILTER (WHERE f.idade >= 20) / SUM(f.qtd), 1) AS pct_20_mais
FROM frota_ano_fabricacao f
JOIN mediana m USING (uf)
GROUP BY f.uf, m.idade_mediana
ORDER BY idade_media DESC;
