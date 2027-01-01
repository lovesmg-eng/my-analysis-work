# UK consumer price inflation, November 2026

## Dataset source
Office for National Statistics, Consumer price inflation time series
(MM23), released 16 December 2026, next release 20 January 2027.
Downloaded 1 January 2027.
Dataset page: https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/consumerpriceindices/current
File: `data/raw/mm23.csv` (4,053 series; annual, quarterly and monthly
rows in one wide file). Download details, size and SHA-256 in
`data/raw/download-manifest.json`.

Period: November 2026, with October 2026, September to November 2026
three-month average, November 2021 and November 2019 comparisons.
Index levels are 2015 = 100 unless named otherwise.

## Method
1. Downloaded the MM23 file from ONS (`code/analysis.py`).
2. Selected the series by CDID: CPI all items (D7BT), CPIH (L522), core
   CPI excluding energy, food, alcohol and tobacco (DKC6), goods (D7F4),
   services (D7F5), the 12 COICOP divisions (D7BU to D7C7), food only
   (D7C8), actual rents (D7CE), electricity, gas and other fuels (D7CH),
   vehicle fuels and lubricants (D7EC) and RPI (CHAW). Full titles are
   recorded in `data/clean/kpis.json`.
3. Cleaned monthly rows from January 2019 into
   `data/clean/cpi_monthly_series.csv` and defined the KPIs: 12-month
   rates for November and October 2026, the September to November 2026
   three-month average rate against the same months of 2025, months in a
   row above the 2% target, breadth across the 12 divisions (count above
   2% and above 3.6%, median division rate), cumulative change since
   November 2019 and November 2021, and the cost today of a £100 basket
   from November 2019.
4. Calculated every rate from the index levels in Python
   (`data/clean/kpis.json`, `data/clean/division_rates_and_contributions.csv`,
   `data/clean/cpi_annual_rate_history.csv`), then cross-checked the
   headline, core, goods, services, vehicle fuel and energy rates, the
   cumulative change and the breadth and contribution totals in SQL
   (`code/queries.sql`, outputs `data/clean/sql_check_1.csv` to
   `sql_check_3.csv`). SQL and Python agree.
5. Division contributions to the annual rate are the published
   contribution series in the same file (WUMA to WUNG). They sum to
   3.54 percentage points; transport (0.89) plus housing, water and
   fuels (0.69) make 1.58 points, 44.6% of the summed contributions.

## Key results
CPI 3.6% in the 12 months to November 2026 (3.58% calculated, 3.65% in
October), 26 months in a row above the 2% target, down from the
11.1% peak in October 2022. Core CPI 2.7% calculated (2.71%), goods
3.4%, services 3.7%. Transport 6.4% and housing, water and fuels 5.3%
are the largest contributors; food and non-alcoholic drinks eased to
1.5%. Vehicle fuels +27.9% year on year, household energy +7.9%,
actual rents +4.1%. Nine of 12 divisions above 2%, seven above 3.6%,
median division 3.7%. Since November 2019: CPI +33.2% (£100 basket now
£133.18; £100 held in cash buys £75.09 of November 2019 goods),
housing, water and fuels +47.0%, food and non-alcoholic drinks +39.9%,
restaurants and hotels +39.6%, clothing and footwear +15.8%. RPI
+4.5% year on year and +45.6% since November 2019.

## Limitations
CPI is not seasonally adjusted, so one-month moves (November fell 0.3%
on the month) should not be annualised; the three-month average rate
for September to November 2026 is 3.6% against the same months of 2025.
Index levels are published to one decimal place, so calculated rates
can differ by 0.1 point from the published rates, which use unrounded
levels: core CPI calculates to 2.7% against the published 2.8%, and
division contributions sum to 3.54 points against the 3.6% headline,
with rounding making up the rest. CPI excludes owner occupiers'
housing costs (CPIH, which includes them, also rose 3.6%). The basket
and weights are updated each year, so cumulative change since 2019
reflects a changing basket, not the same items bought by one household.
