# Futureland linked data analysis

Dataset source: Futureland school census, survey, tax and GP files supplied for analysis.

## Method
Cleaned field names and formats in Python. Parsed dates day first, removed thousands separators from income and tax. Exact person key used internally only: first name, surname, date of birth and sex, normalised. SQL joins on hashed keys cross-checked linkage counts. Aggregate results only; no personal records published.

## KPIs
Records, unique exact keys, pairwise linkage rate as share of smaller dataset, people in all four, income completeness and median, tax median and total, duplicate keys, missing cells, date validity.

## Findings
10,903 records, 7,626 unique people, 2 in all four. School-GP 702 matches, 78.0% of school. Tax-GP 1,935, 64.5% of tax. Survey-tax 426, 42.6%. Survey-GP 415, 41.5%. School-survey 123, 13.7%. School-tax 14, 1.6%. Survey median income £34,600 from 668 recorded, 332 missing. Full-time 506 of 1,000. Median tax paid £4,286, total £16.02m, 237 zero or negative. GP 6,003 records, 5,999 unique exact keys. School 899 unique NHS numbers from 900 records, 791 shared with GP.

## Limitations
Reference and interaction dates fall in 2125 to 2130, so timing analysis is not credible without correction. Exact matching misses spelling and date variants, so linkage is a lower bound. Missing income is concentrated by employment status. Synthetic or teaching data should not drive real policy.

## Recommendation
Introduce a shared pseudonymised person identifier, validate dates at entry, publish linkage coverage by subgroup, and review unmatched records before building a single population view.
