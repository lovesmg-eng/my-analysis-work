SELECT COUNT(*) trusts, SUM(type1) type1_attendances, SUM(all_fte) all_fte, SUM(clinical_fte) clinical_fte FROM t;
SELECT CASE WHEN clinical_fte_per1000 < (SELECT AVG(clinical_fte_per1000) FROM t) THEN 'below_mean_staffing' ELSE 'above_mean_staffing' END grp, COUNT(*) trusts, AVG(within4_pct) within4, AVG(bed_occ)*100 bed_occ FROM t GROUP BY grp;
