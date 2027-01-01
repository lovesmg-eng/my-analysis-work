-- Cross-checks on the cleaned tables produced by analysis.py.
-- Tables: los(band, people, share_pct),
--         distance(distance, people, over_2_years, share_of_known_pct, over_2_years_pct),
--         category(category, people, share_pct, over_2_years, over_2_years_pct,
--                  over_10_years, over_10_years_pct)

-- 1. Length of stay bands reconcile to the inpatient total (rounding to
--    the nearest 5 in the source) and the over-two-years count.
SELECT SUM(people) AS total_people,
       SUM(CASE WHEN band IN ('Two years up to five years',
                              'Five years up to ten years',
                              'More than ten years')
                THEN people END) AS over_2_years
FROM los;

-- 2. Distance coverage and the over-50km count.
SELECT SUM(people) AS distance_known,
       SUM(CASE WHEN distance IN ('50 to 100km', '100km or more')
                THEN people END) AS over_50km
FROM distance;

-- 3. Length of stay by learning disability and autism category.
SELECT category, people, over_2_years_pct, over_10_years_pct
FROM category
ORDER BY over_10_years_pct DESC;
