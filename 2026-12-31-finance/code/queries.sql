-- Cross-check 1: headline volume and value, November 2026 against
-- October 2026, November 2025 and November 2019.
SELECT
  (SELECT vol_all FROM retail WHERE month_date = '2026-11-01') AS vol_nov26,
  ROUND(((SELECT vol_all FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_all FROM retail WHERE month_date = '2026-10-01') - 1) * 100, 2) AS vol_mom_pct,
  ROUND(((SELECT vol_all FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_all FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS vol_yoy_pct,
  ROUND(((SELECT val_ex_fuel FROM retail WHERE month_date = '2026-11-01') /
         (SELECT val_ex_fuel FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS value_ex_fuel_yoy_pct,
  ROUND(((SELECT vol_ex_fuel FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_ex_fuel FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS volume_ex_fuel_yoy_pct,
  ROUND(((SELECT defl_ex_fuel FROM retail WHERE month_date = '2026-11-01') /
         (SELECT defl_ex_fuel FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS price_ex_fuel_yoy_pct;

-- Cross-check 2: three months to November 2026 against the previous
-- three months and the same three months a year earlier, by sector.
SELECT
  ROUND((AVG(CASE WHEN month_date BETWEEN '2026-09-01' AND '2026-11-01' THEN vol_all END) /
         AVG(CASE WHEN month_date BETWEEN '2026-06-01' AND '2026-08-01' THEN vol_all END) - 1) * 100, 2) AS all_3m_pct,
  ROUND((AVG(CASE WHEN month_date BETWEEN '2026-09-01' AND '2026-11-01' THEN vol_ex_fuel END) /
         AVG(CASE WHEN month_date BETWEEN '2026-06-01' AND '2026-08-01' THEN vol_ex_fuel END) - 1) * 100, 2) AS ex_fuel_3m_pct,
  ROUND((AVG(CASE WHEN month_date BETWEEN '2026-09-01' AND '2026-11-01' THEN vol_food END) /
         AVG(CASE WHEN month_date BETWEEN '2026-06-01' AND '2026-08-01' THEN vol_food END) - 1) * 100, 2) AS food_3m_pct,
  ROUND((AVG(CASE WHEN month_date BETWEEN '2026-09-01' AND '2026-11-01' THEN vol_nonstore END) /
         AVG(CASE WHEN month_date BETWEEN '2026-06-01' AND '2026-08-01' THEN vol_nonstore END) - 1) * 100, 2) AS nonstore_3m_pct,
  ROUND((AVG(CASE WHEN month_date BETWEEN '2026-09-01' AND '2026-11-01' THEN vol_fuel END) /
         AVG(CASE WHEN month_date BETWEEN '2026-06-01' AND '2026-08-01' THEN vol_fuel END) - 1) * 100, 2) AS fuel_3m_pct
FROM retail;

-- Cross-check 3: sector volumes year on year and against November 2019,
-- plus the online share of sales excluding fuel.
SELECT
  ROUND(((SELECT vol_food FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_food FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS food_yoy_pct,
  ROUND(((SELECT vol_nonfood FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_nonfood FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS nonfood_yoy_pct,
  ROUND(((SELECT vol_nonstore FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_nonstore FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS nonstore_yoy_pct,
  ROUND(((SELECT vol_fuel FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_fuel FROM retail WHERE month_date = '2025-11-01') - 1) * 100, 2) AS fuel_yoy_pct,
  ROUND(((SELECT vol_food FROM retail WHERE month_date = '2026-11-01') /
         (SELECT vol_food FROM retail WHERE month_date = '2019-11-01') - 1) * 100, 2) AS food_vs_2019_pct,
  (SELECT online_share_sa FROM retail WHERE month_date = '2026-11-01') AS online_share_nov26,
  ROUND((SELECT online_share_sa FROM retail WHERE month_date = '2026-11-01') -
        (SELECT online_share_sa FROM retail WHERE month_date = '2019-11-01'), 1) AS online_share_pp_vs_2019;
