-- Age of known exploited vulnerabilities, CISA KEV catalogue 2026.12.23
-- Table: kev (clean catalogue with cve_year, added_year, age_years, age_band)
-- age_years = added_year - cve_year (year in the CVE ID)

-- Headline cross-check: 2026 additions
SELECT COUNT(*) AS n,
       SUM(CASE WHEN age_years >= 5 THEN 1 ELSE 0 END) AS age_5plus,
       SUM(CASE WHEN age_years >= 10 THEN 1 ELSE 0 END) AS age_10plus,
       SUM(CASE WHEN age_years = 0 THEN 1 ELSE 0 END) AS same_year
FROM kev
WHERE added_year = 2026;

-- Age bands, whole catalogue against 2026 additions
SELECT age_band,
       COUNT(*) AS all_n,
       SUM(CASE WHEN added_year = 2026 THEN 1 ELSE 0 END) AS added_2026_n
FROM kev
GROUP BY age_band;

-- Year added: the 2022 backfill carries most of the old flaws
SELECT added_year,
       COUNT(*) AS n,
       SUM(CASE WHEN age_years >= 5 THEN 1 ELSE 0 END) AS age_5plus,
       ROUND(100.0 * SUM(CASE WHEN age_years >= 5 THEN 1 ELSE 0 END) / COUNT(*), 1)
           AS age_5plus_pct
FROM kev
GROUP BY added_year
ORDER BY added_year;

-- Oldest flaws added in 2026
SELECT cveID, vendorProject, product, dateAdded, age_years
FROM kev
WHERE added_year = 2026 AND age_years >= 5
ORDER BY age_years DESC, dateAdded;
