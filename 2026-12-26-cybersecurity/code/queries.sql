-- SQL cross-checks run in analysis.py against the cleaned KEV frame (sqlite).
-- Table: kev (one row per CVE; year_added, window_days and CWE-family flags derived in Python).

-- 1. Forensic triage split and remediation window, 2026 additions
SELECT forensicTriage, COUNT(*) AS n,
       MIN(window_days) AS min_w, MAX(window_days) AS max_w,
       ROUND(AVG(window_days), 2) AS avg_w
FROM kev WHERE year_added = 2026
GROUP BY forensicTriage;

-- 2. Forensic share since July 2026
SELECT COUNT(*) AS additions,
       SUM(forensicTriage = 'Yes') AS forensic_yes,
       ROUND(100.0 * SUM(forensicTriage = 'Yes') / COUNT(*), 1) AS share_pct
FROM kev WHERE dateAdded >= '2026-07-01';

-- 3. Identity and access family share by period
SELECT CASE WHEN year_added IN (2021, 2022) THEN '2021-22'
            WHEN year_added = 2026 THEN '2026' ELSE '2023-25' END AS period,
       COUNT(*) AS n, SUM(Identity_and_access) AS identity_cves,
       ROUND(100.0 * SUM(Identity_and_access) / COUNT(*), 1) AS share_pct
FROM kev GROUP BY period;

-- 4. Memory safety family share by period
SELECT CASE WHEN year_added IN (2021, 2022) THEN '2021-22'
            WHEN year_added = 2026 THEN '2026' ELSE '2023-25' END AS period,
       COUNT(*) AS n, SUM(Memory_safety) AS memory_cves,
       ROUND(100.0 * SUM(Memory_safety) / COUNT(*), 1) AS share_pct
FROM kev GROUP BY period;
