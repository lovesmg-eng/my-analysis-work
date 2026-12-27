-- Aggregate linkage cross-checks on hashed exact keys
SELECT COUNT(*) FROM survey JOIN gp ON survey.k = gp.k;
SELECT COUNT(*) FROM school JOIN gp ON school.k = gp.k;
SELECT COUNT(*) FROM survey JOIN tax ON survey.k = tax.k;
