# UK household borrowing, October 2026

## Dataset source
Bank of England Statistical Interactive Database, downloaded 28 December 2026.
Release page: https://www.bankofengland.co.uk/statistics/money-and-credit/2026/october-2026
(published 30 November 2026; October 2026 is the latest complete month).

Series used:
- LPMVTVX: mortgage approvals for house purchase, number, seasonally adjusted
- LPMB4B3: mortgage approvals for remortgaging with a different lender, number, SA
- LPMVTVJ: net lending secured on dwellings, £ millions, SA
- LPMB4TC: consumer credit, 12-month growth rate, %
- CFMZ6JM: effective rate on new mortgage advances to individuals, %
- CFMZ6K6: effective rate on the outstanding stock of mortgages, %
- IUMABEDR: Official Bank Rate, monthly average, %

Period downloaded: January 2015 to October 2026 (142 complete months).

## Method
1. Downloaded the seven series as one CSV from the Bank's database
   (`data/raw/bank_of_england_series_2015_2026.csv`).
2. Parsed month-end dates, renamed series, coerced values to numeric and
   dropped incomplete months after October 2026 (`code/analysis.py`).
3. Defined KPIs: approvals against prior six-month average, 2026 peak and
   year earlier; remortgage month-on-month change and share; new mortgage
   rate premium over Bank Rate and over the outstanding stock in basis
   points; consumer credit growth; net mortgage lending.
4. Calculated all KPIs from the downloaded series and cross-checked the
   latest month, 2026 peak and six-month average in SQL (`code/queries.sql`,
   outputs in `data/clean/sql_*.csv`).
5. Reconciled October 2026 headline values against the Bank's published
   release: approvals 54,419, remortgage 36,849, new rate 4.70%, stock rate
   4.04%, consumer credit growth 9.8%, net lending £3.99 billion. All match.

## Limitations
Approvals are seasonally adjusted and subject to revision. Remortgage
approvals exclude product transfers with the same lender. Effective rates are
averages across new advances and hide variation by deposit, term and credit
profile. Bank Rate is a monthly average, so intra-month changes are smoothed.
