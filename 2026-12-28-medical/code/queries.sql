-- Cross-check 1: England totals and performance, October 2026
SELECT Standard_or_Item,
       Total,
       Within,
       After,
       ROUND(100.0 * Within / Total, 2) AS performance_pct
FROM october
WHERE Org_Code = 'Total'
  AND Cancer_Type = 'ALL CANCERS'
  AND Referral_Route_or_Stage IN ('ALL ROUTES', 'ALL STAGES')
  AND (Treatment_Modality = 'ALL MODALITIES' OR Treatment_Modality IS NULL)
ORDER BY Standard_or_Item;

-- Cross-check 2: provider rows reconcile to the England total
SELECT Standard_or_Item,
       COUNT(*) AS providers,
       SUM(Total) AS provider_total,
       SUM(Within) AS provider_within,
       ROUND(100.0 * SUM(Within) / SUM(Total), 2) AS performance_pct
FROM october
WHERE Org_Code != 'Total'
  AND Cancer_Type = 'ALL CANCERS'
  AND Referral_Route_or_Stage IN ('ALL ROUTES', 'ALL STAGES')
  AND (Treatment_Modality = 'ALL MODALITIES' OR Treatment_Modality IS NULL)
GROUP BY Standard_or_Item
ORDER BY Standard_or_Item;

-- Cross-check 3: 62-day performance by referral route, England
SELECT Referral_Route_or_Stage,
       Total,
       After AS breaches,
       ROUND(100.0 * Within / Total, 1) AS performance_pct
FROM october
WHERE Org_Code = 'Total'
  AND Standard_or_Item = '62D'
  AND Cancer_Type = 'ALL CANCERS'
  AND Treatment_Modality = 'ALL MODALITIES'
  AND Referral_Route_or_Stage != 'ALL ROUTES'
ORDER BY performance_pct;

-- Cross-check 4: worst 62-day cancer types, England
SELECT Cancer_Type,
       Total,
       After AS breaches,
       ROUND(100.0 * Within / Total, 1) AS performance_pct
FROM october
WHERE Org_Code = 'Total'
  AND Standard_or_Item = '62D'
  AND Cancer_Type != 'ALL CANCERS'
  AND Referral_Route_or_Stage = 'ALL ROUTES'
  AND Treatment_Modality = 'ALL MODALITIES'
ORDER BY performance_pct
LIMIT 6;
