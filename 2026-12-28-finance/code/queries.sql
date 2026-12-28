-- Cross-checks run against the cleaned monthly table (boe_monthly_clean.csv).
-- Table: boe (month, approvals_purchase, approvals_remortgage,
--             net_mortgage_lending_gbp_m, consumer_credit_growth_pct,
--             rate_new_mortgages_pct, rate_stock_mortgages_pct, bank_rate_pct)

-- Latest complete month
SELECT month, approvals_purchase, approvals_remortgage, consumer_credit_growth_pct
FROM boe
ORDER BY month DESC
LIMIT 1;

-- Highest house purchase approvals month in 2026
SELECT month, approvals_purchase
FROM boe
WHERE month LIKE '2026%'
ORDER BY approvals_purchase DESC
LIMIT 1;

-- Six-month average approvals before October 2026
SELECT ROUND(AVG(approvals_purchase)) AS avg_approvals
FROM (
    SELECT approvals_purchase
    FROM boe
    WHERE month < '2026-10'
    ORDER BY month DESC
    LIMIT 6
);

-- New mortgage rate premium over the outstanding stock, in basis points
SELECT month,
       ROUND((rate_new_mortgages_pct - rate_stock_mortgages_pct) * 100) AS premium_bp
FROM boe
WHERE month >= '2026-01'
ORDER BY month;
