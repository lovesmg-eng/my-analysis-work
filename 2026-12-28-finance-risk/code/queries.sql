-- Company insolvency risk checks (England and Wales, to November 2026)
-- Tables built by analysis.py from the Insolvency Service long-run CSV and Table 1c.

SELECT period, total_ew_sa, compliq_ew_sa, cvl_ew_sa, admin_ew_sa, tot_rate_ew
FROM monthly ORDER BY date DESC LIMIT 1;

SELECT SUM(total_ew_sa) AS total_sa, SUM(compliq_ew_sa) AS compulsory,
       SUM(cvl_ew_sa) AS cvl, SUM(admin_ew_sa) AS administrations
FROM (SELECT * FROM monthly ORDER BY date DESC LIMIT 12);

SELECT Section, Description, insolvencies_12m_to_nov_2026, change_pct, share_pct
FROM sector ORDER BY insolvencies_12m_to_nov_2026 DESC LIMIT 8;
