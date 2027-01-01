# The January reset: what the New Year does to shop spending

## Dataset source
Office for National Statistics, Retail Sales Index Pounds Data,
average weekly retail sales in Great Britain, not seasonally adjusted.
November 2026 release, published 18 December 2026, next release
22 January 2027. Downloaded 1 January 2027.
Dataset page: https://www.ons.gov.uk/businessindustryandtrade/retailindustry/datasets/poundsdatatotalretailsales
File: `data/raw/poundsdata.xlsx`, with size and SHA-256 in
`data/raw/download-manifest.json`. Sheets used: ValNSAW (value, weekly
average, by sector), ValNSAWD (value, weekly average, detailed level,
for alcohol and tobacco shops and chemists) and VolNSAW (volume,
weekly average, referenced to 2024 prices).

Period: January 2026 against December 2025, with every January from
2001 to 2026 for the typical drop, and complete years 2015 to 2025
for the month profile. Excluding automotive fuel unless stated.

## Method
1. Downloaded the Pounds Data workbook from ONS (`code/analysis.py`).
2. Cleaned the monthly rows into
   `data/clean/weekly_sales_by_sector.csv` in GBP million per week.
3. Defined the KPIs: January against previous December change for
   2001 to 2026 and its medians for 2015 to 2026 and 2001 to 2026;
   December 2025 and January 2026 year on year change in value and in
   volume; sector January drops against each sector's typical January;
   each sector's share of the GBP 2,461m weekly fall; and each
   calendar month against that year's average month, median across
   2015 to 2025.
4. Calculated every figure from the weekly levels in Python
   (`data/clean/kpis.json`, `data/clean/january_drop_by_sector.csv`,
   `data/clean/january_drop_history.csv`,
   `data/clean/month_profile.csv`) and cross-checked the headline
   drop in SQL (`code/queries.sql`,
   `data/clean/sql_check_headline.csv`).

## Findings
Weekly sales excluding fuel fell 22.1% from December 2025 (£11,120m)
to January 2026 (£8,659m), a fall of £2,461m per week and the
smallest January drop since 2001. The typical January drop is 28.1%
(median 2015 to 2026) and 29.4% since 2001; the previous smallest
was January 2024 at 24.1%. December 2025 was flat year on year
(+0.0%) while January 2026 rose 6.6% in value and 5.4% in volume, so
a soft Christmas and a strong January combined. Non-food stores
supplied 62.8% of the weekly fall, food stores 25.7% and non-store
retailing 11.5%. Clothing fell 37.9%, household goods only 0.6%
against a typical 7.6%, and non-store retailing fell 17.6% from
December but rose 14.6% year on year. Alcohol and tobacco shops fell
23.7% against a typical 42.2% January drop but were 6.0% below a
year earlier; chemists rose 13.1% year on year. January weekly sales
run at 87.7% of an average month against 126.4% in December (median
2015 to 2025), making January normally the quietest month.

## Limitations
Not seasonally adjusted weekly averages: the number of trading weeks
in each month and where Christmas and New Year fall move each
January, so single year comparisons carry calendar noise. Value
figures are at current prices and include inflation; the volume
series is shown for the headline year on year comparison. Great
Britain only. Retail only: pubs, restaurants, gyms, travel and other
services are outside this dataset, so this measures shop spending,
not total New Year behaviour. Sector detail for alcohol and tobacco
shops and chemists comes from the detailed level table and covers
specialist stores only, not alcohol or health goods bought in
supermarkets.
