-- UK household debt risk, Quarter 3 2026
-- Source table: household (cleaned from ONS UKEA, released 22 December 2026)

-- Latest position and reconciliation to the published ratio
SELECT quarter,
       ROUND(loans_liability_gbp_m / 1000.0, 1) AS debt_bn,
       ROUND(debt_income_calculated_pct, 2) AS debt_income_pct,
       ROUND(debt_income_ratio_published, 1) AS published_pct,
       ROUND(interest_burden_pct_income, 2) AS interest_burden_pct
FROM household
ORDER BY year DESC, q DESC
LIMIT 5;

-- Annual history of the debt to income ratio
SELECT substr(quarter, 1, 4) AS year,
       ROUND(AVG(debt_income_calculated_pct), 1) AS avg_ratio_pct,
       ROUND(MAX(debt_income_calculated_pct), 1) AS max_ratio_pct
FROM household
WHERE year BETWEEN 2005 AND 2026
GROUP BY year
ORDER BY year;

-- Stress test: 1 percentage point on the average rate paid on the loan stock
SELECT quarter,
       ROUND(loans_liability_gbp_m * 0.01 / 1000.0, 1) AS extra_interest_bn
FROM household
ORDER BY year DESC, q DESC
LIMIT 1;
