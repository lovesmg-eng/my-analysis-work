# HSE analysis, 25 December 2026 (20:00 slot)

Approval first. Nothing posted. Emmanuel posts himself on LinkedIn.

## Question
Where is working time actually being lost in Great Britain, which conditions
drive it, and has the pattern changed since before the pandemic? Deliberately
different from 24 December (RIDDOR fatal/non-fatal injuries): this is LFS
self-reported ill health and working days lost.

## Sources (direct from hse.gov.uk, published 19 November 2026, downloaded 25 December 2026)
- LFSWDL: https://www.hse.gov.uk/statistics/assets/docs/lfswdl.xlsx
- LFSILLTYP: https://www.hse.gov.uk/statistics/assets/docs/lfsilltyp.xlsx
- LFSILLIND: https://www.hse.gov.uk/statistics/assets/docs/lfsillind.xlsx
- LFSINJSUM: https://www.hse.gov.uk/statistics/assets/docs/lfsinjsum.xlsx
Raw files and SHA-256 manifest: `data/raw/` (`download-manifest.json`).
Period analysed: 2014/15 to 2025/26 annual estimates. No 2020/21 days-lost data.

## Method
Code: `code/analysis.py`, SQL in `code/queries.sql`, dashboard in
`code/make_dashboard.py`. Header row auto-detected per sheet; [U1]/[U2]/[Z]
converted to missing, never zero; annual estimates only (published 3-year
averages excluded from trend, own 3-year averages calculated); illness type
(current or past work, 1.809m cases) and industry (current/most recent job,
1.417m cases) kept on separate bases.
Reconciliation: illness days + injury days = total days lost, zero residual,
in 2018/19, 2023/24, 2024/25 and 2025/26 (`data/clean/sql_reconcile_2025_26.csv`).

## KPIs
Working days lost (full-day equivalent); days per worker; days per case;
case share vs days share; prevalence rate per 100,000. Values in
`data/clean/kpis.json`.

## Limitations
Self-reported LFS estimates with 95% CIs; most serious condition only;
2019/20 collection disrupted, 2021/22 pandemic-affected, no 2020/21;
[U1] suppression removes some industries/conditions; days per case is a mean.

## Files
`dashboard.png`, `caption.txt` (write-up, exactly 5 hashtags), `data/clean/*.csv`,
`code/analysis.py`, `code/queries.sql`, `code/make_dashboard.py`.
Design rotated: cream editorial, teal/burgundy/gold. Footer: bottom
"Analysis by Emmanuel Chukwukereuba", right "CLE".
