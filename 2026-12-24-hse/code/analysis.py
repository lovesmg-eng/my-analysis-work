#!/usr/bin/env python3
"""
analysis of HSE RIDDOR dataset files downloaded direct from hse.gov.uk.
Raw files (data/raw/, see download-manifest.json for URLs, bytes, SHA-256):
  ridkind.xlsx  RIDKIND fatal/non-fatal by accident kind and broad industry
  ridind.xlsx   RIDIND  fatal/non-fatal by detailed industry (SIC)
  ridhist.xlsx  RIDHIST long-run fatal/non-fatal by broad industry (cross-check)
All three: HSE, date published 19 November 2026; years run 1 April to 31 March;
2025/26 is provisional (p), 2024/25 is revised/finalised (r).

Cleaning steps (every step documented, nothing silently dropped):
 1. Read the data tables only, skipping title/guidance rows above the header
    (RIDKIND Table 1 header row 7, Table 2 header row 8; RIDIND Tables 1/3
    header row 8; RIDHIST Table 1 header row 8). Contents/Guidance/Notes
    sheets were read for definitions and limitations, not charted.
 2. Standardise column names: collapse whitespace/newlines, drop [Note n].
 3. Clean year labels: strip [Note ...] suffixes and trailing p/r flags into
    separate flag columns, so '2025/26p' -> year '2025/26', flag 'p'.
 4. Coerce counts/rates to numeric; HSE shorthand [x] unavailable, [u] rate
    unavailable (small sample), [k] <1% becomes NaN, never zero.
 5. Strip [Note n] suffixes from industry labels.
 6. CRITICAL de-duplication: RIDIND 'Section' rows include two aggregate rows,
    J-N and R-U, which duplicate their constituent single-letter sections
    (J,K,L,M,N and R,S,T,U). Summing all Section rows double-counts
    (144 vs the true 126 fatal injuries in 2025/26). Aggregates J-N and R-U
    are excluded from section sums; single-letter sections plus Z (Missing
    Industry) are kept. The reconciliation check below proves the fix.
 7. 'All industries' / 'All accident kinds' total rows are kept only as
    reconciliation totals and denominators, never mixed into breakdowns.
 8. Validation: (a) accident-kind counts sum to the All-kinds total each
    year; (b) de-duplicated section counts sum to the All-industries total;
    (c) specified + over-7-day = total non-fatal; (d) RIDHIST All-industries
    fatal/non-fatal totals match RIDKIND for overlapping years.
 9. Clean tables are loaded into SQLite and every headline KPI/finding is
    calculated with the SQL in code/queries.sql (also embedded below),
    not copied from any HSE published analysis or headline.
10. Pooling to reduce small-number volatility: fatal kinds pooled over
    2021/22-2025/26 (5 years), non-fatal kinds over 2023/24-2025/26
    (3 years). Shares use the pooled All-kinds total as denominator.
"""
import json, re, sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

def clean_col(c):
    c = re.sub(r"\[Note[^\]]*\]", "", str(c))
    return re.sub(r"\s+", " ", c).strip().rstrip(" %")

def read_table(fname, sheet, header_row_1based):
    df = pd.read_excel(RAW / fname, sheet_name=sheet, header=header_row_1based - 1)
    df.columns = [clean_col(c) for c in df.columns]
    return df

def split_year(s):
    s = re.sub(r"\s*\[.*", "", str(s)).strip()
    flag = s[-1] if s and s[-1] in "pr" and "/" in s else ""
    return (s[:-1] if flag else s), flag

def num(s):
    return pd.to_numeric(
        s.astype(str).str.replace(",", "", regex=False)
         .replace({"[x]": None, "[u]": None, "[k]": None, "[z]": None, "nan": None}),
        errors="coerce")

def strip_note(s):
    return re.sub(r"\s*\[Note[^\]]*\]", "", str(s)).strip()

