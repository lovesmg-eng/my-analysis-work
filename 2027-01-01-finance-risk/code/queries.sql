-- Cross-checks for the UK unsecured consumer credit risk assessment.
-- Tables are loaded from the Bank of England series in code/analysis.py:
-- monthly(date, total_m, card_m, other_m, net_flow_m, net_card_flow_m)
-- writeoffs(quarter_end, card_m, other_m, total_m)

-- 1. Balance growth and card share, latest 13 months
SELECT a.date,
       ROUND(100.0 * (a.total_m / b.total_m - 1), 2) AS consumer_growth_pct,
       ROUND(100.0 * (a.card_m / b.card_m - 1), 2) AS card_growth_pct,
       ROUND(100.0 * a.card_m / a.total_m, 1) AS card_share_pct
FROM monthly a
JOIN monthly b
  ON b.date = date(a.date, '-12 months', '+1 day', '-1 day')
WHERE a.date >= '2025-10-31'
ORDER BY a.date;

-- 2. Net borrowing over the 12 months to October 2026
SELECT COUNT(*) AS months,
       ROUND(SUM(net_flow_m) / 1000, 1) AS net_12m_bn,
       ROUND(SUM(net_card_flow_m) / 1000, 1) AS net_card_12m_bn
FROM monthly
WHERE date > '2025-10-31';

-- 3. Write-offs over the four quarters to Q3 2026
SELECT COUNT(*) AS quarters,
       SUM(card_m) AS card_writeoffs_m,
       SUM(other_m) AS other_writeoffs_m,
       SUM(total_m) AS total_m
FROM (SELECT * FROM writeoffs ORDER BY quarter_end DESC LIMIT 4);
