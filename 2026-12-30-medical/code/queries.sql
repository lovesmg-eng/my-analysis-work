-- Cross-checks run against the cleaned provider table
-- (data/clean/providers_by_sector.csv). Outputs saved as sql_check_*.csv.

-- 1. Sector totals and general and acute occupancy by quarter
SELECT quarter, COUNT(*) providers,
       ROUND(SUM(available_total), 1) available_total,
       ROUND(SUM(occupied_total), 1) occupied_total,
       ROUND(100.0 * SUM(occupied_general_acute) / SUM(available_general_acute), 2) ga_occupancy_pct
FROM providers
GROUP BY quarter;

-- 2. Acute trust occupancy thresholds, Q2 2026/27
--    Trusts with at least 100 general and acute beds; the one trust
--    reporting zero occupied beds is excluded from rankings.
SELECT COUNT(*) acute_100plus,
       SUM(occupancy_general_acute >= 0.92) at_92,
       SUM(occupancy_general_acute >= 0.95) at_95,
       SUM(occupancy_general_acute >= 0.98) at_98,
       SUM(free_general_acute < 20) free_under_20
FROM providers
WHERE quarter = '2026Q2'
  AND available_general_acute >= 100
  AND occupied_general_acute > 0;

-- 3. Midlands acute trusts, Q2 2026/27 (region code Y60)
SELECT COUNT(*) acute_100plus,
       ROUND(SUM(available_general_acute), 1) available_ga,
       ROUND(100.0 * SUM(occupied_general_acute) / SUM(available_general_acute), 2) occupancy_pct
FROM providers
WHERE quarter = '2026Q2'
  AND region_code = 'Y60'
  AND available_general_acute >= 100
  AND occupied_general_acute > 0;
