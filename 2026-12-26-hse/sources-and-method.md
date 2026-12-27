# HSE dangerous occurrences — sources and method (26 Dec 2026)

## Question
Are RIDDOR dangerous occurrences (specified near-miss events, hurt or not)
rising or falling, which categories drive them, and how does that compare
with reported injury counts over the same period?

## Dataset source
- RIDDO: https://www.hse.gov.uk/statistics/assets/docs/riddo.xlsx
  (dangerous occurrences, Great Britain, 2021/22–2025/26p, paragraphs 1–53)
- RIDHIST: https://www.hse.gov.uk/statistics/assets/docs/ridhist.xlsx
  (fatal injuries to workers; non-fatal injuries to employees, all industries)
- Both published 19 November 2026, downloaded direct from hse.gov.uk
  on 26 December 2026. Hashes and sizes in `data/raw/download-manifest.json`.
- Findings were calculated from the dataset files; no published HSE
  analysis or headline was copied as a finding.

## Cleaning and analysis steps
1. Read RIDDO Table sheet (header row detected) and RIDHIST Tables 1 and 3;
   read Contents/Notes sheets for definitions and coverage.
2. Standardised year labels: stripped note markers and p/r suffixes,
   keeping a provisional flag for 2025/26.
3. Blank RIDDO counts set to 0 for paragraph rows only (sheet guidance:
   blank means no occurrences of that type that year). RIDHIST `[x]`/`[u]`
   shorthand set to missing, never zero.
4. Kept All / Part / Paragraph levels separate to avoid double counting.
5. Reconciled: paragraph counts and part counts each sum exactly to the
   published annual total in all five years (asserted in code).
6. Analyst groupings: release or escape = paragraphs 10 + 26 + 27;
   electrical = paragraphs 3 + 4. Definitions stated on the dashboard
   and in the caption.
7. KPIs: annual count, share of total, year-on-year change, contribution
   to the total increase, three-year average comparison.
8. Python (`code/analysis.py`) produced the cleaned CSVs and `kpis.json`;
   SQL cross-checks in `code/queries.sql` / `data/clean/sql_check.csv`
   agree with the Python totals, release group and electrical group.

## Key results
- 3,245 dangerous occurrences in 2025/26p, +284 (+9.6%) on 2024/25,
  highest in five years, +12.2% vs prior three-year average (2,892.3).
- Release or escape group 1,684 (51.9% of total), +175, i.e. 61.6% of
  the increase. Flammable releases 235 → 321 (+36.6%, largest rise).
- Electrical group 436, +17.8%. Lifting equipment 405 (third largest).
- Context: fatal injuries to workers 128 → 126; reported non-fatal
  employee injuries 59,931 → 58,298 (−2.7%).

## Limitations
2025/26 provisional (finalised 2027); 2024/25 revised. Coverage is
paragraphs 1–53 only: transport (Part 5, Office of Rail and Road) and
offshore (Part 6) are published elsewhere. From 2024/25, workplaces
enforced by the Office for Nuclear Regulation are excluded, so levels
before and after that year are not fully like-for-like; the 2025/26 vs
2024/25 comparison is on the same coverage. Some online reports that are
not legally reportable may remain in the counts. Reporting behaviour can
move counts independently of underlying risk. 2021/22 was affected by
the pandemic. Counts are not exposure-adjusted (no denominator by
category), so shares and changes are reported, not rates.

## Files
- `dashboard.png`, `caption.txt` (approval first; Emmanuel posts himself)
- `data/raw/` original downloads + manifest
- `data/clean/` cleaned CSVs, `kpis.json`, SQL check output
- `code/analysis.py`, `code/queries.sql`, `code/make_dashboard.py`
