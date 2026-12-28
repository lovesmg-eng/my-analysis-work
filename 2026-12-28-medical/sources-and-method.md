# Sources and method, 28 December 2026 medical dashboard

Topic: NHS Cancer Waiting Times, England, October 2026 (provisional).
Chosen because 24 December covered A&E, 25 December RTT, 26 December
ambulance and 27 December diagnostics.

## Source
- Publication page: https://www.england.nhs.uk/statistics/statistical-work-areas/cancer-waiting-times/
- Monthly combined file (April to October 2026, provisional, published
  17 December 2026):
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/2026-27-Apr-Oct-Monthly-Combined-CSV-Provisional.csv
  Saved as data/raw/2026-27-Apr-Oct-Monthly-Combined-CSV-Provisional.csv
  SHA256: e6cdd02e48b388f9fbfb4ecb12555e52c21a35e1a6c18d71e4f4486cd9448ee3
- October 2026 monthly time series with revisions (downloaded and kept with
  the raw files; the combined file above is the analysis source):
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/October-2026-Monthly-Time-Series-with-Revisions-1.xlsx
  SHA256: c222be49da615650b01b17bcab3265b7cc962256aa0a757f11f84a0166c033e6
- Benchmarks only (not findings): operational standards of 80% for the
  28-day Faster Diagnosis Standard, 96% for the 31-day combined standard
  and 85% for the 62-day combined standard.

## Cleaning and calculation (code/analysis.py, code/queries.sql)
1. 181,705 records in the combined file; provider-based records only
   (133,701), commissioner-based records excluded. October 2026 is the
   focus month, April to October 2026 for the trend.
2. Aggregate rows (ALL CANCERS, ALL ROUTES or ALL STAGES, ALL MODALITIES)
   were separated from their cancer type, route and modality breakdowns so
   totals were never double counted. England Total rows were used for
   reconciliation, not summed with providers.
3. Reconciliation: October provider rows sum exactly to the England totals
   for all three standards (Faster Diagnosis 296,250 across 140 providers;
   31-day 60,590 across 136; 62-day 30,209 across 142; differences 0).
   Calculated performance matches the performance column in the file.
4. KPIs calculated from counts: percentage within standard, gap to the
   operational standard in percentage points, extra patients needed to
   meet each standard (standard x total, minus within), breaches and
   breach concentration by cancer type and route, waits over 104 days from
   the time bands, provider spread restricted to providers treating 50 or
   more patients in the month, and regional rates from provider parent
   organisation.
5. SQL cross-checks in SQLite (data/clean/sql_check_1 to 4.csv) agree with
   the Python totals, reconciliation, route rates and worst cancer types.

All findings were calculated from the downloaded rows. Published headlines
were not copied.

## Key findings (own calculations)
- 28-day Faster Diagnosis: 78.2% of 296,250 within standard (80% standard,
  gap 1.8 points, 5,350 more patients needed); 64,600 told after 28 days,
  12,656 after 62 days. Worst suspected types: lower gastrointestinal
  67.6% with 15,580 breaches, 24.1% of all Faster Diagnosis breaches.
- 31-day: 92.6% of 60,590 within standard (96% standard, 2,044 more
  needed). Surgery 87.6% and radiotherapy 89.3% account for 92.6% of
  31-day breaches; anti-cancer drug regimens are at 98.8%.
- 62-day: 70.8% of 30,209 within standard (85% standard, gap 14.2 points,
  4,299 more needed); 8,830 started after 62 days and 2,328 (7.7% of all
  treated, 26.4% of breaches) after 104 days.
- By route the combined figure flatters the main pathway: urgent suspected
  cancer 65.1% (16,757 patients, 66.2% of breaches), screening 63.9%,
  breast symptomatic 64.5% on small numbers, consultant upgrade 81.0%.
- By cancer type: head and neck 59.5% and gynaecological 59.8% are lowest;
  breast, lung, prostate and lower gastrointestinal hold 57.3% of breaches.
  Skin is 84.8% and haematological other 90.3%.
- By modality (62-day): radiotherapy 41.1%, anti-cancer drug regimen
  67.6%, surgery 71.1% with 51.2% of breaches, other 82.4%. Modality
  reflects pathway and case mix, so it is not a like for like comparison.
- Providers: 11 of 121 treating 50 or more met 85%, 24 met 80%; median
  provider 72.8%, interquartile range 67.6% to 78.4%. Lowest large
  provider Mid and South Essex at 45.9%; Worcestershire Acute Hospitals
  56.5% (370.5 patients, shared pathways split between providers).
- Regions (62-day): London 78.1% highest; East of England 66.6% and
  Midlands 66.9% lowest.
- Trend April to October 2026: Faster Diagnosis 75.9% to 78.2%, 31-day
  91.5% to 92.6%, 62-day 70.0% to 70.8% (best month August, 71.9%).
  Cumulative April to October 62-day breaches: 60,422 of 205,295 treated.

## Limitations
October 2026 is provisional and may be revised. Shared pathways are split
between providers, so some patient counts are fractional. Each standard
counts patients whose wait ended in the month, not everyone waiting.
Provider, cancer type and modality comparisons are not adjusted for case
mix, stage or treatment complexity.

## Outputs
- dashboard.png (1600x2000, navy header band on white design rotated from
  27 December cream and teal; dataset source line shown; footer "Analysis
  by Emmanuel Chukwukereuba", right "CLE"; no AI or provenance wording)
- caption.txt (problem, source, data checks, KPIs, findings, limitations,
  recommendation, exactly 5 hashtags)
- data/clean/: kpis.json, england_october_2026.csv,
  england_monthly_apr_oct_2026.csv, 62d_by_cancer_type.csv,
  62d_by_route.csv, 62d_by_modality.csv, 31d_by_modality.csv,
  fds_by_suspected_cancer.csv, 62d_by_provider.csv, 62d_by_region.csv,
  fds_by_region.csv, october_provider_extract.csv, sql_check_1 to 4
- code/analysis.py, code/queries.sql, code/make_dashboard.py
