-- Cross-checks on data/clean/weekly_sales_by_sector.csv
-- (average weekly sales, GBP million, not seasonally adjusted).

-- Headline: January 2026 against December 2025, excluding fuel.
SELECT
  (SELECT all_ex_fuel FROM weekly WHERE date = '2026-01-01') AS jan_2026,
  (SELECT all_ex_fuel FROM weekly WHERE date = '2025-12-01') AS dec_2025,
  ((SELECT all_ex_fuel FROM weekly WHERE date = '2026-01-01') /
   (SELECT all_ex_fuel FROM weekly WHERE date = '2025-12-01') - 1) * 100
   AS drop_pct;

-- Every January drop since 2001, for the median and the ranking.
SELECT CAST(strftime('%Y', j.date) AS INTEGER) AS january_year,
       (j.all_ex_fuel / d.all_ex_fuel - 1) * 100 AS drop_pct
FROM weekly j
JOIN weekly d ON d.date = date(j.date, '-1 month')
WHERE strftime('%m', j.date) = '01'
  AND j.date >= '2001-01-01'
ORDER BY january_year;

-- Sector drops, January 2026.
SELECT
  (SELECT clothing FROM weekly WHERE date = '2026-01-01') /
  (SELECT clothing FROM weekly WHERE date = '2025-12-01') - 1 AS clothing,
  (SELECT household_goods FROM weekly WHERE date = '2026-01-01') /
  (SELECT household_goods FROM weekly WHERE date = '2025-12-01') - 1
   AS household_goods,
  (SELECT alcohol_tobacco_shops FROM weekly WHERE date = '2026-01-01') /
  (SELECT alcohol_tobacco_shops FROM weekly WHERE date = '2025-12-01') - 1
   AS alcohol_tobacco_shops;
