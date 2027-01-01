# UK unsecured consumer credit risk assessment, October 2026

## Dataset source

Bank of England Statistical Interactive Database, Money and Credit and
Effective Rates series for October 2026, published 30 November 2026, plus
quarterly write-offs to Q3 2026 and the Credit Conditions Survey 2026 Q3
annex, published 8 October 2026.

- Release page: https://www.bankofengland.co.uk/statistics/money-and-credit/2026/october-2026
- Survey page: https://www.bankofengland.co.uk/credit-conditions-survey/2026/2026-q3
- Local files: `data/raw/boe_consumer_credit_monthly.csv` and
  `data/raw/boe_writeoffs_quarterly.csv`, with download URLs, sizes and
  SHA-256 hashes in `data/raw/download-manifest.json`. Survey net balances
  are recorded in `code/analysis.py` from the published annex table and
  saved to `data/clean/credit_conditions_survey.csv`.

## Series used

| Series | Meaning |
|---|---|
| LPMBI2O | Consumer credit outstanding, total excluding student loans, £m, seasonally adjusted |
| LPMVZRJ | Credit card balances outstanding, £m, seasonally adjusted |
| LPMB4TS | Other consumer credit outstanding excluding student loans, £m, seasonally adjusted |
| LPMB3PS / LPMVZQX / LPMB4TU | Net borrowing in the month: total, credit cards, other, £m, seasonally adjusted |
| CFMZ6IR | Effective rate on interest-charging credit cards, % |
| CFMZ6IS | Composite effective rate on all credit card balances, % |
| IUMCCTL | Quoted representative credit card rate, % |
| IUMBEDR | Official Bank Rate, end month, % |
| LPMB4TC / LPMVVUZ | Published 12-month growth, total and cards, % (reconciliation check) |
| RPQTFHE / RPQTFHF / RPQTFHG | Quarterly write-offs: credit cards, other lending to individuals, all lending to individuals, £m, not seasonally adjusted |

## Method

1. Download monthly series from January 2015 and quarterly write-offs from
   the Bank of England database CSV service.
2. Calculate balance growth, card share and shares of the annual increase
   from the levels. Sum 12 months of net borrowing flows and compare with
   the change in balances; the difference is balances removed by
   write-offs, loan sales, securitisations and other adjustments.
3. Published growth is transactions-based and adjusted for those removals,
   which is why 9.8% overall and 13.0% for cards sit above the 7.4% and
   9.1% rises in balance levels. Flow-implied growth calculated here is
   9.7% and 12.8%, close to the published rates.
4. Implied interest-bearing share of card balances is the composite rate
   divided by the interest-charging rate (8.49 / 21.48 = 39.5%). Annual
   card interest is approximated as balances times the composite rate.
5. Write-off rates are four quarters of write-offs divided by the average
   balance over the latest 12 months.
6. Credit Conditions Survey figures are net percentage balances of lenders
   reporting higher default rates, weighted by market share. They show
   direction, not the share of borrowers defaulting.
7. SQL cross-checks are in `code/queries.sql`, with outputs saved as
   `data/clean/sql_check_*.csv`.

## KPIs, October 2026

- Consumer credit £262.6bn, cards £84.1bn (32.0% of the total), other
  consumer credit £178.5bn. Both totals are the highest in the downloaded
  series from 2015.
- Annual growth 9.8% overall, 13.0% cards, about 8.3% other; sixth month
  at 9% or more overall. Balances up £18.0bn in a year, cards supplying
  £7.0bn (39%).
- Net borrowing £1.92bn in October, £23.7bn over 12 months against
  £17.3bn in the previous 12 months; monthly average £2.0bn in 2026
  against £1.1bn in 2019.
- Gap between net borrowing and the rise in balances: £5.7bn overall,
  £2.8bn for cards.
- Effective card rate 21.48%, quoted rate 24.89%, Bank Rate 3.75% in
  October. Implied interest-bearing balances about £33.2bn, annual
  interest about £7.1bn. A 2 point rise in the card rate would add about
  £0.66bn a year on those balances.
- Card write-offs £1,463m over four quarters to Q3 2026, up 28.8% on the
  previous four quarters; 1.81% of average card balances against 0.42%
  for other consumer credit.
- Lender default balances, 2026 Q3: credit cards +25.7 after +37.4 in
  Q2, total unsecured +23.4, other unsecured +10.2. Expected for Q4:
  cards +23.1, other unsecured -7.8. Card balances have been positive for
  all six quarters in the annex.
- If balance growth repeated for a year, consumer credit would reach
  about £281.9bn and card balances about £91.8bn by October 2027. This is
  a sensitivity, not a forecast.

## Risk rating

AMBER-RED, elevated and rising. Borrowing is expanding near 10% a year at
a 21.5% card rate, lender-reported card defaults have risen for six
quarters and write-offs are climbing. Offsets: other unsecured defaults
are expected to ease and losses given default were stable in the survey.
Review after November borrowing on 5 January 2027 and the Q4 Credit
Conditions Survey on 14 January 2027.

## Limitations

Sector totals hide distribution: the households borrowing most may not be
those with savings. The interest-bearing share is an approximation from
two average rates. Write-offs cover banks and building societies, lag
arrears by months, and exclude some specialist lenders in the balances
total. Survey balances reflect lender reporting and expectations, not
measured default rates. October data predate the November Bank Rate rise
to 4% and the Christmas spending period. Monthly figures are revised.

Analysis by Emmanuel Chukwukereuba | CLE
