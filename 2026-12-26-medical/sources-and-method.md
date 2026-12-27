# Sources and method, 26 December 2026 medical dashboard

Topic: NHS ambulance response and hospital handover, England, November 2026.
Chosen because 24 December covered A&E and 25 December covered RTT waiting times.

## Source
- Publication page: https://www.england.nhs.uk/statistics/statistical-work-areas/ambulance-quality-indicators/
- Raw file downloaded: AmbSYS November 2018 to November 2026 (CSV, published 10 December 2026)
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/AmbSYS-to-Nov-2026-al53y.csv
  Saved as data/raw/AmbSYS-to-Nov-2026.csv (2,128 rows, 153 columns, 0 duplicates)
  SHA256: 3a4614d8dc25b415e2ede5e7fc51720d3bbaf9e3eb702266ef635c709b187688
- Definitions file: 20260130 AmbSYS AmbCO indicator list (Excel)
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/01/20260130-AmbSYS-AmbCO-indicator-list.xlsx
  Saved as data/raw/20260130-AmbSYS-AmbCO-indicator-list.xlsx
  SHA256: f79dfde7397596d8423477d390edecf234f340c5fbbdfcd82fa2cbd19cb115eb
- Period analysed: November 2026, with November 2025, October 2026, monthly
  January 2024 to November 2026 and 12-month windows for context. England.
- Benchmarks only (not findings): NHS Constitution ambulance standards,
  Category 1 mean 7 min and 90th centile 15 min; Category 2 mean 18 min and
  90th centile 40 min; Category 3 90th centile 120 min; Category 4 90th centile 180 min.

## Cleaning and calculation (code/analysis.py, code/queries.sql)
1. Read raw CSV, checked shape (2,128 x 153) and duplicates (0).
2. Converted NHS '.' missing codes and blanks to null; converted all indicator
   columns to numeric. Raw times are seconds, converted to minutes.
3. Indicator codes mapped from the NHS England indicator list, for example
   A1 999 calls answered, A7 all incidents, A8/A10/A11/A12 Category 1/2/3/4
   incident counts, A24/A30/A33/A36 total response times, A26/A32/A35/A38
   90th centiles, A140 to A148 handover counts and times.
4. Every mean recomputed as total time divided by incident count, not copied
   from the published mean column. Check: Category 2 total/count = 2,210.8
   seconds against the reported rounded mean of 2,211 seconds.
5. Reconciliation: the 11 ambulance services sum exactly to the England row
   for November 2026, 957,582 calls and 894,930 incidents. Region rows were
   excluded from service cuts to avoid double counting.
6. Category mix uses categorised Category 1 to 4 incidents (638,521) as the
   denominator. Category 1T is a subset of Category 1 and is not added again.
7. Handover percentages use handovers with known time (408,009) as the
   denominator; 17,586 handovers with unknown time are reported as a limitation.
   Hours beyond 30 minutes = A147 total seconds / 3,600.
8. 12-month means are incident-weighted: sum of total time over sum of
   incidents, December 2025 to November 2026 against the prior 12 months.
9. SQL cross-checks in SQLite for the service range, slowest five services and
   monthly rank context (data/clean/sql_check_1 to 3.csv).

All findings were calculated from the raw rows. Published headlines were not copied.

## Key findings (findings)
- 957,582 calls answered, +10.0% year on year; 894,930 incidents, +11.5%.
- Category 2 mean 36.8 min (2.05x the 18 min standard), 90th centile 76.6 min;
  worst month of 2026, 5th worst of 35 months since January 2024.
- Category 1 mean 8.2 min, 90th centile 14.8 min (inside the 15 min standard).
- Handovers over 30 min 31.7%, over 60 min 10.5%; 97,174 hours beyond
  30 minutes, +36.9% year on year.
- Service Category 2 range 22.0 min (North East) to 50.3 min (East Midlands),
  2.29x. West Midlands Category 2 mean 29.4 min but worst mean handover,
  64.5 min, holding 31.9% of England time beyond 30 minutes on 11.1% of calls.
- 12-month Category 2 mean improved to 30.8 min from 31.8 min.

## Outputs
- dashboard.png (1600x2000, navy/NHS blue/amber design, rotated from
  25 December light cream; footer "Analysis by Emmanuel Chukwukereuba", right "CLE")
- caption.txt (write-up: problem, source, cleaning, KPIs, findings, limitations,
  recommendation, exactly 5 hashtags)
- data/clean/: kpis.json, england_monthly_2024_2026.csv, trusts_nov2026.csv,
  sql_check_1.csv, sql_check_2.csv, sql_check_3.csv
- code/analysis.py, code/queries.sql, code/make_dashboard.py

Approval first. Emmanuel posts himself. Muse does not post to LinkedIn.