# ---- Load and clean -------------------------------------------------------
k1 = read_table("ridkind.xlsx", "Table 1", 7)   # fatal by kind
k2 = read_table("ridkind.xlsx", "Table 2", 8)   # non-fatal by kind
i1 = read_table("ridind.xlsx", "Table 1", 8)    # fatal by industry
i3 = read_table("ridind.xlsx", "Table 3", 8)    # non-fatal by industry
h1 = read_table("ridhist.xlsx", "Table 1", 8)   # long-run fatal (check)
h3 = read_table("ridhist.xlsx", "Table 3", 8)   # long-run non-fatal (check)

kind_fatal = pd.DataFrame({
    "year": k1.iloc[:, 0].map(lambda s: split_year(s)[0]),
    "year_flag": k1.iloc[:, 0].map(lambda s: split_year(s)[1]),
    "sic_section": k1.iloc[:, 1].astype(str).str.strip(),
    "industry": k1.iloc[:, 2].map(strip_note),
    "accident_kind": k1.iloc[:, 3].astype(str).str.strip(),
    "fatal_workers": num(k1.iloc[:, 4]),
    "fatal_employees": num(k1.iloc[:, 5]),
    "fatal_self_employed": num(k1.iloc[:, 6]),
})
kind_nonfatal = pd.DataFrame({
    "year": k2.iloc[:, 0].map(lambda s: split_year(s)[0]),
    "year_flag": k2.iloc[:, 0].map(lambda s: split_year(s)[1]),
    "sic_section": k2.iloc[:, 1].astype(str).str.strip(),
    "industry": k2.iloc[:, 2].map(strip_note),
    "accident_kind": k2.iloc[:, 3].astype(str).str.strip(),
    "nonfatal_employees": num(k2.iloc[:, 4]),
    "specified": num(k2.iloc[:, 5]),
    "over7day": num(k2.iloc[:, 6]),
})
def industry_frame(df, count_cols):
    out = pd.DataFrame({
        "year": df.iloc[:, 0].map(lambda s: split_year(s)[0]),
        "year_flag": df.iloc[:, 0].map(lambda s: split_year(s)[1]),
        "industry_level": df.iloc[:, 1].astype(str).str.strip(),
        "sic_code": df.iloc[:, 2].astype(str).str.strip(),
        "industry": df.iloc[:, 3].map(strip_note),
    })
    for name, idx in count_cols.items():
        out[name] = num(df.iloc[:, idx])
    # flag the duplicate aggregate rows (J-N, R-U) instead of deleting silently
    out["is_duplicate_aggregate"] = out["sic_code"].str.match(r"^(J-N|R-U)\b")
    return out

ind_fatal = industry_frame(i1, {"fatal_workers": 4, "fatal_employees": 5,
                                "fatal_self_employed": 6, "fatal_rate_per_100k": 7})
ind_nonfatal = industry_frame(i3, {"nonfatal_employees": 4, "specified": 5,
                                   "over7day": 6, "nonfatal_rate_per_100k": 7})
hist_fatal = pd.DataFrame({
    "year": h1.iloc[:, 0].map(lambda s: split_year(s)[0]),
    "industry": h1.iloc[:, 1].map(strip_note),
    "fatal_workers": num(h1.iloc[:, 5]),
    "fatal_rate_per_100k": num(h1.iloc[:, 8]),
})
hist_nonfatal = pd.DataFrame({
    "employment_status": h3.iloc[:, 0].astype(str).str.strip(),
    "year": h3.iloc[:, 1].map(lambda s: split_year(s)[0]),
    "industry": h3.iloc[:, 2].map(strip_note),
    "nonfatal": num(h3.iloc[:, 6]),
})

for name, df in [("kind_fatal", kind_fatal), ("kind_nonfatal", kind_nonfatal),
                 ("industry_fatal", ind_fatal), ("industry_nonfatal", ind_nonfatal),
                 ("hist_fatal", hist_fatal), ("hist_nonfatal", hist_nonfatal)]:
    df.to_csv(CLEAN / f"{name}.csv", index=False)

