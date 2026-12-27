-- Cross-check 1: trust Category 2 range and median inputs, November 2026
SELECT COUNT(*) AS trusts, MIN(c2_mean_min) AS fastest_c2_mean_min,
       MAX(c2_mean_min) AS slowest_c2_mean_min,
       MAX(c2_mean_min) / MIN(c2_mean_min) AS range_multiple,
       SUM(A1) AS trust_calls_total, SUM(beyond30_hours) AS beyond30_hours_total
FROM trusts;
-- Cross-check 2: slowest five Category 2 services with handover burden
SELECT service, ROUND(c2_mean_min,1) AS c2_mean_min, ROUND(c2_p90_min,1) AS c2_p90_min,
       ROUND(handover_over30_pct,1) AS handover_over30_pct
FROM trusts ORDER BY c2_mean_min DESC LIMIT 5;
-- Cross-check 3: November 2026 rank context, England monthly 2024-2026
SELECT COUNT(*) AS months, MAX(c2_mean_min) AS worst_c2_mean_min,
       AVG(c2_mean_min) AS avg_monthly_c2_mean_min
FROM monthly;
