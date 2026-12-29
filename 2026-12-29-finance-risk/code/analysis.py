"""Household debt risk: individual insolvency, England and Wales, to Nov 2026.

Dataset source: Insolvency Service, Individual Insolvency Statistics
November 2026 (published 18 December 2026), long-run series CSV and data
tables workbook, downloaded 29 December 2026 from GOV.UK.
"""
import json, sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW / "long_run_series_nov2026.csv", na_values=["[z]", "[x]"])
df["date"] = pd.to_datetime(df["period"])
cols = {
    "EW_total_individuals_SA": "total_sa",
    "EW_bankruptcy_SA": "bankruptcy_sa",
    "EW_DRO_SA": "dro_sa",
    "EW_IVA_SA": "iva_sa",
    "EW_total_individuals_NSA": "total_nsa",
    "EW_individual_rate_per_10000": "rate_per_10000",
    "EW_IVA_rate_per_10000": "iva_rate",
    "EW_DRO_rate_per_10000": "dro_rate",
    "EW_bankruptcy_rate_per_10000": "bankruptcy_rate",
    "EW_total_breathing_space_NSA": "breathing_space",
    "EW_mental_health_breathing_space_NSA": "breathing_space_mh",
}
m = df[["period", "date", "year", "month"] + list(cols)].rename(columns=cols)
for c in cols.values():
    m[c] = pd.to_numeric(m[c], errors="coerce")
m = m.sort_values("date").reset_index(drop=True)

# Rolling 12-month totals (seasonally adjusted) and composition
for c in ["total_sa", "iva_sa", "dro_sa", "bankruptcy_sa"]:
    m[c + "_12m"] = m[c].rolling(12).sum()
m["iva_share_12m"] = m["iva_sa_12m"] / m["total_sa_12m"] * 100
m["dro_share_12m"] = m["dro_sa_12m"] / m["total_sa_12m"] * 100
m["bankruptcy_share_12m"] = m["bankruptcy_sa_12m"] / m["total_sa_12m"] * 100
m["iva_share_month"] = m["iva_sa"] / m["total_sa"] * 100
m["total_3m_avg"] = m["total_sa"].rolling(3).mean()
m.to_csv(CLEAN / "monthly_england_wales_clean.csv", index=False)

latest = m.iloc[-1]          # Nov 2026
prev = m.iloc[-2]            # Oct 2026
year_ago = m.iloc[-13]       # Nov 2025 (registration delays; see limitations)
assert latest["period"] == "2026-11"

# Rank of latest month in the full series from Jan 2000
rank = int((m["total_sa"] > latest["total_sa"]).sum()) + 1
top = m.nlargest(6, "total_sa")[["period", "total_sa", "iva_sa", "dro_sa", "bankruptcy_sa"]]
top.to_csv(CLEAN / "highest_months.csv", index=False)

# Benchmark periods
def bench(mask):
    s = m[mask]
    return {c: float(s[c].mean()) for c in ["total_sa", "iva_sa", "dro_sa", "bankruptcy_sa"]} | {"months": int(len(s))}

b_1619 = bench((m.year >= 2016) & (m.year <= 2019))
b_2224 = bench((m.year >= 2022) & (m.year <= 2024))
sep_nov = m.tail(3)["total_sa"].mean()
jun_aug = m.iloc[-6:-3]["total_sa"].mean()

# Breathing Space: 12m to Nov 2026 vs 12m to Nov 2025 (not seasonally adjusted)
bs_12m = m.tail(12)["breathing_space"].sum()
bs_12m_prev = m.iloc[-24:-12]["breathing_space"].sum()

kpis = {
    "latest_period": "2026-11",
    "total_nov2026_sa": int(latest.total_sa),
    "iva_nov2026_sa": int(latest.iva_sa),
    "dro_nov2026_sa": int(latest.dro_sa),
    "bankruptcy_nov2026_sa": int(latest.bankruptcy_sa),
    "mom_pct": round((latest.total_sa / prev.total_sa - 1) * 100, 1),
    "yoy_pct_distorted": round((latest.total_sa / year_ago.total_sa - 1) * 100, 1),
    "rank_since_2000": rank,
    "rate_12m_per_10000": float(latest.rate_per_10000),
    "rate_12m_year_ago": float(year_ago.rate_per_10000),
    "one_in_adults": round(10000 / latest.rate_per_10000),
    "total_12m_sa": int(latest.total_sa_12m),
    "total_12m_year_ago_sa": int(year_ago.total_sa_12m),
    "total_12m_change_pct": round((latest.total_sa_12m / year_ago.total_sa_12m - 1) * 100, 1),
    "iva_12m_sa": int(latest.iva_sa_12m),
    "iva_12m_change_pct": round((latest.iva_sa_12m / year_ago.iva_sa_12m - 1) * 100, 1),
    "dro_12m_change_pct": round((latest.dro_sa_12m / year_ago.dro_sa_12m - 1) * 100, 1),
    "bankruptcy_12m_change_pct": round((latest.bankruptcy_sa_12m / year_ago.bankruptcy_sa_12m - 1) * 100, 1),
    "iva_share_12m_pct": round(float(latest.iva_share_12m), 1),
    "dro_share_12m_pct": round(float(latest.dro_share_12m), 1),
    "bankruptcy_share_12m_pct": round(float(latest.bankruptcy_share_12m), 1),
    "iva_share_12m_year_ago_pct": round(float(year_ago.iva_share_12m), 1),
    "iva_share_nov2026_pct": round(float(latest.iva_share_month), 1),
    "sep_nov_3m_avg": round(float(sep_nov)),
    "jun_aug_3m_avg": round(float(jun_aug)),
    "three_month_change_pct": round((sep_nov / jun_aug - 1) * 100, 1),
    "avg_2016_19": {k: round(v) for k, v in b_1619.items()},
    "avg_2022_24": {k: round(v) for k, v in b_2224.items()},
    "nov2026_vs_2016_19_pct": round((latest.total_sa / b_1619["total_sa"] - 1) * 100, 1),
    "breathing_space_nov2026": int(latest.breathing_space),
    "breathing_space_yoy_pct": round((latest.breathing_space / year_ago.breathing_space - 1) * 100, 1),
    "breathing_space_12m": int(bs_12m),
    "breathing_space_12m_prev": int(bs_12m_prev),
    "breathing_space_12m_change_pct": round((bs_12m / bs_12m_prev - 1) * 100, 1),
    "risk_rating": "AMBER-RED (elevated and rising)",
}
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))
print(json.dumps(kpis, indent=2))

# SQL cross-checks (queries in queries.sql)
con = sqlite3.connect(":memory:")
m.drop(columns=["date"]).to_sql("monthly", con, index=False)
queries = Path(__file__).with_name("queries.sql").read_text().split(";")
names = ["sql_latest_month", "sql_12m_composition", "sql_highest_months"]
for name, q in zip(names, [q.strip() for q in queries if q.strip()]):
    pd.read_sql(q, con).to_csv(CLEAN / f"{name}.csv", index=False)
print("SQL checks written")
