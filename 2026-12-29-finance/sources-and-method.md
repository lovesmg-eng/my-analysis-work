# UK public sector finances, November 2026

## Dataset source
Office for National Statistics, Public sector finances time series (PUSF),
downloaded 29 December 2026. Release: Public sector finances, UK: November 2026,
published 22 December 2026.
https://www.ons.gov.uk/economy/governmentpublicsectorandtaxes/publicsectorfinance/bulletins/publicsectorfinances/november2026

Series used:
- DZLS: public sector net borrowing excluding public sector banks, £ million
- DZLT: public sector current budget deficit excluding public sector banks, £ million
- DZLW: public sector net investment excluding public sector banks, £ million
- HF6W: public sector net debt excluding public sector banks, £ billion
- HF6X: public sector net debt excluding public sector banks, % of GDP
- RUUW: central government net cash requirement, £ million
- JW2O: public sector excluding public sector banks, total current receipts, £ million
- JW2Q: public sector excluding public sector banks, total current expenditure, £ million
- JNYX: central government interest payable excluding capital uplift on index-linked gilts, £ million
- JW2P: public sector excluding public sector banks, interest and dividends paid, £ million

Period: monthly series to November 2026; financial year April to November
2026 compared with April to November 2025.

## Method
1. Downloaded each series from the ONS website (`data/raw/ons_*.json`,
   manifest in `data/raw/download-manifest.json`).
2. Parsed month dates, removed blank values and incomplete months after
   November 2026, and aligned all series on month (`code/analysis.py`).
3. Defined KPIs: November borrowing and current budget deficit against a year
   earlier, net investment, borrowing excluding the £5.9 billion student loan
   entry, financial year receipts and expenditure growth, interest paid as a
   share of receipts, cash requirement, and net debt in cash terms and as a
   share of GDP.
4. Calculated all KPIs from the downloaded series (`data/clean/kpis.json`) and
   cross-checked financial year totals and the November comparison in SQL
   (`code/queries.sql`, outputs in `data/clean/sql_*.csv`).
5. Reconciled November 2026 against the ONS bulletin: borrowing £8.7 billion,
   current budget deficit £9.2 billion, financial year borrowing £117.1 billion,
   net debt £3,063.5 billion at 95.8% of GDP, cash requirement £23.4 billion.
   All match. The £5.9 billion student loan threshold freeze entry is taken
   from section 2 of the same bulletin.

## Limitations
November figures are provisional and revised in later releases. Monthly debt
interest is volatile because index-linked gilts move with inflation. The
£5.9 billion student loan entry is an estimate of higher future repayments,
not cash received, and its balance sheet effect is not yet recorded. Cash
terms comparisons are not adjusted for inflation.
