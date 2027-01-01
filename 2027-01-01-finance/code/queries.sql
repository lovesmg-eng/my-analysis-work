-- Cross-checks for UK consumer price inflation, November 2026.
-- Run against data/clean/cpi_monthly_series.csv loaded as table `cpi`
-- and data/clean/division_rates_and_contributions.csv loaded as `divisions`.
-- Example (sqlite3 CLI):
--   .mode csv
--   .import data/clean/cpi_monthly_series.csv cpi
--   .import data/clean/division_rates_and_contributions.csv divisions

-- 1. Headline, core, goods and services 12-month rates, November 2026
SELECT
    ROUND((n."CPI all items" / o."CPI all items" - 1) * 100, 2)        AS cpi_12m_pct,
    ROUND((n."Core CPI (excl. energy, food, alcohol, tobacco)" /
           o."Core CPI (excl. energy, food, alcohol, tobacco)" - 1) * 100, 2)
                                                                       AS core_12m_pct,
    ROUND((n."CPI goods" / o."CPI goods" - 1) * 100, 2)                AS goods_12m_pct,
    ROUND((n."CPI services" / o."CPI services" - 1) * 100, 2)          AS services_12m_pct,
    ROUND((n."Vehicle fuels and lubricants" /
           o."Vehicle fuels and lubricants" - 1) * 100, 2)             AS vehicle_fuels_12m_pct,
    ROUND((n."Electricity, gas and other fuels" /
           o."Electricity, gas and other fuels" - 1) * 100, 2)         AS energy_12m_pct
FROM cpi n
JOIN cpi o ON CAST(o.year AS INTEGER) = CAST(n.year AS INTEGER) - 1 AND o.month = n.month
WHERE CAST(n.year AS INTEGER) = 2026 AND CAST(n.month AS INTEGER) = 11;

-- 2. Cumulative change since November 2019
SELECT
    ROUND((n."CPI all items" / o."CPI all items" - 1) * 100, 1)        AS cpi_since_nov_2019_pct,
    ROUND(100 * n."CPI all items" / o."CPI all items", 2)              AS basket_100_gbp_now_gbp,
    ROUND((n."04 Housing, water and fuels" /
           o."04 Housing, water and fuels" - 1) * 100, 1)              AS housing_since_nov_2019_pct,
    ROUND((n."01 Food and non-alcoholic drinks" /
           o."01 Food and non-alcoholic drinks" - 1) * 100, 1)         AS food_since_nov_2019_pct
FROM cpi n
JOIN cpi o ON CAST(o.year AS INTEGER) = 2019 AND CAST(o.month AS INTEGER) = 11
WHERE CAST(n.year AS INTEGER) = 2026 AND CAST(n.month AS INTEGER) = 11;

-- 3. Breadth and contributions across the 12 divisions
SELECT
    COUNT(*)                                                           AS divisions,
    SUM(CASE WHEN CAST(rate_12m_pct AS REAL) > 2.0 THEN 1 ELSE 0 END)                AS above_2pct,
    SUM(CASE WHEN CAST(rate_12m_pct AS REAL) > 3.6 THEN 1 ELSE 0 END)                AS above_3_6pct,
    ROUND(SUM(CAST(contribution_pp AS REAL)), 2)                                     AS contributions_sum_pp,
    ROUND(SUM(CASE WHEN division LIKE '04%' OR division LIKE '07%'
                   THEN CAST(contribution_pp AS REAL) ELSE 0 END), 2)                AS transport_housing_pp
FROM divisions;
