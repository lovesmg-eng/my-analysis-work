# Sources and method, 29 December 2026 medical dashboard

Topic: NHS acute hospital discharge delays, England, November 2026.
Chosen because 24 December covered A&E, 25 December RTT, 26 December
ambulance, 27 December diagnostics and 28 December cancer waiting times.

## Source
- Publication page: https://www.england.nhs.uk/statistics/statistical-work-areas/discharge-delays/acute-discharge-situation-report/
- November 2026 monthly CSV:
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Daily-discharge-sitrep-monthly-data-webfile-8-CSV-nov26.csv
  Saved as data/raw/Daily-discharge-sitrep-monthly-data-webfile-8-CSV-nov26.csv
- October 2026 monthly CSV (comparison month):
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Daily-discharge-sitrep-monthly-data-webfile-7-CSV-oct26.csv
  Saved as data/raw/Daily-discharge-sitrep-monthly-data-webfile-7-CSV-oct26.csv
- National daily timeseries, April 2021 to November 2026:
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Daily-discharge-sitrep-timeseries-data-webfile-April2021-November2026.xlsx
  Saved as data/raw/Daily-discharge-sitrep-timeseries-data-webfile-April2021-November2026.xlsx
- File sizes and SHA256 hashes are in data/raw/download-manifest.json.
  Downloaded 29 December 2026.

## Cleaning and calculation (code/analysis.py, code/queries.sql)
1. November file: 42,343 records; October file: 43,309 records. The files
   are read as cp1252 because they contain characters outside UTF-8.
   254 November values are recorded as "-" (average delay where there were
   no patients) and are treated as missing, never as zero.
2. National, region, ICB and provider rows are kept separate and never
   summed together. Pathway totals are used as published; sub-pathways are
   not added to their totals. Delay reason weekly snapshot values are the
   daily averages published in the file.
3. Reconciliation: provider patients remaining sum to the England daily
   mean of 14,107.5 exactly, and on every November day patients no longer
   meeting the criteria to reside equal discharges plus patients remaining.
   SQL cross-checks in code/queries.sql reproduce the national daily
   means, pathway totals and regional shares (data/clean/sql_check_*.csv).
4. KPIs calculated from the rows: daily means and remaining share
   (remaining divided by patients no longer meeting the criteria to
   reside), weekday and weekend discharge means, pathway patient and day
   shares and average delay (days delayed divided by patients delayed,
   matching the published averages), delay reason group shares for length
   of stay 7 days or more, regional remaining share, provider remaining
   share spread for providers averaging 100 or more such patients a day,
   and monthly means from the national daily series for the trend.
5. The delayed bed day cost (£237,851,888 for 423,224 days, £562 a day)
   is taken from the cost rows published in the November file and is
   labelled as such. It uses a different count from pathway days delayed
   (298,763), so the two totals are reported separately.

## Findings in brief
- 14,107.5 patients remaining a day in November 2026, 59.1% of patients
  fit to leave; October 13,830.4 (57.9%); November 2025 13,179.3, so
  November 2026 is 7.0% higher year on year and the highest monthly mean
  in the last 14 months of the series.
- Pathway 1 holds 38.6% of delayed days from 36.6% of delayed patients;
  Pathway 3 holds 19.9% of delayed days from 7.5% of patients, average
  delay 16.0 days (new care home admission 18.5 days). Pathway 0 average
  delay is 3.2 days despite needing no new care.
- Delay reason groups, stay of 7 days or more: capacity 30.8%, interface
  process 30.4%, hospital process 20.1%, care transfer hub process 13.1%,
  wellbeing concerns 5.6%. Largest single reason: waiting for confirmation
  of immediate care needs and pathway, 1,095 patients a day on average.
- Regional remaining share: London 64.5% highest, East of England 47.7%
  lowest, Midlands 51.3%. Provider remaining share (100+ patients a day,
  97 providers): median 60.4%, 10th percentile 41.0%, 90th percentile
  73.8%. Provider extremes are not named on the dashboard because local
  recording practice may differ.
- Discharges of patients fit to leave: 11,071.7 a day on weekdays against
  6,745.6 at weekends, 39.1% lower.

## Limitations
- Daily sitrep returns are unvalidated management information collected
  at pace; scope is adults in type 1 acute trusts, excluding paediatrics,
  maternity and deceased patients, and mental health and specialised
  trusts are out of scope.
- The costed delayed bed day total and pathway days delayed count
  different things and should not be mixed or compared directly.
- Regional and provider comparisons are not adjusted for case mix, age,
  deprivation or local community and social care capacity.
- Delay reason figures are weekly snapshot daily averages for patients
  with a length of stay of 7 days or more, not a census of every delayed
  patient.

## Recommendation
Clear the care needs and pathway confirmation step first, and protect
weekend discharge capacity for Pathway 1, where the delayed days are
concentrated.
