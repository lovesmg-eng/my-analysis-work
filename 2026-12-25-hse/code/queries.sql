-- sql_reconcile_2025_26
SELECT w.year, w.days_k AS total_days_k, t.days_k AS illness_days_k,
          i.inj_days_k, t.days_k+i.inj_days_k AS illness_plus_injury_k,
          w.days_k-(t.days_k+i.inj_days_k) AS residual_k
   FROM wdl w JOIN typ t ON t.year=w.year AND t."Type of illness"='All illness'
   JOIN inj i ON i.year=w.year WHERE w.year IN ('2018/19','2023/24','2024/25','2025/26');

-- sql_type_shares_2025_26
SELECT "Type of illness" AS type, cases_k, days_k, per_case,
     ROUND(100.0*cases_k/(SELECT cases_k FROM typ WHERE year='2025/26' AND Level='All'),1) AS case_share_pct,
     ROUND(100.0*days_k/(SELECT days_k FROM typ WHERE year='2025/26' AND Level='All'),1) AS days_share_pct
   FROM typ WHERE year='2025/26' AND Level='Main' ORDER BY days_k DESC;

-- sql_industry_2025_26
SELECT Industry, cases_k, rate, days_k, per_worker FROM ind
   WHERE year='2025/26' AND Level='Section' AND rate IS NOT NULL ORDER BY rate DESC;

-- sql_trend
SELECT w.year, w.days_k, w.per_worker, i.inj_days_k,
     ROUND(100.0*(w.days_k-i.inj_days_k)/w.days_k,1) AS illness_share_of_days_pct
   FROM wdl w LEFT JOIN inj i ON i.year=w.year
   WHERE w.year>='2014/15' ORDER BY w.year;