# LinkedIn cybersecurity dashboard, 25 December 2026 (13:00 slot)

Status: ready for Emmanuel's approval. Emmanuel posts it himself. Not posted by Muse.

## Method
- Publisher: Cybersecurity and Infrastructure Security Agency (CISA).
- Dataset: Catalog of Known Exploited Vulnerabilities (KEV), raw CSV and JSON downloaded direct from cisa.gov on 2026-12-25.
- CSV: https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv
- JSON: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
- Catalogue version 2026.12.23, released 2026-12-23T17:48:01.4745Z. Additions period 2021-11-03 to 2026-12-23.
- Raw files, byte sizes and SHA-256 hashes: `data/raw/download-manifest.json`.
- Who did the analysis: Muse downloaded, cleaned and calculated from the raw rows for Emmanuel. No published headline figures were copied.

## Cleaning and reconciliation
- 1,867 raw rows, reconciled exactly to the published JSON `count` of 1,867.
- Labels trimmed; `dateAdded` and `dueDate` parsed as dates; 0 rows excluded; 0 duplicate CVE IDs.
- Derived in Python: remediation window (`dueDate - dateAdded`, days), CVE year from the CVE ID, age proxy (year added − CVE year), ransomware-known flag.
- Yearly totals cross-checked in SQL (`code/queries.sql`, output `data/clean/sql_yearly_check.csv`); SQL and Python totals match.
- Missing CWE values kept as blank and excluded only from CWE counts: 175 of 1,867 overall, 9 of 383 in 2026.
- 2021–2022 include the catalogue's initial seeding/backfill, so the trend chart starts at 2023 and 2026 is compared like-for-like (1 Jan–23 Dec) against 2025.

## KPI definitions
- Additions: count of CVEs by `dateAdded` year (2026 = 1 Jan–23 Dec 2026).
- Like-for-like change: (383 − 244) / 244 = +57.0%.
- Remediation window: median of `dueDate − dateAdded` in days (2026: 3; 2025: 21). Share due within 3 days in 2026: 60.6%.
- Vendor share: vendor additions / 383 (2026) or / 1,867 (full catalogue).
- Age proxy share: additions where year added − CVE year ≥ 5, divided by additions in the period.
- Known ransomware share: rows with `knownRansomwareCampaignUse = "Known"` divided by rows in the period. "Unknown" is not "No".

## Key findings (all calculated in `code/analysis.py`, values in `data/clean/kpis.json`)
- 383 additions in 2026 to 23 Dec vs 244 like-for-like in 2025 (+57.0%); 144 in the last 90 days.
- Median window 3 days in 2026 vs 21 days in 2023, 2024 and 2025; 60.6% of 2026 additions due within 3 days, 27.7% at exactly 14 days.
- 137 vendors in 2026 additions vs 99 in 2025; top 5 vendor share 27.9% in 2026 vs 40.9% across the full catalogue. Microsoft 46 in 2026 (12.0%), 396 overall (21.2%).
- Age proxy ≥5 years: 7.6% of 2026 additions, 20.0% overall.
- Top 2026 CWE mentions: CWE-78 (20), CWE-287 (17), CWE-94 (16), CWE-502 (14), CWE-22 (14).
- Known ransomware: 366 of 1,867 overall (19.6%), 7.8% in 2026, 1.4% in the last 90 days — read as reporting lag, not a decline claim.

## Limitations
- KEV is a known-exploited list, not the universe of vulnerabilities; absence is not safety, and listing reflects CISA's evidence and process.
- Due dates are US federal remediation deadlines, not observed patch times; the 2026 shortening may reflect policy (the raw `requiredAction` text references newer CISA guidance) as much as threat speed.
- Ransomware "Unknown" does not mean no ransomware use; recent rows have had less time to be classified.
- CVE year is a rough age proxy, not disclosure or exploitation date.
- Vendor counts are not risk rates: no installed-base or exposure denominator is in this dataset.

## Files
- `dashboard.png` — 1600×2000 dashboard (dark design, rotated from the 25 Dec morning medical dashboard).
- `caption.txt` — post write-up with exactly 5 hashtags.
- `code/analysis.py`, `code/queries.sql`, `code/make_dashboard.py` — reproducible analysis and chart code.
- `data/raw/` — raw downloads and manifest. `data/clean/` — clean table, yearly/vendor/CWE/monthly cuts, `kpis.json`, SQL check.
