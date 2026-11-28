-- Distribuição da frota brasileira por faixa de idade.
SELECT
    CASE
        WHEN idade <= 3  THEN '0 a 3 anos'
        WHEN idade <= 9  THEN '4 a 9 anos'
        WHEN idade <= 14 THEN '10 a 14 anos'
        WHEN idade <= 19 THEN '15 a 19 anos'
        ELSE '20 anos ou mais'
    END AS faixa,
    MIN(idade) AS ordem,
    SUM(qtd) AS veiculos,
    ROUND(100.0 * SUM(qtd) / SUM(SUM(qtd)) OVER (), 1) AS pct
FROM frota_ano_fabricacao
GROUP BY faixa
ORDER BY ordem;
