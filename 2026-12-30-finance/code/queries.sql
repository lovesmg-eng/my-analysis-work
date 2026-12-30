-- Cross-check 1: local authority distribution, October 2026 vs October 2025
SELECT
    COUNT(*) AS local_authorities,
    SUM(CASE WHEN change_12m_pct < 0 THEN 1 ELSE 0 END) AS falling,
    ROUND(100.0 * SUM(CASE WHEN change_12m_pct < 0 THEN 1 ELSE 0 END) / COUNT(*), 1)
        AS falling_share_pct,
    ROUND(MIN(change_12m_pct), 2) AS largest_fall_pct,
    ROUND(MAX(change_12m_pct), 2) AS largest_rise_pct
FROM local_authorities;

-- Cross-check 2: nations and English regions ranked by 12-month change
SELECT area, group_name, price_oct_2026, change_12m_pct, change_12m_gbp
FROM (SELECT area, "group" AS group_name, price_oct_2026, change_12m_pct, change_12m_gbp
      FROM places)
ORDER BY change_12m_pct DESC;

-- Cross-check 3: UK average price, most recent six months
SELECT Date, AveragePrice, change_12m_pct
FROM uk_monthly
ORDER BY Date DESC
LIMIT 6;
