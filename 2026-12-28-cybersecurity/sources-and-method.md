# Cybersecurity analysis, 28 December 2026 (13:00 slot)

Approval first. Emmanuel posts this himself.

## Problem and question
Patch programmes tend to follow new releases. Question: how old are
vulnerabilities when they enter the known exploited catalogue, and are old
flaws still arriving in 2026? This is a different question from 25 December
(catalogue arrival rate and deadlines), 26 December (forensic triage flag and
weakness families) and 27 December (EPSS thresholds). The catalogue had no
newer release than 2026.12.23 when checked on 28 December.

## Source (direct)
- CISA Catalog of Known Exploited Vulnerabilities, version 2026.12.23,
  released 2026-12-23T17:48:01.4745Z, published count 1,867.
  CSV: https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv
  JSON: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
- Downloaded 28 December 2026. Raw files and SHA-256 hashes are in
  `data/raw/` with `download-manifest.json`.

## Cleaning and steps (`code/analysis.py`, cross-check `code/queries.sql`)
1. Read the catalogue CSV as text and trimmed every field. Reconciled 1,867
   rows to the published count in the JSON feed. Duplicate CVE IDs: 0.
   Every CVE ID matched the CVE year pattern. Excluded rows: 0.
2. Parsed listing and due dates. Took the CVE year from the CVE ID and the
   listing year from the date added. Age = listing year minus CVE year.
   Checked: no negative ages.
3. Grouped ages into bands (same year, 1, 2, 3 to 4, 5 to 9, 10+ years) for
   the full catalogue and for 2026 additions.
4. Split by year added to separate the 2022 catalogue backfill from recent
   years, and pooled 2023 to 2026 as a sensitivity check.
5. Listed the 29 flaws aged 5 years or more that were added in 2026, with
   vendors.
6. Cross-checked the 2026 headline in SQL (sqlite). Output in
   `data/clean/sql_crosscheck.csv` matches: 383 additions, 29 aged 5+,
   15 aged 10+.

## KPI definitions
- Age = year added to the catalogue minus the year in the CVE ID.
- Old share = flaws aged 5 years or more / flaws added in the period.
- Same year share = flaws listed in their CVE year / flaws added in the period.

## Findings (`data/clean/kpis.json`)
- Full catalogue: 1,867 flaws. 46.9% listed in their CVE year, median age
  1 year, 20.0% aged 5 years or more (373), 5.3% aged 10 years or more (99).
- 2026 additions: 383 flaws. 72.1% listed in their CVE year, but 29 (7.6%)
  were at least 5 years old and 15 (3.9%) at least 10 years old.
- Oldest 2026 additions were 18 years old: CVE-2008-0015 and CVE-2008-4250
  (Microsoft Windows) and CVE-2008-4128 (Cisco IOS). Microsoft accounts for
  9 of the 29 old additions; the other 20 span 17 vendors.
- The 2022 additions carry the old share: 261 of 555 (47.0%) were at least
  5 years old, reflecting the young catalogue being backfilled.
- Sensitivity: pooling 2023 to 2026 gives 1,001 additions, 95 (9.5%) aged
  5 years or more and 34 (3.4%) aged 10 years or more, so old arrivals are
  steady after the backfill, not a single batch.

## Limitations
- The CVE year is the assignment year, not always the disclosure year, so
  age is approximate to within about a year.
- The listing date is when CISA recorded known exploitation, not when
  exploitation began. An old listing does not mean the flaw was exploited
  for its whole life.
- The catalogue covers flaws CISA knows are exploited, not every exploited
  flaw, and listing practice changes over time. The 2022 backfill is the
  clearest example.
- Vendor counts reflect what is in the catalogue, not market share or the
  risk in any one estate.

## Recommendation
Check legacy and end of life systems against the full catalogue, not only
recent releases. Where a listed flaw cannot be patched, isolate or retire
the system and record the decision.

## Files
- `dashboard.png` (plum, cream, rust and amber design, rotated from
  27 December navy, coral and teal)
- `caption.txt` (short write-up with exactly 5 hashtags)
- `data/raw/` downloads and manifest; `data/clean/` catalogue with age,
  age bands, year added table, old flaws added in 2026, vendor counts,
  SQL cross-check, `kpis.json`
- `code/analysis.py`, `code/queries.sql`, `code/make_dashboard.py`