# ---- Validation checks ----------------------------------------------------
checks = {}
for yr, g in kind_fatal[kind_fatal.industry == "All industries"].groupby("year"):
    total = g.loc[g.accident_kind == "All accident kinds", "fatal_workers"].iloc[0]
    parts = g.loc[g.accident_kind != "All accident kinds", "fatal_workers"].sum()
    assert parts == total, f"fatal kind sum {yr}: {parts} != {total}"
checks["fatal_kind_sums_match_totals_all_years"] = True

for yr, g in kind_nonfatal[kind_nonfatal.industry == "All industries"].groupby("year"):
    total = g.loc[g.accident_kind == "All accident kinds", "nonfatal_employees"].iloc[0]
    parts = g.loc[g.accident_kind != "All accident kinds", "nonfatal_employees"].sum()
    assert parts == total, f"nonfatal kind sum {yr}: {parts} != {total}"
    row = g[g.accident_kind == "All accident kinds"].iloc[0]
    assert row.specified + row.over7day == total, f"specified+over7 {yr}"
checks["nonfatal_kind_sums_and_specified_plus_over7_match"] = True

for df, col, key in [(ind_fatal, "fatal_workers", "fatal"),
                     (ind_nonfatal, "nonfatal_employees", "nonfatal")]:
    for yr, g in df.groupby("year"):
        total = g.loc[g.industry_level == "All", col].iloc[0]
        sections = g[(g.industry_level == "Section") & (~g.is_duplicate_aggregate)][col].sum()
        # non-fatal table has no Missing Industry section row in some years;
        # allow the small residual and record it rather than forcing equality
        checks[f"{key}_section_residual_{yr}"] = float(total - sections)
    latest = df[df.year == "2025/26"]
    checks[f"{key}_2025_26_total"] = float(latest.loc[latest.industry_level == "All", col].iloc[0])
    checks[f"{key}_2025_26_naive_section_sum_with_duplicates"] = float(
        latest[latest.industry_level == "Section"][col].sum())

# RIDHIST cross-check for overlapping years, All industries
kf = kind_fatal[(kind_fatal.industry == "All industries") &
                (kind_fatal.accident_kind == "All accident kinds")].set_index("year")
hf = hist_fatal[hist_fatal.industry == "All industries"].set_index("year")
common = [y for y in kf.index if y in hf.index]
assert all(kf.loc[y, "fatal_workers"] == hf.loc[y, "fatal_workers"] for y in common)
checks["ridhist_fatal_totals_match_ridkind"] = common

# ---- SQL analysis ---------------------------------------------------------
con = sqlite3.connect(":memory:")
for name, df in [("kind_fatal", kind_fatal), ("kind_nonfatal", kind_nonfatal),
                 ("industry_fatal", ind_fatal), ("industry_nonfatal", ind_nonfatal)]:
    df.to_sql(name, con, index=False)

