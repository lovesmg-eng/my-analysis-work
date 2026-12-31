# NHS Talking Therapies, England, October 2026

## Question
First access to NHS Talking Therapies passes the six-week standard. What
does the full referral funnel, the wait after the first treatment, and
variation across ICBs show that the headline measure hides?

## Dataset source
NHS England Digital, NHS Talking Therapies Monthly Statistics Including
Employment Advisors, Performance October 2026, published 10 December 2026.

Publication page:
https://digital.nhs.uk/data-and-information/publications/statistical/nhs-talking-therapies-monthly-statistics-including-employment-advisors/performance-october-2026

Files downloaded 31 December 2026 and saved in `data/raw/` with checksums
in `data/raw/download-manifest.json`:
- `nhstalkingtherapies_month_oct_2026_activity_performance.csv`
  (Monthly Activity Data File, October 2026; 318,539 rows, 229 measures,
  at England, commissioning region, ICB, sub-ICB and provider level)
- `nhstalkingtherapies_time_series_oct_2025_oct_2026_key_measures.csv`
  (Monthly Time Series for Key Measures, October 2025 to October 2026)

## Method
1. Read both CSV files and converted measure values to numeric. The
   activity file is in long form: one row per organisation and measure.
2. Reconciled before calculating: ICB counts are rounded to the nearest 5
   in the source, and ICB sums sit within 15 of the exact England totals
   (referrals 160,725 against 160,715; finished courses 57,000 against
   57,014; reliable recoveries 25,825 against 25,832; ended referrals
   155,760 against 155,775). The Unknown ICB row is included in those
   sums and excluded from ICB variation, leaving 36 ICBs.
3. Calculated referral source shares from England counts, the ended
   referral funnel (not seen, treated once, finished a course, with a
   residual of 1,830 seen but not treated), six and eighteen week access
   from counts over finished courses, reliable recovery over finished
   courses at caseness, and the extra recoveries needed to reach the 51%
   target at October volumes (about 2,018).
4. Extracted first to second treatment waits, step-up waits, high and low
   intensity first session waits, waiting stocks, appointment status and
   mode shares, and reliable recovery by ethnic group.
5. Built the ICB table for October 2026 with not-seen and finished shares
   of ended referrals, then cross-checked totals, target counts and the
   three local ICBs in SQL (`code/queries.sql`, outputs in
   `data/clean/sql_check_*.csv`).
6. Compared October 2026 with October 2025 using the England rows of the
   time series file.

## KPIs
- Referrals received and source shares (self referral, GP, other routes)
- Ended referral funnel: not seen, one treatment, finished course
- Access within 6 and 18 weeks against the 75% and 95% standards
- First to second treatment waits over 28 and 90 days; step-up mean wait
- Reliable recovery against the 51% target; reliable improvement
- ICB range and count meeting each standard; local ICB position
- Reliable recovery by ethnic group
- Appointment attendance, cancellations, DNA and mode shares

## Key findings
- 160,715 referrals in October 2026; 71.1% self-referred, 8.8% via GP.
- 84.1% of finished courses accessed services within six weeks, above
  the 75% standard but down from 88.6% in October 2025.
- Of 155,775 ended referrals, 36.6% finished a course, 35.5% ended not
  seen and 26.7% ended after one treatment.
- 65.1% of finished courses waited over 28 days between first and second
  treatment; 24.3% (13,767 people) waited over 90 days. Mean step-up
  wait to high intensity was 82.7 days; high-intensity first sessions
  averaged 69.1 days from assessment against 9.3 days for low intensity.
- Reliable recovery was 47.3% against the 51% target, about 2,018
  recoveries short at October volumes. Reliable improvement was 68.1%.
- Across 36 ICBs, reliable recovery ranged from 41% (Lancashire and
  South Cumbria) to 53% (Coventry and Warwickshire, Essex). Only 9 ICBs
  met the recovery target; 30 met the six-week standard, with the lowest
  six-week rate 28% in Shropshire, Telford and Wrekin.
- Herefordshire and Worcestershire: 1,735 referrals, 90% within six
  weeks, 47% reliable recovery, 71% reliable improvement, 28.9% of ended
  referrals not seen.
- Reliable recovery by ethnic group: White 48.5%, Black or Black British
  48.1%, Mixed 43.1%, Asian or Asian British 42.0%, Other 41.9%.
- 745,645 appointments: 73.8% attended, 10.8% cancelled by patient,
  8.2% did not attend, 5.9% cancelled by provider. Telephone and video
  made up 74.9% of recorded modes; face to face 19.9%.
- 137,277 people were waiting for treatment, 7,072 of them over 18 weeks.

## Limitations
Monthly activity counts are not one cohort: referrals received, accessed
and ended in October are different groups of people. Waiting and outcome
measures cover referrals finishing a course, so people still waiting or
who dropped out are not in those rates. ICB counts are rounded to the
nearest 5 and small values suppressed. Ethnicity rates are published
percentages without group denominators in this file. Case mix, severity
and deprivation are not in this dataset, so ICB differences are not
adjusted for need.

## Recommendation
Manage the second wait and step-up queue as formally as first access,
and review why over a third of ended referrals were never seen. Closing
the recovery gap needs about 2,018 more reliable recoveries a month at
current volumes, before any growth in referrals.
