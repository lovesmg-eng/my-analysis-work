-- NHS Talking Therapies, October 2026: cross-checks on the cleaned ICB table
-- (data/clean/icb_oct_2026.csv, loaded as table "icb" in analysis.py).
-- ICB counts are rounded to the nearest 5 in the source file, so ICB sums
-- differ from exact England totals by a few dozen referrals at most.

-- 1. ICB totals against England: 160,715 referrals, 57,014 finished,
--    25,832 reliable recoveries.
SELECT COUNT(*) AS icbs,
       SUM(Count_ReferralsReceived) AS referrals,
       SUM(Count_FinishedCourseTreatment) AS finished,
       SUM(Count_ReliableRecovery) AS reliable_recoveries
FROM icb;

-- 2. How many of the 36 ICBs meet the 51% reliable recovery target and
--    the 75% six-week access standard, and the recovery range.
SELECT SUM(CASE WHEN Percentage_ReliableRecovery >= 51 THEN 1 ELSE 0 END) AS icbs_at_recovery_target,
       SUM(CASE WHEN Percentage_AccessingServices6WeeksFinishedCourseTreatment >= 75 THEN 1 ELSE 0 END) AS icbs_at_six_week_standard,
       MIN(Percentage_ReliableRecovery) AS recovery_min,
       MAX(Percentage_ReliableRecovery) AS recovery_max
FROM icb;

-- 3. Local check: Herefordshire and Worcestershire, Birmingham and
--    Solihull, and Black Country.
SELECT icb_short, Count_ReferralsReceived, Percentage_ReliableRecovery,
       Percentage_AccessingServices6WeeksFinishedCourseTreatment,
       ROUND(not_seen_share_pct, 1) AS not_seen_share_pct
FROM icb
WHERE ORG_CODE1 IN ('QGH', 'QHL', 'QUA');
