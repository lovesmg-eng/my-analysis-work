# People with a learning disability and autistic people in mental health hospitals, England, November 2026

## Question
The inpatient count moves slowly month to month. What do length of stay,
discharge readiness, distance from home, reviews and advocacy show about
where the pressure sits?

## Dataset source
NHS England, Statistics on people with a learning disability and autistic
people in mental health hospitals, Assuring Transformation (AT) November
2026 and Mental Health Services Data Set (MHSDS) October 2026, published
17 December 2026.

Publication page:
https://digital.nhs.uk/data-and-information/publications/statistical/learning-disability-services-statistics/at-november-2026-mhsds-october-2026

Files downloaded 1 January 2027 and saved in `data/raw/` with checksums in
`data/raw/download-manifest.json`:
- `LD_AT_DataTables_Nov2026.xlsx` (AT data tables, November 2026)
- `LD_AT_Nov2026.csv` (AT key measures, England level, 1,172 rows)
- `LD_MHSDS_DataTables_Oct2026.xlsx` (MHSDS data tables, October 2026)
- `LDA_MHSDS_Oct2026.csv` (MHSDS measures, October 2026)

The dashboard uses the AT November 2026 files. The MHSDS October 2026 files
were downloaded for context and are not mixed into the AT figures, because
the two collections differ in coverage and timing.

## Method
1. Read the AT CSV (long form: one row per table, measure and dimension)
   and converted values to numeric. Suppressed small values became missing.
2. Reconciled before calculating: total length of stay bands sum to 2,165
   against the 2,170 inpatient total, consistent with rounding to the
   nearest 5. Distance from home bands sum to 1,810, so distance was
   recorded for 83.4% of inpatients.
3. Calculated length of stay shares from band counts, overall and by
   learning disability and autism category (tables 2.7 and 4.8).
4. Calculated distance shares and the share in hospital over two years
   within each distance band (table 4.1).
5. Extracted planned discharge dates (table 3.2), clinically ready counts,
   delay distribution and primary delay reasons (table 3.3), review status
   (tables 3.1 and 3.4), named coordinator (table 3.1) and advocacy
   (table 2.4).
6. Read regional totals and ward security from Excel table 5.4 and ICB
   totals from table 5.5.
7. Cross-checked length of stay, distance and category totals in SQL
   (`code/queries.sql`, outputs in `data/clean/sql_check_*.csv`).

## KPIs
- Inpatients at month end, admissions, discharges and transfers in month
- Total length of stay bands and average; shares over 1, 2, 5 and 10 years
- Length of stay by learning disability and autism category
- Planned transfer or discharge date, including overdue dates
- Clinically ready for discharge, delay distribution and primary reasons
- Distance from home and length of stay within distance bands
- Care (Education) and Treatment Review status, named coordinator, advocacy
- Regional share and local ICB count

## Key findings
- 2,170 inpatients at 30 November 2026; 145 admissions (115 new, 35
  transfers in) and 175 discharges or transfers in November, 130 of them
  to community settings.
- Average total stay so far 1,672 days (about 4.6 years); average with the
  current provider 832 days. 61.8% over one year, 47.5% over two years,
  28.3% over five years, 320 people (14.7%) over ten years.
- Learning disability only: 64.2% over two years and 27.5% over ten years.
  Autism only: 37.3% and 7.9%. Autistic people only were 1,260 of 2,170
  inpatients (58.1%) and 115 of 145 admissions.
- Only 365 people (16.8%) had a planned transfer or discharge date; 1,740
  (80.2%) had none and 95 planned dates were already overdue.
- 260 people (12.0%) were clinically ready for discharge but still in
  hospital. Median delay 286 days, upper quartile 550 days, 95 had waited
  over a year. Housing was the primary reason for 80 (30.8%).
- 545 people were over 50km from home, 30.1% of those with a recorded
  distance; 245 were 100km or more away. The share in hospital over two
  years rises with distance, from 35.4% within 10km to 65.3% at 100km or
  more.
- 480 people (22.1%) had never had a Care (Education) and Treatment
  Review; 740 (34.1%) had none scheduled and 285 scheduled reviews had
  passed. 550 (25.3%) had no named care coordinator recorded and 665
  (30.6%) had neither an IMHA nor an IMCA advocate.
- 205 inpatients (9.4%) were under 18; 1,130 (52.1%) were aged 18 to 34.
  89.9% were subject to the Mental Health Act and 36.9% were in secure
  wards. Midlands 440 people (20.3%), the largest regional share;
  Herefordshire and Worcestershire ICB 20 people.

## Limitations
Counts are rounded to the nearest 5 and small values suppressed, so shares
are approximate and band sums may differ from totals by a few people.
Length of stay is time so far for people still in hospital, not completed
stays. Distance from home was recorded for 1,810 of 2,170 people. Some
tables use the original monthly data cut and others the most recent cut,
as noted in the workbook contents. Case mix, severity, need and local
service supply are not in this dataset, so differences between groups and
areas are not adjusted. AT and MHSDS figures are not combined.

## Recommendation
Manage discharge capacity, especially housing, and distance from home as
formally as admissions. Every person should have a planned date, a current
review and a named coordinator, and the 260 people already clinically
ready should be the first flow priority.
