-- Cross-check 1: national daily means, November 2026
SELECT metric_group, COUNT(*) AS daily_rows, ROUND(AVG(value), 1) AS daily_mean
FROM sitrep
WHERE level = 'National'
  AND metric_group IN ('NCTR', 'Discharges', 'NCTR not discharged')
GROUP BY metric_group;

-- Cross-check 2: pathway patients and days delayed, November 2026
SELECT metric, metric_group, value
FROM sitrep
WHERE level = 'National'
  AND metric LIKE 'Pathway % Total'
  AND metric_group IN ('Patients delayed', 'Days delayed')
ORDER BY metric, metric_group;

-- Cross-check 3: regional remaining share of patients no longer meeting
-- the criteria to reside, November 2026 daily means
SELECT region,
       ROUND(AVG(CASE WHEN metric_group = 'NCTR' THEN value END), 1) AS nctr_mean,
       ROUND(AVG(CASE WHEN metric_group = 'NCTR not discharged' THEN value END), 1) AS remaining_mean,
       ROUND(AVG(CASE WHEN metric_group = 'NCTR not discharged' THEN value END)
             / AVG(CASE WHEN metric_group = 'NCTR' THEN value END), 4) AS remaining_share
FROM sitrep
WHERE level = 'Region'
  AND metric_group IN ('NCTR', 'NCTR not discharged')
GROUP BY region
ORDER BY remaining_share DESC;
