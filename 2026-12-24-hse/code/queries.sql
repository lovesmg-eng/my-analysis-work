-- trend_totals
SELECT f.year, f.fatal_workers,
         n.nonfatal_employees, n.specified, n.over7day,
         ROUND(100.0*n.specified/n.nonfatal_employees,1) AS specified_share_pct
  FROM kind_fatal f JOIN kind_nonfatal n ON f.year=n.year
  WHERE f.industry='All industries' AND f.accident_kind='All accident kinds'
    AND n.industry='All industries' AND n.accident_kind='All accident kinds'
  ORDER BY f.year;

-- fatal_kind_pooled_5yr
SELECT accident_kind, SUM(fatal_workers) AS fatal_5yr,
         ROUND(100.0*SUM(fatal_workers)/
           (SELECT SUM(fatal_workers) FROM kind_fatal
            WHERE industry='All industries' AND accident_kind='All accident kinds'
              AND year BETWEEN '2021/22' AND '2025/26'),1) AS share_pct
  FROM kind_fatal
  WHERE industry='All industries' AND accident_kind<>'All accident kinds'
    AND year BETWEEN '2021/22' AND '2025/26'
  GROUP BY accident_kind ORDER BY fatal_5yr DESC;

-- nonfatal_kind_pooled_3yr
SELECT accident_kind, SUM(nonfatal_employees) AS nonfatal_3yr,
         SUM(specified) AS specified_3yr,
         ROUND(100.0*SUM(nonfatal_employees)/
           (SELECT SUM(nonfatal_employees) FROM kind_nonfatal
            WHERE industry='All industries' AND accident_kind='All accident kinds'
              AND year BETWEEN '2023/24' AND '2025/26'),1) AS share_pct,
         ROUND(100.0*SUM(specified)/SUM(nonfatal_employees),1) AS specified_within_kind_pct
  FROM kind_nonfatal
  WHERE industry='All industries' AND accident_kind<>'All accident kinds'
    AND year BETWEEN '2023/24' AND '2025/26'
  GROUP BY accident_kind ORDER BY nonfatal_3yr DESC;

-- industry_fatal_pooled_5yr
SELECT industry, SUM(fatal_workers) AS fatal_5yr,
         ROUND(AVG(fatal_rate_per_100k),2) AS mean_annual_rate_per_100k,
         ROUND(100.0*SUM(fatal_workers)/
           (SELECT SUM(fatal_workers) FROM industry_fatal
            WHERE industry_level='All' AND year BETWEEN '2021/22' AND '2025/26'),1) AS share_pct
  FROM industry_fatal
  WHERE industry_level='Section' AND is_duplicate_aggregate=0
    AND year BETWEEN '2021/22' AND '2025/26'
  GROUP BY industry ORDER BY fatal_5yr DESC;

-- industry_latest
SELECT f.industry, f.fatal_workers, f.fatal_rate_per_100k,
         n.nonfatal_employees, n.nonfatal_rate_per_100k
  FROM industry_fatal f
  LEFT JOIN industry_nonfatal n
    ON f.industry=n.industry AND f.year=n.year AND n.industry_level='Section'
       AND n.is_duplicate_aggregate=0
  WHERE f.year='2025/26' AND f.industry_level='Section'
    AND f.is_duplicate_aggregate=0
  ORDER BY f.fatal_workers DESC;

-- violence_trend
SELECT year,
    SUM(CASE WHEN industry='All industries' THEN nonfatal_employees END) AS violence_all_industries,
    SUM(CASE WHEN industry='Human health and social work activities'
             THEN nonfatal_employees END) AS violence_health_social_work
  FROM kind_nonfatal WHERE accident_kind='Acts of violence'
  GROUP BY year ORDER BY year;

-- health_social_work_kinds_3yr
SELECT accident_kind, SUM(nonfatal_employees) AS nonfatal_3yr,
         ROUND(100.0*SUM(nonfatal_employees)/
           (SELECT SUM(nonfatal_employees) FROM kind_nonfatal
            WHERE industry='Human health and social work activities'
              AND accident_kind='All accident kinds'
              AND year BETWEEN '2023/24' AND '2025/26'),1) AS share_pct
  FROM kind_nonfatal
  WHERE industry='Human health and social work activities'
    AND accident_kind<>'All accident kinds'
    AND year BETWEEN '2023/24' AND '2025/26'
  GROUP BY accident_kind ORDER BY nonfatal_3yr DESC;
