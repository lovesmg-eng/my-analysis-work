# Household debt risk: personal insolvency, November 2026

## Dataset source
Insolvency Service, Individual Insolvency Statistics November 2026,
published 18 December 2026, downloaded 29 December 2026.
https://www.gov.uk/government/statistics/individual-insolvencies-november-2026

Files used (in `data/raw/`):
- `long_run_series_nov2026.csv`: long-run monthly series, January 2000 to
  November 2026, England and Wales.
- `individual_insolvency_nov2026.xlsx`: accompanying data tables workbook.
- `metadata_long_run.csv`: variable definitions for the long-run series.

Series used: total individual insolvencies, bankruptcies, debt relief
orders and individual voluntary arrangements (seasonally adjusted);
12-month rolling rate per 10,000 adults; Breathing Space registrations
(not seasonally adjusted).

## Method
1. Downloaded the release files directly from GOV.UK
   (`data/raw/download-manifest.json`).
2. Treated `[z]` and `[x]` codes as missing, parsed month dates and aligned
   all series on month (`code/analysis.py`).
3. Defined KPIs: November 2026 total and rank in the series since 2000,
   12-month rolling totals and rate per 10,000 adults, IVA/DRO/bankruptcy
   shares over 12 months, September to November 3-month average against
   June to August, November against the 2016-19 monthly average, and
   Breathing Space registrations.
4. Calculated all KPIs from the downloaded series (`data/clean/kpis.json`)
   and cross-checked the latest months, 12-month composition and highest
   months in SQL (`code/queries.sql`, outputs in `data/clean/sql_*.csv`).
5. Reconciled November 2026 against the release commentary: 13,038 total,
   8,382 IVAs, 4,007 DROs, 649 bankruptcies, rate 29.2 per 10,000 adults
   (1 in 342), 5,439 Breathing Space registrations. All match.
6. Risk rating AMBER-RED (elevated and rising): near-record monthly level,
   rising 12-month rate, growth concentrated in IVAs, and falling Breathing
   Space registrations explained by tighter adviser criteria rather than
   lower need.

## Limitations
The 38% year-on-year rise overstates growth: November 2025 was depressed by
registration delays during a new case management system, and December 2025
cleared a backlog, which also lifts the 12-month total. Formal insolvency
excludes informal debt management plans. IVA and debt relief order
eligibility and referral rules have changed over time, so long comparisons
mix need with access. Breathing Space figures are not seasonally adjusted.
All figures are provisional and subject to revision.
