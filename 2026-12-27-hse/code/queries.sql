-- HSE Costs to Britain 2024/25: SQL cross-checks
-- Tables loaded from the cleaned CSVs in data/clean/.

-- 1. Who bears the cost in 2024/25 (share of total cost to society)
SELECT cost_bearer, central_gbp_m,
       ROUND(100.0 * central_gbp_m /
         (SELECT central_gbp_m FROM bearer
          WHERE year = '2024/25' AND cost_bearer = 'Total costs to society'), 1) AS share_pct
FROM bearer
WHERE year = '2024/25' AND cost_bearer != 'Total costs to society';

-- 2. Ill health against injury, latest year and 2019/20 baseline
SELECT year, incident_type, central_gbp_m, ci_low_gbp_m, ci_high_gbp_m
FROM incident
WHERE year IN ('2019/20', '2024/25')
  AND incident_type IN ('Ill health - All', 'Injury- Fatalility and Non-fatal',
                        'Total costs of injury and ill health')
ORDER BY incident_type, year;

-- 3. Largest industry costs, 2024/25 (ill health and injury combined)
SELECT industry, central_gbp_m
FROM industry
WHERE cost_due_to = 'Ill health and injury'
ORDER BY central_gbp_m DESC
LIMIT 4;
