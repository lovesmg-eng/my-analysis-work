# Great Britain retail sales, November 2026

## Dataset source
Office for National Statistics, Retail Sales Index time series (DRSI),
released 18 December 2026, next release 22 January 2027. Downloaded
31 December 2026.
Dataset page: https://www.ons.gov.uk/businessindustryandtrade/retailindustry/datasets/retailsalesindexreferencetables/current
File: `data/raw/drsi.xlsx` (667 rows, 622 columns, 621 series; monthly
rows from January 1988, with annual and quarterly rows also in the file).
Download details, size and SHA-256 in `data/raw/download-manifest.json`.

Period: November 2026, with one month, three month, twelve month and
November 2019 comparisons. Seasonally adjusted index levels, 2024 = 100,
unless a series is named as a percentage share or a weekly value.

## Method
1. Downloaded the DRSI workbook from ONS (`code/analysis.py`).
2. Selected the series by CDID: volume and value for all retailing
   including and excluding automotive fuel (J5EK, J467, J5C4, J468),
   implied deflators (N3DK, N3DL, N3DM, N3DN, N3DS, N3DT), sector volumes
   (EAPT food, EAPV non-food, EAPU non-specialised, EAPX clothing,
   EAPY household, EAPW other non-food, J5DZ non-store, JO5A fuel),
   online share and weekly online sales excluding fuel (MS6Y, MZX6) and
   online share by sector (MS72 to MS77). Full titles are recorded in
   `data/clean/kpis.json`.
3. Cleaned monthly rows into `data/clean/retail_monthly_series.csv` and
   defined the KPIs: one month, three month (September to November 2026
   average against June to August 2026), twelve month and November 2019
   changes for each series, the price and volume split of spending
   growth excluding fuel, January to November averages for 2026 against
   2025, and online share changes in percentage points.
4. Calculated every change from the index levels in Python
   (`data/clean/kpis.json`, `data/clean/sector_volume_changes.csv`), then
   cross-checked the headline, three month and sector figures in SQL
   (`code/queries.sql`, outputs `data/clean/sql_check_1.csv` to
   `sql_check_3.csv`). SQL and Python agree.
5. Reconciled against the published change series in the same file:
   calculated all-retailing volume +0.29% on the month against published
   +0.3%, +2.68% on the year against +2.7%, and +0.13% over three months
   against +0.1%. Differences are rounding of the published index levels
   to one decimal place. The dashboard and caption round to one decimal.

## Key results
Spending excluding fuel +5.6% year on year (volume +2.9%, implied prices
+2.5%). Volume excluding fuel -0.1% over three months; including fuel
+0.1%. Food volume 0.0% year on year and -5.6% against November 2019,
with food prices +37.5% over the same seven years. Non-store volume
+10.5% year on year and +26.5% against November 2019. Fuel prices +26.4%
year on year, fuel volume +0.4% year on year and -14.7% against
November 2019. Online share 29.8% of sales excluding fuel, +1.6 points
year on year and +10.5 points against November 2019, about £2.94 billion
a week seasonally adjusted. January to November 2026 average volume
excluding fuel was 2.2% above the same months of 2025, food 0.1% and
fuel -4.1%.

## Limitations
Great Britain only, not the United Kingdom. November 2026 is a first
estimate and will be revised; the survey response rate for November was
59.5% of forms covering 92.4% of turnover, as reported in the release.
The November reporting period covers 1 to 28 November 2026 and includes
Black Friday (27 November), so seasonally adjusted figures are used
throughout; the non-seasonally adjusted volume rise on the month was
12.4%. Index levels are published to one decimal place, so changes under
about 0.2% should be read as broadly flat, and the price and volume
split does not multiply exactly to the value change for the same reason.
Implied deflators reflect the mix of goods sold as well as prices.
Non-store retailing is mostly online retailers but also includes stalls
and markets, so it is not identical to online sales.
