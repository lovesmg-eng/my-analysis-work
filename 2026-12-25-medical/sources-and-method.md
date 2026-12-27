# Sources and method, 25 December 2026 medical dashboard

Topic: NHS consultant-led Referral to Treatment (RTT) waiting times, October 2026.
Chosen because 24 December covered A&E; GP workforce files on files.digital.nhs.uk
returned HTTP 403 to this machine, so the NHS England statistics route was used instead.

## Source
- Publication page: https://www.england.nhs.uk/statistics/statistical-work-areas/rtt-waiting-times/rtt-data-2026-27/
- Raw file downloaded: Full CSV data file Oct26 (ZIP)
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Full-CSV-data-file-Oct26-ZIP-4M-OxlPCI.zip
  Saved as data/raw/Full-CSV-data-file-Oct26.zip, extracted to
  data/raw/20261031-RTT-October-2026-full-extract.csv (182,776 rows, 121 columns)
  SHA256 zip: c68be28685fe9546813b61724a587063eb9da1ba2ffc60bd3b18b33327019860
- Supporting file, limitation only: RTT Overview Timeseries Including Estimates for
  Missing Trusts Oct26, saved as data/raw/RTT-Overview-Timeseries-Oct26.xlsx
  https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/RTT-Overview-Timeseries-Including-Estimates-for-Missing-Trusts-Oct26-XLS-140K-OxlPCI.xlsx
  SHA256: 37a18db3af92f1e4ff7b8a39196831eef564dfe0f3592452a6e0b182953194a0
- Period: incomplete pathways at 31 October 2026; new and completed pathways in October 2026. England.

## Cleaning and calculation (code/analysis.py, code/queries.sql)
1. Read raw CSV, checked shape and duplicates (0).
2. Converted 105 weekly wait bands and totals to numeric; blank bands treated as 0
   for band sums (new periods have no band split).
3. Derived per row: up to 18 weeks (bands 0 to 18), over 52, 65, 78 and 104 weeks.
4. England commissioner basis: excluded Commissioner Org Code NONC
   (30,302 incomplete pathways commissioned outside England).
5. National totals from Total specialty rows (C_999) only; specialty cuts from
   individual specialty rows only. Both reconcile to 7,080,417 incomplete pathways,
   and the summed weekly bands reconcile to the same total.
6. Median and 92nd percentile interpolated linearly inside the grouped weekly band.
7. Provider cut: at least 5,000 incomplete pathways, 143 providers, provider basis.
8. Flow KPIs: new periods (Part_3) vs completed admitted (Part_1A) plus
   non-admitted (Part_1B), England basis. Decision to admit from Part_2A.
9. SQL cross-checks in SQLite for top 5 specialty share and provider range.
10. Missing trust gap from the overview timeseries October 2026 row:
    England with estimates 7,396,728 minus reported 7,080,417 = 316,311.
    Used only as a limitation, not as a finding.

All findings were calculated from the raw rows. Published headlines were not copied.

## Outputs
- dashboard.png (light cream, navy, coral and teal design, rotated from 24 December dark teal)
- caption.txt (write-up with exactly 5 hashtags)
- data/clean/: kpis.json, specialty_incomplete.csv, specialty_flow_oct2026.csv,
  provider_incomplete.csv, provider_incomplete_min5000.csv,
  weekly_bands_england_incomplete.csv, sql_top5_specialty_share.csv, sql_provider_range.csv
- code/analysis.py, code/queries.sql, code/make_dashboard.py

Approval first. Emmanuel posts himself. Muse does not post to LinkedIn.
