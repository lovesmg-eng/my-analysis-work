-- Cross-checks run on the cleaned tables in analysis.py (SQLite)
SELECT "Job Role" AS role, "Vacant posts" AS vacant,
  ROUND(100.0 * "Vacant posts" /
    (SELECT "Vacant posts" FROM roles WHERE "Job Role" = 'All job roles'), 1) AS share_pct
FROM roles
WHERE "Job Role" IN ('Direct care','Managers','Regulated professions','Other');

SELECT region, vacant_posts,
  ROUND(100.0 * vacant_posts / SUM(vacant_posts) OVER (), 1) AS share_pct
FROM regions
ORDER BY vacancy_rate DESC;
