# UK mortgage arrears risk, Q3 2026

## Dataset source
Bank of England and FCA, Mortgage Lenders and Administrators Return (MLAR)
long-run detailed tables, Q1 2007 to Q3 2026, published 8 December 2026.
Release page: https://www.bankofengland.co.uk/statistics/mortgage-lenders-and-administrators/2026/2026-q3
Files saved in `data/raw/`: `mlar-longrun-detailed.xlsx`, `mlar-longrun-summary.xlsx`.

## Tables used
- Table 1.7, sub-table C (all residential loans to individuals): arrears cases,
  balances, severity bands, possessions.
- Table 1.31, sub-table C: loan to value and income multiple shares of gross advances.
- Table 1.22, sub-table C: share of gross advances by margin over Bank Rate.

## Method
Quarter columns run from Q1 2007 (79 quarters to Q3 2026). The three tables were
extracted into one quarterly table (`data/clean/mlar_quarterly_clean.csv`).
KPIs were calculated from the levels in the workbook: year-on-year and
quarter-on-quarter changes, average balance per arrears case, deep arrears share
(bands 5% and over plus in possession, divided by the total arrears share),
high loan to income (single income 4x or over plus joint income 3x or over),
over 90% LTV (90 to 95% plus over 95%), and advances priced at least 2 points
above Bank Rate. SQL cross-checks are in `code/queries.sql`, output in
`data/clean/sql_crosscheck.csv`. Full KPI list in `data/clean/kpis.json`.

## Definitions
Arrears: missed contractual payments where the amount owed is at least 1.5% of
the outstanding balance, or the property is in possession. High loan to income:
single income loan to income of 4 or above, or joint income of 3 or above.

## Limitations
Quarterly, not seasonally adjusted. Arrears below 1.5% of balance are excluded.
Latest quarter can be revised. Severity shares are shares of balances, not counts.

## Risk rating
AMBER: arrears stock falling (1.10% of balances, -5.7% year on year) but still
above the 2019 average of 0.95%, new arrears inflow at its highest share since
Q3 2024, and over 90% LTV lending at its highest share since Q2 2008.
