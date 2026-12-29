-- UK public sector finances, November 2026
-- Table psf is loaded from data/clean/ons_public_sector_finances_monthly.csv
-- in code/analysis.py. Outputs are saved in data/clean/sql_*.csv.

-- Financial year totals, April to November, both years (£ billion)
SELECT SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                THEN borrowing_gbp_m END) / 1000.0 AS fy26_borrowing_bn,
       SUM(CASE WHEN month BETWEEN '2025-04-01' AND '2025-11-01'
                THEN borrowing_gbp_m END) / 1000.0 AS fy25_borrowing_bn,
       SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                THEN current_deficit_gbp_m END) / 1000.0 AS fy26_current_bn,
       SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                THEN receipts_gbp_m END) / 1000.0 AS fy26_receipts_bn,
       SUM(CASE WHEN month BETWEEN '2026-04-01' AND '2026-11-01'
                THEN ps_interest_gbp_m END) / 1000.0 AS fy26_interest_bn
FROM psf;

-- November comparison: borrowing, day-to-day deficit, net investment, debt
SELECT month,
       borrowing_gbp_m / 1000.0 AS borrowing_bn,
       current_deficit_gbp_m / 1000.0 AS current_deficit_bn,
       net_investment_gbp_m / 1000.0 AS net_investment_bn,
       net_debt_gbp_bn,
       net_debt_pct_gdp
FROM psf
WHERE month IN ('2025-11-01', '2026-11-01')
ORDER BY month;
