# NHS hospital bed occupancy, Q2 2026/27

## Question
How much bed headroom was left in England after the summer quarter, and where
does the pressure sit by trust, sector and region?

## Dataset source
NHS England Bed Availability and Occupancy (KH03) overnight dataset.
Q2 2026/27 covers July to September 2026 and was published 19 November 2026.
Q1 2026/27 (April to June 2026, published 20 August 2026) is used for
comparison and completeness checks.

Publication page:
https://www.england.nhs.uk/statistics/statistical-work-areas/bed-availability-and-occupancy/bed-data-overnight/

Files downloaded 30 December 2026 and saved in `data/raw/` with checksums in
`data/raw/download-manifest.json`:
- `NHS-organisations-in-England-Quarter-2-2026-27-Overnight.xlsx`
- `NHS-organisations-in-England-Quarter-1-2026-27-Overnight.xlsx`

Each workbook contains provider rows by sector, region rows by sector, and
occupied beds by consultant specialty. Values are average daily beds open
overnight.

## Method
1. Read the provider, region and specialty sheets from both workbooks,
   skipping the title block, and standardised sector names.
2. Reconciled before calculating: provider rows sum to the England total
   (125,602.1 available and 111,506.8 occupied beds a day in Q2), region rows
   sum to the same England total, and specialty rows sum to total occupied
   beds.
3. Defined occupancy as occupied divided by available average daily overnight
   beds, and free beds as available minus occupied.
4. Acute trust analysis covers trusts with at least 100 general and acute
   beds. One trust reported available general and acute beds with zero
   occupied in both quarters; it remains in the England total but is excluded
   from trust distribution and ranking calculations and flagged as a data
   quality issue.
5. Calculated sector occupancy, trust median and quartiles, counts at 92%,
   95% and 98% occupancy, trusts with fewer than 20 free beds, regional
   occupancy, Midlands trust pressure, mental illness provider pressure, and
   specialty shares of occupied beds.
6. Cross-checked headline figures in SQL against the cleaned provider table
   (`code/queries.sql`, outputs in `data/clean/sql_check_*.csv`).
7. Completeness check: five providers in the Q1 file are absent from Q2.
   North Bristol appears to sit inside the merged Bristol trust in Q2, whose
   available beds roughly double. The other four (Northampton General, United
   Lincolnshire, James Paget and Northumbria) were added back at Q1 levels as
   a sensitivity check, giving 90.4% general and acute occupancy against the
   published-file figure of 90.6%.

## KPIs
- General and acute occupancy and free beds a day, England and by region
- Median, quartiles and threshold counts across 131 larger acute trusts
- Occupancy by sector: general and acute, mental illness, learning
  disability, maternity
- Occupied beds and share by consultant specialty

## Key findings
- General and acute occupancy was 90.6% in the summer quarter: 90,508 of
  99,877 beds occupied a day, 9,369 free.
- Median acute trust occupancy was 91.4% (middle half 88.0% to 94.2%).
  57 of 131 trusts were at 92% or more, 29 at 95% or more, 6 at 98% or more,
  and 22 averaged fewer than 20 free general and acute beds a day.
- Midlands occupancy was highest at 92.1%, with 7 of 24 larger acute trusts
  at 95% or more. North West was lowest at 88.7%.
- Mental illness occupancy was 89.6%; 10 of 46 providers with at least 50
  mental illness beds were at 95% or more, median 91.2%.
- General medicine (18,584 beds a day, 16.7%) and geriatric medicine
  (15,410, 13.8%) together held 30.5% of occupied overnight beds.

## Limitations
- Quarterly averages hide daily peaks, escalation beds and winter pressure.
- Bed totals are not like for like between Q1 and Q2 because of the absent
  providers and the Bristol merger; the sensitivity check shows the occupancy
  rate is broadly robust but totals should not be trended directly.
- The Dudley Group and Birmingham Women's and Children's returns were
  estimated by NHS England in Q2 because the trusts did not submit.
- Occupancy does not adjust for case mix, bed type, staffing or whether a
  free bed is in the right specialty or place.
- Day only beds and critical care are outside this overnight dataset.

## Recommendation
Plan winter capacity trust by trust rather than from the England average,
starting with Midlands trusts already above 95% occupancy in summer, and
treat the England bed total as a floor until the absent providers are back in
the return.
