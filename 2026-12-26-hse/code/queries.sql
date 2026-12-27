-- Cross-checks run against the cleaned paragraph-level table
-- (data/clean/dangerous_occurrences_clean.csv, level = 'Paragraph').

-- 1. Annual total, release-or-escape group (paragraphs 10, 26, 27)
--    and electrical group (paragraphs 3, 4)
SELECT year,
       SUM(count) AS total,
       SUM(CASE WHEN paragraph_no IN (10, 26, 27) THEN count ELSE 0 END) AS release_group,
       SUM(CASE WHEN paragraph_no IN (3, 4) THEN count ELSE 0 END) AS electrical
FROM para
GROUP BY year
ORDER BY year;

-- 2. Share of the 2025/26 total by paragraph
SELECT paragraph_no, description, count,
       ROUND(100.0 * count / SUM(count) OVER (), 1) AS share_pct
FROM para
WHERE year = '2025/26'
ORDER BY count DESC
LIMIT 10;

-- 3. Contribution to the year-on-year increase
SELECT a.paragraph_no, a.description,
       a.count - b.count AS change_n
FROM para a
JOIN para b ON b.paragraph_no = a.paragraph_no AND b.year = '2024/25'
WHERE a.year = '2025/26'
ORDER BY change_n DESC
LIMIT 10;
