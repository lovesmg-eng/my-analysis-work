# UK household debt risk assessment, Quarter 3 2026

## Dataset source

Office for National Statistics, UK Economic Accounts time series (UKEA),
released 22 December 2026, next release 25 March 2027.

- Dataset page: https://www.ons.gov.uk/economy/grossdomesticproductgdp/datasets/unitedkingdomeconomicaccounts
- Download: https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/unitedkingdomeconomicaccounts/current/ukea.xlsx
- Local file: `data/raw/ukea.xlsx`, with size and SHA-256 in
  `data/raw/download-manifest.json`.

## Series used

| Series | Meaning |
|---|---|
| NIWK | Households (S.14), loans liability, stock, £m, not seasonally adjusted |
| HABN | Households, gross disposable income, quarterly flow, £m |
| HACY | Households, interest paid (uses), quarterly flow, £m |
| HAXV | Households, interest received (resources), quarterly flow, £m |
| DGD8 | Household saving ratio, %, seasonally adjusted |
| JS8S / JS97 | Non-pension and pension contributions to the saving ratio, points |
| NIRV | Households, currency and deposits, stock, £m |
| NITF | Households, total financial assets, stock, £m |
| CT8P | Household net lending as a percentage of GDP, seasonally adjusted |
| CVZI | Published debt to income ratio, %, used as a reconciliation check |

## Method

1. Extract the series above from the workbook by CDID and keep quarterly rows.
2. Sum four quarters of disposable income and interest so flows match the
   debt stock. Debt to income is the loan stock divided by four-quarter
   income. The calculated 117.04% reconciles to the published 117.0%.
3. Interest burden is four-quarter interest paid divided by four-quarter
   income. Net interest is interest received less interest paid.
4. Deposit cover is deposits divided by the loan stock.
5. Stress test: 1% of the loan stock is the extra annual interest from a
   1 percentage point rise in the average rate paid, before any repayment,
   refinancing or spending response. Expressed against income, it is also
   the percentage point fall in the saving ratio if spending did not adjust.
6. SQL cross-checks are in `code/queries.sql`, with outputs saved as
   `data/clean/sql_*.csv`.

## KPIs, Quarter 3 2026

- Debt £2,238.0bn, up £59.2bn (2.7%) in a year.
- Four-quarter disposable income £1,912.1bn, up 2.3%.
- Debt to income 117.0%, flat for three quarters, 116.6% a year earlier,
  trough 116.3% in Quarter 2 2025, peak 156.7% in Quarter 3 2008.
- Interest paid £83.8bn over four quarters, 4.38% of income, down from
  4.78%. Implied average rate on the loan stock about 3.74%.
- Saving ratio 7.9%, down from 8.5% a year earlier. Non-pension saving
  contributed 3.2 points, pension saving 4.7 points.
- Deposits £2,332.4bn, covering 104% of debt. Net interest received
  £9.8bn over the year. Net lending 1.8% of GDP.
- Stress test: plus £22.4bn a year, 1.17% of income.

## Risk rating

AMBER. Leverage has stabilised well below its 2008 peak and debt service is
getting cheaper, but debt is again growing slightly faster than income and
the liquid part of the saving buffer is shrinking.

## Limitations

Sector totals hide distribution: indebted households may hold few of the
deposits. The stress test is a sensitivity, not a forecast. Gross disposable
income includes imputed items, and national accounts data are revised each
release, with revisions in this release back to Quarter 1 2025.

Analysis by Emmanuel Chukwukereuba | CLE
