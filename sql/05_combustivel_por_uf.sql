-- Participação de cada grupo de combustível na frota, por UF (pivot em SQL).
SELECT
    uf,
    SUM(qtd) AS veiculos,
    ROUND(100.0 * SUM(qtd) FILTER (WHERE grupo = 'Flex')     / SUM(qtd), 1) AS flex_pct,
    ROUND(100.0 * SUM(qtd) FILTER (WHERE grupo = 'Gasolina') / SUM(qtd), 1) AS gasolina_pct,
    ROUND(100.0 * SUM(qtd) FILTER (WHERE grupo = 'Diesel')   / SUM(qtd), 1) AS diesel_pct,
    ROUND(100.0 * SUM(qtd) FILTER (WHERE grupo IN ('Elétrico', 'Híbrido')) / SUM(qtd), 2) AS eletrificados_pct,
    SUM(qtd) FILTER (WHERE grupo IN ('Elétrico', 'Híbrido')) AS eletrificados
FROM frota_combustivel
GROUP BY uf
ORDER BY eletrificados_pct DESC;
