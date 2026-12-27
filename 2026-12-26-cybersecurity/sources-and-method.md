# Cybersecurity analysis, 26 December 2026 (13:00 slot)

Approval first. Emmanuel posts this himself. Muse does not post it.

## Question
Is fixing an exploited flaw still enough, and what kind of weakness is being exploited now?
Different question from 25 December (arrival rate and deadline collapse) on the same catalogue release, because CISA had not published a newer release when checked on 26 December.

## Source (direct)
- Publisher: Cybersecurity and Infrastructure Security Agency (CISA)
- Dataset: Catalog of Known Exploited Vulnerabilities (KEV)
- CSV: https://www.cisa.gov/sites/default/files/csv/known_exploited_vulnerabilities.csv
- JSON: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
- Downloaded: 26 December 2026. Catalogue version 2026.12.23, released 2026-12-23T17:48:01.4745Z, published count 1,867.
- Period analysed: additions 2021-11-03 to 2026-12-23. December 2026 is part-month (to 23 Dec).
- Raw files and hashes: `data/raw/` with `download-manifest.json`.

## Cleaning and steps (`code/analysis.py`, cross-checks `code/queries.sql`)
1. Read raw CSV as text, trimmed every field, parsed `dateAdded` and `dueDate` as dates (strict, errors would fail the run).
2. Reconciled 1,867 raw rows to the published catalogue count. Duplicate CVE IDs: 0. Excluded rows: 0.
3. Derived `year_added`, `month_added`, `window_days = dueDate - dateAdded`.
4. Extracted all CWE codes per CVE with regex `CWE-(\d+)`; counted CVEs with no CWE recorded.
5. Grouped CWE codes into analyst-defined families (below). A CVE counts once per family if any of its codes is in that family; families overlap.
6. Aggregated monthly 2026 forensic-triage counts, vendor counts within the triage group, and family shares for 2021-22, 2023-25 and 2026.
7. Cross-checked in SQL (sqlite): triage split and window range, July-to-December share, identity and memory family shares. Outputs in `data/clean/sql_*.csv` match the Python KPIs.

## CWE family mapping (analyst-defined, saved in code)
- Memory safety: 119, 120, 121, 122, 125, 190, 191, 415, 416, 476, 680, 770, 787, 843
- Injection and code: 77, 78, 79, 88, 89, 94, 95, 917
- Identity and access: 284, 287, 288, 306, 307, 425, 521, 522, 798, 862, 863, 1391, 1392
- Deserialisation: 502
- Path traversal: 22, 35, 73
- SSRF: 918
- Unrestricted upload: 434

## KPI definitions
- Forensic share = CVEs with `forensicTriage = Yes` / all additions in period.
- Remediation window = due date minus date added, in days.
- Family share = CVEs with at least one CWE in the family / all additions in period (denominator includes CVEs with no CWE recorded).

## Findings (findings, `data/clean/kpis.json`)
- First forensic-triage Yes in the whole catalogue: 2026-06-25. None before.
- 2026: 162 of 383 additions flagged (42.3%). 1 Jul to 23 Dec 2026: 161 of 237 (67.9%). December to 23 Dec: 38 of 57 (66.7%).
- All 162 triage CVEs have a window of exactly 3 days. Non-triage 2026 median window: 14 days.
- Triage group spans 81 vendors: Microsoft 12, Cisco 9, Mitel 9, Linux 7, Fortinet 7, Apache 4.
- Known ransomware use: 5.6% in triage group vs 9.5% in non-triage 2026 additions.
- Family shares, 2021-22 (n=866) to 2026 (n=383): memory safety 28.1% to 13.1%; injection and code 13.6% to 20.1%; identity and access 6.4% to 18.5%; deserialisation 2.8% to 4.4%; path traversal 4.8% to 5.2%; SSRF 0.9% to 3.9%; unrestricted upload 1.2% to 2.6%; no CWE recorded 12.8% to 2.3%.

## Limitations
- KEV lists flaws CISA knows are exploited, not every vulnerability. Absence is not proof of safety.
- The triage flag and 3-day deadline are US federal policy (required-action text references BOD 26-04). The June 2026 step-change may reflect policy as much as attacker behaviour; this analysis cannot separate the two.
- 2021-22 includes backfilled older flaws from catalogue launch, so its mix is not a clean read of exploitation in those years.
- CWE tagging improved over time (no-CWE share 12.8% to 2.3%), which inflates later family shares somewhat. Direction is robust for large moves (identity, memory); small moves need care.
- Family mapping is analyst judgement. Other groupings would move shares at the margin.
- "Unknown" ransomware use does not mean no ransomware use.
- December 2026 is part-month.

## Recommendation
Pair every emergency patch with evidence capture: preserve logs first, hunt for compromise, then patch. Review identity and access controls in parallel, because exploited weakness is concentrating there.

## Files
- `dashboard.png` (green and gold design, rotated from 25 Dec dark blue and 26 Dec medical light blue)
- `caption.txt` (write-up with exactly 5 hashtags)
- `data/raw/` raw downloads and manifest; `data/clean/` clean data, monthly, family, vendor and SQL check outputs, `kpis.json`
- `code/analysis.py`, `code/queries.sql`, `code/make_dashboard.py`
