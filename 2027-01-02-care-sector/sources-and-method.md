# Adult social care workforce, England, 2025/26

## Question
Vacancies have fallen. Where does the remaining pressure sit, by role,
service and region, and how large is turnover against the vacancy stock?

## Dataset source
Skills for Care, Adult Social Care Workforce Data Set (ASC-WDS) data
downloads, 2025/26, from
https://www.skillsforcare.org.uk/Adult-Social-Care-Workforce-Data/workforceintelligence/About-our-data/Data-downloads.aspx

Files downloaded 2 January 2027, saved in `data/raw/` with checksums in
`data/raw/download-manifest.json`:
- `Regional-area-data-download-2025-26.xlsx` (2,580 rows, 433 columns)
- `Trended-data-download-2016-17-to-2025-26.xlsx` (199,764 rows)
- `Local-area-data-download-2025-26.xlsx` and
  `ASC-Workforce-Statistical-Appendix-2026.xlsx` downloaded for context;
  the dashboard figures come from the regional and trended files.

## Method
1. Filtered the regional file to England, all sectors (local authority,
   independent and direct payment recipients), all services, by job role.
2. Calculated vacancy shares by role group and service, and leavers per
   vacant post, from the rounded post counts.
3. Read regional filled and vacant posts from the all-sector rows.
   Regional turnover, pay and zero-hours come from the local authority
   plus independent sector rows, because those fields are suppressed in
   the all-sector regional rows.
4. Read the 2016/17 to 2025/26 trend for England, the West Midlands and
   Worcestershire from the trended file.
5. Cross-checked role and regional vacancy shares in SQL
   (`code/queries.sql`, outputs in `data/clean/sql_check_*.csv`).
   Regional vacancies sum to 96,400 against 96,000 for England,
   consistent with rounding.

## KPIs
- Filled, total and vacant posts; vacancy rate and trend since 2016/17
- Turnover rate and leavers; leavers per vacant post
- Vacancy share by role group and by service
- Care worker and registered manager vacancy and turnover
- Mean hourly pay, zero-hours share, nationality shares
- Regional vacancy rates; West Midlands and Worcestershire position

## Key findings
- 1.59m filled posts, 96,000 vacant, vacancy rate 6.2% in 2025/26,
  down from 10.4% and 150,000 vacant in 2021/22.
- Turnover 22.1%, about 320,000 leavers: 3.3 leavers per vacant post.
- Direct care holds 81,000 vacancies, 84.4% of the total, at 6.9%
  vacant and 24.0% turnover.
- Non-residential care holds 52,000 vacancies (54.2%) at 9.0%, against
  4.0% in care only homes and 3.9% in care homes with nursing.
  Care workers in non-residential care are 10.9% vacant.
- Care workers: 7.8% vacant, 28.2% turnover, about 187,000 leavers,
  mean hourly pay £12.95, 29% zero-hours (44% non-residential),
  36% non-EU nationality.
- Registered managers: 10.2% vacant, about 3,000 posts.
- West Midlands 5.4% vacant (8,800), turnover 21.6% (local authority
  and independent sector). Worcestershire 4.4% vacant (about 650),
  down from 10.8% in 2021/22. London highest region at 7.3%,
  North East lowest at 4.9%.

## Limitations
ASC-WDS figures are modelled estimates from employer returns, not a
census, and post counts are rounded, so calculated shares are
approximate. Some fields are suppressed for small groups. Regional
turnover and pay cover local authority and independent sector posts
only. Vacancy means posts employers are actively recruiting to; it
does not measure unmet need for care, hours of care delivered, or
quality. Pay is a mean, so it hides the spread within roles.

## Recommendation
Track turnover and time to fill in non-residential direct care as the
main workforce health measures, with registered manager vacancies as a
separate watch item. The headline vacancy rate alone understates the
recruitment load.
