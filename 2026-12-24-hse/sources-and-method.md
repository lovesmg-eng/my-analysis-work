# Sources and method — HSE LinkedIn dashboard, 24 December 2026 

Approval first: nothing posted. Emmanuel posts himself after approval.

## Design rotation
Square 1:1 (1600×1600), warm cream background, deep green and gold.
Previous version today was a dark navy 4:5 portrait built from published
headlines; it is preserved in `previous-headline-version/` and superseded by
this dataset analysis. Dashboard image was viewed after rendering; clipped
panel 3 labels were fixed and re-checked. No overlapping text.

## Raw data downloaded direct from hse.gov.uk (24 Dec 2026)
Index: https://www.hse.gov.uk/statistics/tables/index.htm
(RIDDOR injuries, last updated 11/26 on the index page.)

| File | URL | Contents used |
|---|---|---|
| `data/raw/ridkind.xlsx` | https://www.hse.gov.uk/statistics/assets/docs/ridkind.xlsx | Table 1 fatal by accident kind; Table 2 non-fatal by accident kind |
| `data/raw/ridind.xlsx` | https://www.hse.gov.uk/statistics/assets/docs/ridind.xlsx | Table 1 fatal by detailed industry; Table 3 non-fatal by detailed industry |
| `data/raw/ridhist.xlsx` | https://www.hse.gov.uk/statistics/assets/docs/ridhist.xlsx | Table 1 / Table 3 long-run totals, cross-check only |

All three workbooks state: Source HSE, date published 19 November 2026.
Period analysed 2014/15–2025/26; years run 1 April–31 March;
2025/26 provisional (p), 2024/25 revised (r).
Download status, byte sizes and SHA-256 hashes: `data/raw/download-manifest.json`.
Raw files are saved unmodified.

## Cleaning (full detail in `code/analysis.py` docstring)
1. Data tables only, header rows skipped correctly; Notes sheets read for
   definitions/limitations.
2. Column names standardised; year flags (p/r) split out; HSE shorthand
   [x]/[u]/[k] → missing, never zero; [Note n] suffixes stripped.
3. Duplicate industry aggregates J–N and R–U excluded from section sums
   (naive sum 144 fatal in 2025/26 vs true total 126; naive non-fatal
   63,270 vs 58,298). Flagged in clean data as `is_duplicate_aggregate`.
4. Reconciliation, all passing exactly: kind counts sum to all-kinds totals
   every year; specified + over-7-day = total non-fatal; de-duplicated
   industry sections sum to all-industries totals every year (residual 0);
   RIDHIST fatal totals match RIDKIND for 2014/15–2025/26.
5. Pooling: fatal kinds 2021/22–2025/26 (651 deaths), non-fatal kinds
   2023/24–2025/26 (180,639 reports). Mean annual industry fatal rate is
   the unweighted mean of the five annual HSE rates, labelled as such.

## Code and outputs
- `code/analysis.py` — cleaning, validation, SQLite load, KPI calculation.
- `code/queries.sql` — the seven SQL queries behind every finding.
- `code/make_dashboard.py` — renders `dashboard.png` from clean SQL outputs.
- `data/clean/*.csv` — tidy kind/industry/history tables plus one CSV per
  SQL query; `data/clean/kpis.json` — every headline KPI and check result.
- `caption.txt` — LinkedIn write-up: problem, source, cleaning, KPIs,
  findings, limitations, recommendation, exactly 5 hashtags.
- `dashboard.png` — explanatory KPIs, 4 charts, methodology and
  limitations on the image.

## Key calculated findings (not copied from published analysis)
- Fatal 142 (2014/15) → 126 (2025/26p), −11.3%; non-fatal reports
  75,919 → 58,298, −23.2%; specified share 23.8% → 29.0%.
- Top 3 fatal kinds = 61.8% of 651 pooled deaths; falls from height 28.3%.
- Top 5 non-fatal kinds = 79.5% of pooled reports; slips/trips 30.0%.
- Construction most pooled deaths (186, 28.6%); agriculture highest mean
  annual fatal rate (8.08 per 100,000 vs construction 1.78).
- Violence reports +29.1% since 2014/15 to 6,271; health and social work
  3,642 (58.1% of all violence; 31.1% of its own non-fatal total;
  sector = 20.1% of all non-fatal reports).

## Limitations carried into caption and dashboard
RIDDOR non-fatal under-reporting (HSE: around half reported), sector
reporting differences, LFS preferred for overall non-fatal scale,
provisional 2025/26, small fatal counts, Covid years, railway/offshore/ONR
exclusions, APS rate uncertainty, opaque "other kind" category (11.8%).
