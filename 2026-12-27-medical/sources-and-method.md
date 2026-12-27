# Sources and method, 27 December 2026 medical dashboard

Topic: NHS diagnostic waiting times (DM01), England, October 2026.
Chosen because 24 December covered A&E, 25 December RTT, 26 December ambulance.

## Source
- Publication page: https://www.england.nhs.uk/statistics/statistical-work-areas/diagnostics-waiting-times-and-activity/monthly-diagnostics-waiting-times-and-activity/monthly-diagnostics-data-2026-27/
- Provider file (corrected version, published 10 December 2026 per workbook):
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Monthly-Diagnostics-Provider-October-2026_HHJF49-2.xls
  Saved as data/raw/Monthly-Diagnostics-Provider-October-2026_HHJF49-2.xls
  SHA256: a323d3c2f0766aaad5f6917b9e49526c5f6bc13d4c718177de80c1edb55abf8f
- Time series file (corrected, Jan 2006 to Oct 2026):
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Monthly-Diagnostics-Timeseries-October-2026_HHJF49-1.xls
  Saved as data/raw/Monthly-Diagnostics-Timeseries-October-2026_HHJF49-1.xls
  SHA256: 8b3fb1e5c81d2e3fc05be803360c5595d76bd4e4394598abc00bfd0c6f77fe52
- Benchmark only (not a finding): diagnostic standard, under 1% waiting 6+ weeks.

## Cleaning and calculation (code/analysis.py, code/queries.sql)
1. Provider by Test sheet: header row 14, England Total row separated, then
   433 per-provider 'Total' test rows excluded to avoid double counting the
   15 tests. Analysis set: 2,750 provider-test rows, 433 providers, 15 tests,
   0 duplicates.
2. Reconciliation: provider-test rows sum exactly to the England Total row
   (waiting 1,870,606; 6+ weeks 381,746; 13+ weeks 135,182; differences 0),
   and to the time-series October 2026 England row for list and activity.
3. KPIs calculated from counts: 6+/13+ shares, excess over the 1% standard
   (363,039), test/region/provider shares, concentration of 6+ week waits,
   stock-to-flow (list divided by monthly waiting-list activity, 0.99),
   weekday-adjusted activity (Oct 2026: 22 weekdays, Oct 2025: 23).
4. Median/percentiles interpolated within the weekly timebands
   (median 2.82 weeks, p75 5.30, p90 10.51); 13+ band is open-ended.
5. Provider rate extremes restricted to providers with 5,000+ waiting
   (118 providers; 4 at or under 1%; median provider 15.6%).
6. SQL cross-checks in SQLite (data/clean/sql_check_1 to 3.csv) agree with
   the Python totals, worst tests and regional shares.

All findings were calculated from the downloaded rows. Published headlines
were not copied.

## Key findings (findings)
- 1,870,606 waiting (+4.6%, +82,145 year on year; -0.2% on September 2026).
- 381,746 waiting 6+ weeks (20.4%, 20.4x the under-1% standard; -0.9pp year
  on year, -2.2pp on September); 135,182 waiting 13+ weeks (7.2%).
- Median wait so far 2.8 weeks, p90 10.5 weeks; 38.2% under 2 weeks.
- Worst test rates: urodynamics 44.3%, neurophysiology 39.3%, audiology
  36.8%; best CT 8.7%. Ultrasound + MRI + audiology = 59.1% of 6+ week waits.
- Regions: East of England 28.1%, Midlands 25.2%, North West 12.9%.
- Activity 2,745,465 tests, +4.1% year on year, +8.9% per weekday.
- List is 72.9% larger than February 2020 (1,082,022; 2.8% then 6+ weeks).

## Outputs
- dashboard.png (1600x2000, cream/teal/coral design rotated from 26 December
  navy; dataset source line shown; footer "Analysis by Emmanuel
- caption.txt (problem, source, data checks, KPIs, findings, limitations,
  recommendation, exactly 5 hashtags)
- data/clean/: kpis.json, by_test.csv, by_region.csv, by_provider.csv,
  timebands.csv, england_monthly_2023_2026.csv, sql_check_1-3
- code/analysis.py, code/queries.sql, code/make_dashboard.py

Approval first. Emmanuel posts himself. Muse does not post to LinkedIn.
