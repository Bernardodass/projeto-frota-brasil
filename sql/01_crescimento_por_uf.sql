-- Crescimento da frota em 12 meses (out/2025 -> out/2026), por UF.
-- Carros = automóvel + caminhonete + camioneta + utilitário. Motos = motocicleta + motoneta.
WITH base AS (
    SELECT
        uf, regiao, mes_ref,
        SUM(qtd) AS total,
        SUM(qtd) FILTER (WHERE tipo IN ('automovel', 'caminhonete', 'camioneta', 'utilitario')) AS carros,
        SUM(qtd) FILTER (WHERE tipo IN ('motocicleta', 'motoneta')) AS motos
    FROM frota_uf_tipo
    GROUP BY uf, regiao, mes_ref
),
lado_a_lado AS (
    SELECT
        a.uf, a.regiao,
        a.total  AS total_2025, b.total  AS total_2026,
        a.carros AS carros_2025, b.carros AS carros_2026,
        a.motos  AS motos_2025, b.motos  AS motos_2026
    FROM base a
    JOIN base b ON a.uf = b.uf
    WHERE a.mes_ref = '2025-10' AND b.mes_ref = '2026-10'
)
SELECT
    uf, regiao, total_2026,
    total_2026 - total_2025                               AS novos_veiculos,
    ROUND(100.0 * (total_2026 - total_2025) / total_2025, 2) AS cresc_total_pct,
    ROUND(100.0 * (carros_2026 - carros_2025) / carros_2025, 2) AS cresc_carros_pct,
    ROUND(100.0 * (motos_2026 - motos_2025) / motos_2025, 2)   AS cresc_motos_pct,
    ROUND(100.0 * motos_2026 / total_2026, 1)             AS motos_pct_da_frota
FROM lado_a_lado
ORDER BY cresc_total_pct DESC;
