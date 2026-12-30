# UK house prices, October 2026

## Dataset source
UK House Price Index full file, October 2026, published 16 December 2026 by
HM Land Registry with the Office for National Statistics, Registers of
Scotland and Land and Property Services Northern Ireland. Downloaded
30 December 2026.
https://www.gov.uk/government/statistical-data-sets/uk-house-price-index-data-downloads-october-2026
File: `data/raw/UK-HPI-full-file-2026-10.csv` (153,135 rows, 405 areas,
monthly from 1968 for the UK back series; local authority series from 1995
in England and Wales). Download details in `data/raw/download-manifest.json`.

Period: October 2026 against October 2025, with the UK monthly series shown
from January 2023. Northern Ireland is quarterly, so its change compares
Q3 2026 (September row) with Q3 2025.

## Method
1. Downloaded the full file from HM Land Registry public data
   (`code/analysis.py` reads it; nothing was copied from the published
   summary).
2. Parsed dates, sorted by area and month, and selected the United Kingdom,
   the four nations, the nine English regions, property type splits, England
   buyer and funding splits, and the 360 local authorities (area codes
   E06 to E09, S12, W06 and N09; inner and outer London groupings and
   national aggregates excluded).
3. Defined KPIs: UK average price with one month and twelve month change,
   distance from the August 2026 peak, nation and region changes, property
   type changes, England first-time buyer, former owner-occupier, cash and
   mortgage prices, the count and share of local authorities falling, the
   median local change, and West Midlands, Worcestershire and Wyre Forest
   for local context.
4. Calculated every percentage change from the average price levels in the
   file (`data/clean/kpis.json` and the clean CSV files), then cross-checked
   the local authority distribution, the regional ranking and recent UK
   months in SQL (`code/queries.sql`, outputs in `data/clean/sql_*.csv`).
5. Reconciled against the published change columns: calculated UK twelve
   month change 1.07% against the published 1.1%, a rounding difference of
   0.03 percentage points. The dashboard and caption round to one decimal.

## Limitations
Recent months are provisional and revised as registrations complete; the
latest twelve months are subject to revision. Sales volumes are not final
after August 2026 and are missing for September and October 2026 in this
release, so no transaction volume claim is made. Average prices are
mix-adjusted by the index method but are shown in cash terms, not adjusted
for inflation. Monthly changes are not seasonally adjusted. Buyer and
funding splits are published for England, not for the UK as a whole, and
new build splits end in August 2026 in this file.
