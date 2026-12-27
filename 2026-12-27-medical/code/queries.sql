-- Cross-checks run in SQLite against the provider-by-test table (dm01)
-- 1. England totals and 6+ week share
SELECT COUNT(*) rows_, SUM(waiting) waiting, SUM(wait6) wait6,
       ROUND(100.0*SUM(wait6)/SUM(waiting),2) pct6 FROM dm01;
-- 2. Five tests with the highest 6+ week share
SELECT "Diagnostic Test Name" test, SUM(waiting) waiting,
       ROUND(100.0*SUM(wait6)/SUM(waiting),1) pct6
FROM dm01 GROUP BY 1 ORDER BY pct6 DESC LIMIT 5;
-- 3. Regional 6+ week share
SELECT "Regional Team Name" region, SUM(waiting) waiting,
       ROUND(100.0*SUM(wait6)/SUM(waiting),1) pct6
FROM dm01 GROUP BY 1 ORDER BY pct6 DESC;
