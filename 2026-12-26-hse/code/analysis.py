"""HSE dangerous occurrences analysis, 26 Dec 2026.

Datasets (downloaded direct from hse.gov.uk, published 19 Nov 2026):
  RIDDO   https://www.hse.gov.uk/statistics/assets/docs/riddo.xlsx
  RIDHIST https://www.hse.gov.uk/statistics/assets/docs/ridhist.xlsx

Cleaning steps
1. Read the Table sheet of RIDDO (header row detected, not assumed) and
   Tables 1 and 3 of RIDHIST. Cover/Notes sheets read for definitions.
2. Strip note markers and provisional/revised suffixes from year labels
   (e.g. "2025/26p" -> "2025/26", flagged provisional separately).
3. Blank counts in RIDDO mean no dangerous occurrences of that type that
   year (per the sheet guidance), so blanks in the count column are set
   to 0 for paragraph rows only. "[x]"/"[u]" shorthand in RIDHIST is set
   to missing, never zero.
4. Keep All / Part / Paragraph rows separate to avoid double counting.
5. Reconcile: paragraph counts and part counts must each sum to the
   published All total for every year (asserted below).
6. Define one analyst grouping, "release or escape" = paragraphs
   10 (biological agents) + 26 (flammable substances) + 27 (substances
   liable to cause harm). "Electrical" = paragraphs 3 + 4.
7. Cross-check headline KPIs in SQL (sqlite) against the Python results.
"""
import hashlib
import json
import re
import sqlite3
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

URLS = {
    "riddo.xlsx": "https://www.hse.gov.uk/statistics/assets/docs/riddo.xlsx",
    "ridhist.xlsx": "https://www.hse.gov.uk/statistics/assets/docs/ridhist.xlsx",
}


def clean_year(v):
    s = str(v).split("[")[0].strip()
    provisional = s.endswith("p")
    return s.rstrip("rp"), provisional


def num(v):
    if v is None or (isinstance(v, str) and v.strip().startswith("[")):
        return None
    return float(v)


# ---- RIDDO ----
wb = openpyxl.load_workbook(RAW / "riddo.xlsx", data_only=True, read_only=True)
rows = list(wb["Table"].iter_rows(values_only=True))
hdr = next(i for i, r in enumerate(rows) if r[0] and str(r[0]).startswith("Year"))
recs = []
for r in rows[hdr + 1:]:
    if not r[0]:
        continue
    year, prov = clean_year(r[0])
    recs.append({
        "year": year, "provisional": prov, "level": r[1],
        "paragraph": str(r[2]).strip(), "description": str(r[3]).strip(),
        "count": int(num(r[4]) or 0),  # blank = none reported (sheet guidance)
    })
do = pd.DataFrame(recs)
do.to_csv(CLEAN / "dangerous_occurrences_clean.csv", index=False)

totals = do[do.level == "All"].set_index("year")["count"]
for year, total in totals.items():
    for level in ("Part", "Paragraph"):
        s = do[(do.year == year) & (do.level == level)]["count"].sum()
        assert s == total, (year, level, s, total)

para = do[do.level == "Paragraph"].copy()
para["paragraph_no"] = para["paragraph"].astype(int)
pivot = para.pivot_table(index=["paragraph_no", "description"], columns="year",
                         values="count", aggfunc="sum").reset_index()
pivot.to_csv(CLEAN / "by_paragraph.csv", index=False)

years = ["2021/22", "2022/23", "2023/24", "2024/25", "2025/26"]
latest, prior = "2025/26", "2024/25"
top = pivot.sort_values(latest, ascending=False).head(10).copy()
top["share_pct"] = top[latest] / totals[latest] * 100
top["change"] = top[latest] - top[prior]
top.to_csv(CLEAN / "top10_latest.csv", index=False)

def group(paras, year):
    return int(para[(para.year == year) & para.paragraph_no.isin(paras)]["count"].sum())

# ---- RIDHIST context (fatal workers, non-fatal employees, all industries) ----
wb2 = openpyxl.load_workbook(RAW / "ridhist.xlsx", data_only=True, read_only=True)
fatal, nonfatal = {}, {}
for r in list(wb2["Table 1"].iter_rows(values_only=True))[8:]:
    if r[1] == "All industries" and r[0] and str(r[0])[:4] in ("2021", "2022", "2023", "2024", "2025"):
        fatal[clean_year(r[0])[0]] = int(num(r[5]))
