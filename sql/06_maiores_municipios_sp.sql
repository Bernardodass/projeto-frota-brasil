-- Peso da cidade de São Paulo e dos maiores municípios paulistas na frota do estado.
SELECT
    municipio,
    SUM(qtd) AS veiculos,
    ROUND(100.0 * SUM(qtd) / SUM(SUM(qtd)) OVER (), 1) AS pct_do_estado,
    ROUND(100.0 * SUM(qtd) FILTER (WHERE tipo IN ('motocicleta', 'motoneta')) / SUM(qtd), 1) AS motos_pct
FROM frota_municipio_tipo
WHERE uf = 'SP'
GROUP BY municipio
ORDER BY veiculos DESC
LIMIT 10;
