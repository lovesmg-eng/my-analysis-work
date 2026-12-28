# Company insolvency risk assessment, England and Wales, November 2026

## Dataset source
Insolvency Service, Company Insolvency Statistics November 2026, published 18 December 2026.
https://www.gov.uk/government/statistics/company-insolvencies-november-2026
Files downloaded 28 December 2026 into `data/raw/`: long-run monthly CSV (January 2000 to November 2026),
its metadata CSV, and the Excel data tables (Table 1a seasonally adjusted, Table 1c industry by SIC section).
Licence: Open Government Licence 3.0.

## Method
1. Cleaned the long-run CSV: `[x]`/`[z]` codes to missing, kept England and Wales seasonally adjusted
   totals, compulsory liquidations, CVLs, administrations, CVA counts and 12-month rates per 10,000 companies.
2. Summed Table 1c SIC-section rows over December 2025 to November 2026 and the prior 12 months;
   calculated change, percentage change and share of the 22,628 total. Sector sum reconciles to the Table 1c total row.
3. KPIs: November month-on-month and year-on-year change; 12-month rate against November 2025, the
   February 2024 recent peak (57.6) and the 2016 to 2019 average rate (44.8); three-month average against
   the prior three months and the same months in 2025; top-three/top-five sector concentration;
   November procedure shares; 12-month change by procedure.
4. SQL checks in `code/queries.sql`, outputs in `data/clean/sql_*.csv`. Calculations in `code/analysis.py`,
   dashboard in `code/make_dashboard.py`, KPI values in `data/clean/kpis.json`.

## Risk rating basis
AMBER overall: level AMBER (rate 9.9% above the 2016 to 2019 average), trend GREEN (12-month total down 6.2%),
concentration AMBER (top three sectors 45.6%), procedure mix AMBER (91.3% liquidations),
sector watch RED (real estate up 28.4%).

## Limitations
Provisional, revised monthly; registration date not failure date; sector counts not seasonally adjusted,
latest-month industry coding may be incomplete; counts exclude debt size, employment and creditor losses;
solvent closures (members' voluntary liquidations, dissolutions) are excluded.

Analysis by Emmanuel Chukwukereuba | CLE