for r in list(wb2["Table 3"].iter_rows(values_only=True))[8:]:
    if r[0] == "Employee" and str(r[2]).startswith("All industries") and str(r[1])[:4] in ("2021", "2022", "2023", "2024", "2025"):
        nonfatal[clean_year(r[1])[0]] = int(num(r[6]))
ctx = pd.DataFrame({"year": years,
                    "dangerous_occurrences": [int(totals[y]) for y in years],
                    "fatal_injuries_workers": [fatal[y] for y in years],
                    "nonfatal_injuries_employees": [nonfatal[y] for y in years]})
ctx.to_csv(CLEAN / "context_trend.csv", index=False)

increase = int(totals[latest] - totals[prior])
kpis = {
    "period": "2021/22 to 2025/26p",
    "total_latest": int(totals[latest]),
    "total_prior": int(totals[prior]),
    "change_n": increase,
    "change_pct": round(increase / totals[prior] * 100, 1),
    "highest_in_5_years": bool(totals[latest] == totals.max()),
    "avg_prior_3yr": round(float(totals[["2022/23", "2023/24", "2024/25"]].mean()), 1),
    "vs_prior_3yr_avg_pct": round((totals[latest] / totals[["2022/23", "2023/24", "2024/25"]].mean() - 1) * 100, 1),
    "release_group_latest": group([10, 26, 27], latest),
    "release_group_share_pct": round(group([10, 26, 27], latest) / totals[latest] * 100, 1),
    "release_group_change": group([10, 26, 27], latest) - group([10, 26, 27], prior),
    "release_share_of_increase_pct": round((group([10, 26, 27], latest) - group([10, 26, 27], prior)) / increase * 100, 1),
    "electrical_latest": group([3, 4], latest),
    "electrical_change_pct": round((group([3, 4], latest) / group([3, 4], prior) - 1) * 100, 1),
    "top2_share_pct": round(float(top.head(2)[latest].sum()) / totals[latest] * 100, 1),
    "top5_share_pct": round(float(top.head(5)[latest].sum()) / totals[latest] * 100, 1),
    "fatal_latest": fatal[latest], "fatal_prior": fatal[prior],
    "nonfatal_latest": nonfatal[latest], "nonfatal_prior": nonfatal[prior],
    "nonfatal_change_pct": round((nonfatal[latest] / nonfatal[prior] - 1) * 100, 1),
    "totals_by_year": {y: int(totals[y]) for y in years},
    "top_paragraphs": [
        {"paragraph": int(r["paragraph_no"]), "description": r["description"],
         "latest": int(r[latest]), "prior": int(r[prior]),
         "share_pct": round(float(r["share_pct"]), 1), "change": int(r["change"])}
        for _, r in top.iterrows()
    ],
}

# ---- SQL cross-check ----
con = sqlite3.connect(":memory:")
para.to_sql("para", con, index=False)
sql = pd.read_sql("""
  SELECT year, SUM(count) AS total,
         SUM(CASE WHEN paragraph_no IN (10,26,27) THEN count ELSE 0 END) AS release_group,
         SUM(CASE WHEN paragraph_no IN (3,4) THEN count ELSE 0 END) AS electrical
  FROM para GROUP BY year ORDER BY year""", con)
sql.to_csv(CLEAN / "sql_check.csv", index=False)
assert int(sql.set_index("year").loc[latest, "total"]) == kpis["total_latest"]
assert int(sql.set_index("year").loc[latest, "release_group"]) == kpis["release_group_latest"]
assert int(sql.set_index("year").loc[latest, "electrical"]) == kpis["electrical_latest"]

(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))
manifest = {fn: {"url": url, "sha256": hashlib.sha256((RAW / fn).read_bytes()).hexdigest(),
                 "bytes": (RAW / fn).stat().st_size,
                 "downloaded": "2026-12-26", "published": "2026-11-19"}
            for fn, url in URLS.items()}
(RAW / "download-manifest.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps(kpis, indent=2))
