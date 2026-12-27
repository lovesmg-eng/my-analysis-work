# HSE Costs to Britain — sources and method (27 Dec 2026)

## Question
Who bears the cost of workplace injury and new cases of work-related
ill health, and is the mix shifting between injury and ill health?

## Dataset source
- Health and Safety Executive, Costs to Britain tables (COST01, COST02,
  COST03, COSTIND, COSTREG), 2024/25 in 2025 prices, Great Britain,
  published November 2026.
- https://www.hse.gov.uk/statistics/assets/docs/costs_tables.xlsx
- Downloaded direct from hse.gov.uk on 27 December 2026. Hash and size
  in `data/raw/download-manifest.json`.
- Findings were calculated from the dataset file; no published HSE
  analysis or headline was copied as a finding.

## Cleaning and analysis steps
1. Read COST02 (incident type trend), COST03 (cost bearer trend),
   COST01 (cost type detail), COSTIND (industry) and COSTREG (region),
   plus the Contents and Notes sheets for definitions.
2. Standardised year labels by stripping revised/provisional suffixes.
3. Suppressed cells marked `*` in COSTIND kept as missing, never zero.
4. Confidence intervals ordered as minimum/maximum; COST03 lists them
   high then low in the sheet.
5. Totals and component rows kept separate to avoid double counting.
6. Reconciled: COST02 total £24,555m, COST03 £24,553m, COST01 £24,554m
   (rounding). Ill health plus injury equals the COST02 total.
   Bearer shares sum to the COST03 total within £2m (asserted in code).
7. KPIs: total cost, bearer share, ill health against injury share,
   change since 2019/20, confidence interval overlap test, industry
   and regional shares.
8. Python (`code/analysis.py`) produced the cleaned CSVs and
   `kpis.json`; SQL cross-checks in `code/queries.sql` and
   `data/clean/sql_crosscheck.json` agree with the Python figures.

## Key results
- £24.6bn total cost to society in 2024/25 (95% CI £22.9bn to £26.2bn).
- Individuals and families £14.48bn (59.0%), government and taxpayer
  £5.44bn (22.2%), employers £4.63bn (18.8%); individual share is
  3.13 times the employer share.
- Ill health £17.6bn (71.8%) against injury £6.9bn (28.2%).
- Since 2019/20: ill health cost +23.5%, injury cost −28.1%, total
  +2.7%. The ill health and injury confidence intervals do not
  overlap between the two years; the total interval does.
- Human costs £13.6bn, 55.6% of the total. Largest named industry:
  human health and social work, £3.84bn. West Midlands £2.12bn.
  Industry not known £2.84bn (11.6%).

## Limitations
Estimates are based mainly on Labour Force Survey self-reports of new
cases, averaged over three years, with fatal injuries from RIDDOR.
Ill health caused by past working conditions, such as most
occupational cancer, is largely excluded. Confidence intervals cover
sampling variability only, not measurement error or uncertainty in the
prices and assumptions used to value costs; human costs are
inherently hard to value. No 2020/21 estimate was published because
pandemic disruption prevented data collection for the costs model.
Industry costs are adjusted for wage variation and do not sum exactly
to the total, and some small industry cells are suppressed.

## Files
- `dashboard.png`, `caption.txt` (approval first; Emmanuel posts himself)
- `data/raw/` original download and manifest
- `data/clean/` cleaned CSVs, `kpis.json`, SQL cross-check output
- `code/analysis.py`, `code/queries.sql`, `code/make_dashboard.py`