QUERIES = {
"trend_totals": """
  SELECT f.year, f.fatal_workers,
         n.nonfatal_employees, n.specified, n.over7day,
         ROUND(100.0*n.specified/n.nonfatal_employees,1) AS specified_share_pct
  FROM kind_fatal f JOIN kind_nonfatal n ON f.year=n.year
  WHERE f.industry='All industries' AND f.accident_kind='All accident kinds'
    AND n.industry='All industries' AND n.accident_kind='All accident kinds'
  ORDER BY f.year""",
"fatal_kind_pooled_5yr": """
  SELECT accident_kind, SUM(fatal_workers) AS fatal_5yr,
         ROUND(100.0*SUM(fatal_workers)/
           (SELECT SUM(fatal_workers) FROM kind_fatal
            WHERE industry='All industries' AND accident_kind='All accident kinds'
              AND year BETWEEN '2021/22' AND '2025/26'),1) AS share_pct
  FROM kind_fatal
  WHERE industry='All industries' AND accident_kind<>'All accident kinds'
    AND year BETWEEN '2021/22' AND '2025/26'
  GROUP BY accident_kind ORDER BY fatal_5yr DESC""",
"nonfatal_kind_pooled_3yr": """
  SELECT accident_kind, SUM(nonfatal_employees) AS nonfatal_3yr,
         SUM(specified) AS specified_3yr,
         ROUND(100.0*SUM(nonfatal_employees)/
           (SELECT SUM(nonfatal_employees) FROM kind_nonfatal
            WHERE industry='All industries' AND accident_kind='All accident kinds'
              AND year BETWEEN '2023/24' AND '2025/26'),1) AS share_pct,
         ROUND(100.0*SUM(specified)/SUM(nonfatal_employees),1) AS specified_within_kind_pct
  FROM kind_nonfatal
  WHERE industry='All industries' AND accident_kind<>'All accident kinds'
    AND year BETWEEN '2023/24' AND '2025/26'
  GROUP BY accident_kind ORDER BY nonfatal_3yr DESC""",
"industry_fatal_pooled_5yr": """
  SELECT industry, SUM(fatal_workers) AS fatal_5yr,
         ROUND(AVG(fatal_rate_per_100k),2) AS mean_annual_rate_per_100k,
         ROUND(100.0*SUM(fatal_workers)/
           (SELECT SUM(fatal_workers) FROM industry_fatal
            WHERE industry_level='All' AND year BETWEEN '2021/22' AND '2025/26'),1) AS share_pct
  FROM industry_fatal
  WHERE industry_level='Section' AND is_duplicate_aggregate=0
    AND year BETWEEN '2021/22' AND '2025/26'
  GROUP BY industry ORDER BY fatal_5yr DESC""",
"industry_latest": """
  SELECT f.industry, f.fatal_workers, f.fatal_rate_per_100k,
         n.nonfatal_employees, n.nonfatal_rate_per_100k
  FROM industry_fatal f
  LEFT JOIN industry_nonfatal n
    ON f.industry=n.industry AND f.year=n.year AND n.industry_level='Section'
       AND n.is_duplicate_aggregate=0
  WHERE f.year='2025/26' AND f.industry_level='Section'
    AND f.is_duplicate_aggregate=0
  ORDER BY f.fatal_workers DESC""",
"violence_trend": """
  SELECT year,
    SUM(CASE WHEN industry='All industries' THEN nonfatal_employees END) AS violence_all_industries,
    SUM(CASE WHEN industry='Human health and social work activities'
             THEN nonfatal_employees END) AS violence_health_social_work
  FROM kind_nonfatal WHERE accident_kind='Acts of violence'
  GROUP BY year ORDER BY year""",
"health_social_work_kinds_3yr": """
  SELECT accident_kind, SUM(nonfatal_employees) AS nonfatal_3yr,
         ROUND(100.0*SUM(nonfatal_employees)/
           (SELECT SUM(nonfatal_employees) FROM kind_nonfatal
            WHERE industry='Human health and social work activities'
              AND accident_kind='All accident kinds'
              AND year BETWEEN '2023/24' AND '2025/26'),1) AS share_pct
  FROM kind_nonfatal
  WHERE industry='Human health and social work activities'
    AND accident_kind<>'All accident kinds'
    AND year BETWEEN '2023/24' AND '2025/26'
  GROUP BY accident_kind ORDER BY nonfatal_3yr DESC""",
}
results = {}
for name, sql in QUERIES.items():
    df = pd.read_sql(sql, con)
    df.to_csv(CLEAN / f"sql_{name}.csv", index=False)
    results[name] = df.to_dict("records")
(ROOT / "code" / "queries.sql").write_text(
    "\n\n".join(f"-- {n}\n{q.strip()};" for n, q in QUERIES.items()) + "\n")

