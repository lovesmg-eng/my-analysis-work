# Sources and method
- NHS Workforce Statistics September 2026 data tables workbook, Table 2 organisation clinical FTE, Table 4 emergency medicine doctors national context. https://files.digital.nhs.uk/A7/3B8037/NHS%20HCHS%20Workforce%20Statistics%2C%20Trusts%20and%20core%20organisations%20-%20data%20tables%2C%20September%202026.xlsx SHA256 2a939a2b7012f7970601defba6415d7b6eaad29b3cb77044c462e3be0710cfd9
- NHS England Monthly A&E September 2026 CSV by provider. https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/10/September-2026-CSV-Re72Eh.csv SHA256 05c1863cba4249e38a8a0e0cb265ccbd8a3174b91c1d201a5788cde61b7d614c
- NHS England KH03 overnight beds Q2 2026/27 workbook saved raw, clean acute provider file from 30 Dec medical analysis. SHA256 d83cc1a9e4f5e84c812013ea8ca9aaa4804761d3f0dabcdff60889b6deed7a45
- Inclusion: Type 1 attendances at least 5,000 in September, trust all FTE over 500, matched workforce. 115 trusts, 110 with bed occupancy.
- KPI: clinical FTE per 1,000 Type 1 attendances. Outcomes within 4 hours, 12 hour decision to admit per 1,000 admissions.
- Stats: Pearson, Spearman, quartiles, OLS controlling bed occupancy and admission rate, SQL checks.
- Limitation: overall trust staffing, not ED roster. No national roster collection. Deprivation and acuity not in files used, not invented.
