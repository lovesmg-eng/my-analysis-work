-- Cross-checks run inside analysis.py against the cleaned tables
-- (epss: cve, epss, percentile; kev: cveID, epss after the join).

SELECT
  (SELECT COUNT(*) FROM epss) AS all_cves,
  (SELECT COUNT(*) FROM epss WHERE epss >= 0.10) AS queue_at_10pct,
  (SELECT COUNT(*) FROM kev) AS kev_cves,
  (SELECT COUNT(*) FROM kev WHERE epss >= 0.10) AS kev_captured_at_10pct,
  (SELECT COUNT(*) FROM kev WHERE epss < 0.10) AS kev_missed_at_10pct,
  (SELECT COUNT(*) FROM kev WHERE epss < 0.01) AS kev_below_1pct;
