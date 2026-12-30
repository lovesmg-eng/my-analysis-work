-- Cross-checks run on the cleaned quarterly MLAR table (see analysis.py)
SELECT quarter,
       arrears_balances_gbp_m / 1000.0 AS arrears_bn,
       arrears_pct_of_balances,
       (band_5_7_5 + band_7_5_10 + band_10_plus + in_possession_pct)
         / arrears_pct_of_balances * 100 AS deep_share_pct,
       ltv_over_90,
       new_share_pct
FROM mlar
WHERE quarter IN ('2023 Q3', '2025 Q3', '2026 Q2', '2026 Q3')
ORDER BY quarter;

-- Arrears rate against its 2019 average and 2009 peak
SELECT MAX(arrears_pct_of_balances) AS peak_pct FROM mlar;
SELECT AVG(arrears_pct_of_balances) AS avg_2019_pct FROM mlar WHERE quarter LIKE '2019%';