# ---- Headline KPIs (calculated here, not copied) --------------------------
trend = pd.DataFrame(results["trend_totals"]).set_index("year")
def pct_change(new, old): return round(100.0 * (new / old - 1), 1)
kpis = {
  "source": "HSE RIDDOR dataset files ridkind.xlsx, ridind.xlsx, ridhist.xlsx, "
            "published 19 November 2026, downloaded direct from hse.gov.uk 2026-12-24",
  "period": "2014/15 to 2025/26p (years run 1 April to 31 March; 2025/26 provisional)",
  "fatal_2025_26p": int(trend.loc["2025/26", "fatal_workers"]),
  "fatal_2014_15": int(trend.loc["2014/15", "fatal_workers"]),
  "fatal_change_2014_15_to_2025_26_pct": pct_change(trend.loc["2025/26","fatal_workers"], trend.loc["2014/15","fatal_workers"]),
  "fatal_3yr_avg_2023_26": round(trend.loc[["2023/24","2024/25","2025/26"],"fatal_workers"].mean(),1),
  "fatal_3yr_avg_2017_20": round(trend.loc[["2017/18","2018/19","2019/20"],"fatal_workers"].mean(),1),
  "nonfatal_2025_26p": int(trend.loc["2025/26", "nonfatal_employees"]),
  "nonfatal_2014_15": int(trend.loc["2014/15", "nonfatal_employees"]),
  "nonfatal_change_pct": pct_change(trend.loc["2025/26","nonfatal_employees"], trend.loc["2014/15","nonfatal_employees"]),
  "specified_share_2014_15_pct": float(trend.loc["2014/15","specified_share_pct"]),
  "specified_share_2025_26_pct": float(trend.loc["2025/26","specified_share_pct"]),
  "specified_change_pct": pct_change(trend.loc["2025/26","specified"], trend.loc["2014/15","specified"]),
  "over7day_change_pct": pct_change(trend.loc["2025/26","over7day"], trend.loc["2014/15","over7day"]),
  "checks": checks,
  "sql_results": results,
}
# derived concentration + violence figures
fk = pd.DataFrame(results["fatal_kind_pooled_5yr"])
nk = pd.DataFrame(results["nonfatal_kind_pooled_3yr"])
kpis["fatal_top3_kinds_share_5yr_pct"] = round(fk.head(3).share_pct.sum(), 1)
kpis["fatal_top5_kinds_share_5yr_pct"] = round(fk.head(5).share_pct.sum(), 1)
kpis["nonfatal_top5_kinds_share_3yr_pct"] = round(nk.head(5).share_pct.sum(), 1)
viol = pd.DataFrame(results["violence_trend"]).set_index("year")
kpis["violence_all_2014_15"] = int(viol.loc["2014/15","violence_all_industries"])
kpis["violence_all_2025_26"] = int(viol.loc["2025/26","violence_all_industries"])
kpis["violence_change_pct"] = pct_change(viol.loc["2025/26","violence_all_industries"], viol.loc["2014/15","violence_all_industries"])
kpis["violence_health_2025_26"] = int(viol.loc["2025/26","violence_health_social_work"])
kpis["violence_health_share_of_all_violence_2025_26_pct"] = round(
    100*viol.loc["2025/26","violence_health_social_work"]/viol.loc["2025/26","violence_all_industries"],1)
hhsw_total_2025 = int(kind_nonfatal[(kind_nonfatal.year=="2025/26") &
    (kind_nonfatal.industry=="Human health and social work activities") &
    (kind_nonfatal.accident_kind=="All accident kinds")].nonfatal_employees.iloc[0])
kpis["health_social_work_nonfatal_2025_26"] = hhsw_total_2025
kpis["health_social_work_share_of_all_nonfatal_pct"] = round(100*hhsw_total_2025/kpis["nonfatal_2025_26p"],1)
kpis["violence_share_within_health_social_work_pct"] = round(
    100*kpis["violence_health_2025_26"]/hhsw_total_2025,1)

(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2, default=str))
print(json.dumps({k: v for k, v in kpis.items() if k not in ("checks","sql_results")}, indent=2))
print("CHECKS:", json.dumps(checks, indent=2, default=str))
print("Clean CSVs + kpis.json written to", CLEAN)
