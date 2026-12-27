-- Cross-checks run in analysis.py against the cleaned KEV table (SQLite).
-- KPI 1: additions, distinct vendors and known-ransomware count by year added
SELECT added_year, COUNT(*) AS additions,
       SUM(ransomware_known) AS ransomware_known,
       COUNT(DISTINCT vendorProject) AS vendors
FROM kev GROUP BY added_year ORDER BY added_year;

-- KPI 2: like-for-like additions, 1 Jan to 23 Dec (2026 catalogue ends 23 Dec)
SELECT added_year, COUNT(*) AS additions_jan1_dec23
FROM kev
WHERE strftime('%m-%d', dateAdded) <= '12-23'
GROUP BY added_year ORDER BY added_year;

-- KPI 3: vendor concentration in 2026
SELECT vendorProject, COUNT(*) AS additions_2026,
       ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM kev WHERE added_year=2026),1) AS share_pct
FROM kev WHERE added_year=2026
GROUP BY vendorProject ORDER BY additions_2026 DESC LIMIT 8;
