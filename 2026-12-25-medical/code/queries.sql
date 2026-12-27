-- Cross-checks run in analysis.py (SQLite) on cleaned tables in data/clean/
-- Top 5 specialty concentration
SELECT SUM(share_pct) AS top5_share_pct
FROM (SELECT share_pct FROM specialty ORDER BY incomplete DESC LIMIT 5);

-- Provider variation range (providers with at least 5,000 incomplete pathways)
SELECT COUNT(*) AS providers, MIN(pct_le18) AS min_pct, MAX(pct_le18) AS max_pct
FROM provider_big;
