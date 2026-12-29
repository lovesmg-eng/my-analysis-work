SELECT period, total_sa, iva_sa, dro_sa, bankruptcy_sa,
       ROUND(iva_sa * 100.0 / total_sa, 1) AS iva_share_pct,
       rate_per_10000
FROM monthly
WHERE period >= '2026-06'
ORDER BY period;

SELECT
  SUM(CASE WHEN period > '2025-11' THEN total_sa END) AS total_12m_to_nov2026,
  SUM(CASE WHEN period > '2024-11' AND period <= '2025-11' THEN total_sa END) AS total_12m_to_nov2025,
  SUM(CASE WHEN period > '2025-11' THEN iva_sa END) AS iva_12m_to_nov2026,
  ROUND(SUM(CASE WHEN period > '2025-11' THEN iva_sa END) * 100.0 /
        SUM(CASE WHEN period > '2025-11' THEN total_sa END), 1) AS iva_share_12m_pct
FROM monthly;

SELECT period, total_sa, iva_sa, dro_sa, bankruptcy_sa
FROM monthly
ORDER BY total_sa DESC
LIMIT 6;
