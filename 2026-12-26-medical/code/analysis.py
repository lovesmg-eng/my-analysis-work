"""True analysis: NHS England Ambulance Quality Indicators (AmbSYS), Nov 2026.
All findings calculated here from the raw CSV. Published headlines not used.
Raw: data/raw/AmbSYS-to-Nov-2026.csv (NHS England, published 10 Dec 2026)
Indicator definitions: data/raw/20260130-AmbSYS-AmbCO-indicator-list.xlsx
Times in the raw file are seconds; converted to minutes here.
"""
import hashlib, json, sqlite3
from pathlib import Path
import pandas as pd, numpy as np

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data/raw/AmbSYS-to-Nov-2026.csv"
CLEAN = BASE / "data/clean"; CLEAN.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW, low_memory=False)
shape_raw, dupes = df.shape, int(df.duplicated().sum())
# '.' and blanks are NHS missing-value codes -> NaN
for c in df.columns[5:]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["date"] = pd.to_datetime(dict(year=df.Year, month=df.Month, day=1))
df = df.sort_values(["date", "Org Code"]).reset_index(drop=True)

TRUSTS = ["R1F","RRU","RX6","RX7","RX8","RX9","RYA","RYC","RYD","RYE","RYF"]
NAMES = {"R1F":"Isle of Wight","RRU":"London","RX6":"North East","RX7":"North West",
 "RX8":"Yorkshire","RX9":"East Midlands","RYA":"West Midlands","RYC":"East of England",
 "RYD":"South East Coast","RYE":"South Central","RYF":"South Western"}
eng = df[df["Org Code"] == "Eng"].copy()
nov26 = eng[(eng.Year==2026)&(eng.Month==11)].iloc[0]
nov25 = eng[(eng.Year==2025)&(eng.Month==11)].iloc[0]
oct26 = eng[(eng.Year==2026)&(eng.Month==10)].iloc[0]

def pct(new, old): return float((new-old)/old*100)
def mins(sec): return float(sec/60)

# Reconciliation: 11 trusts must sum to England; total time / count must match mean
trusts_nov = df[(df.Year==2026)&(df.Month==11)&(df["Org Code"].isin(TRUSTS))].copy()
recon = {
 "trust_calls_sum": int(trusts_nov.A1.sum()), "england_calls": int(nov26.A1),
 "trust_incidents_sum": int(trusts_nov.A7.sum()), "england_incidents": int(nov26.A7),
 "c2_mean_from_total_sec": float(nov26.A30/nov26.A10), "c2_mean_reported_sec": float(nov26.A31),
 "c1_mean_from_total_sec": float(nov26.A24/nov26.A8), "c1_mean_reported_sec": float(nov26.A25),
}
assert recon["trust_calls_sum"] == recon["england_calls"]
assert recon["trust_incidents_sum"] == recon["england_incidents"]

# Standards (NHS Constitution handbook): C1 mean 7m/90th 15m; C2 mean 18m/90th 40m;
# C3 90th 120m; C4 90th 180m. Used only as benchmarks, not as findings.
k = {}
k["raw_rows"], k["raw_cols"], k["raw_duplicates"] = shape_raw[0], shape_raw[1], dupes
k["raw_sha256"] = hashlib.sha256(RAW.read_bytes()).hexdigest()
k["period"] = "November 2026 (time series Nov 2018-Nov 2026 in file; England rows from Aug 2017)"
k["calls_nov26"], k["calls_nov25"] = int(nov26.A1), int(nov25.A1)
k["calls_yoy_pct"] = pct(nov26.A1, nov25.A1)
k["calls_per_day_nov26"], k["calls_per_day_nov25"] = nov26.A1/30, nov25.A1/30
k["incidents_nov26"], k["incidents_nov25"] = int(nov26.A7), int(nov25.A7)
k["incidents_yoy_pct"] = pct(nov26.A7, nov25.A7)
k["contacts_nov26"] = int(nov26.A0)
k["call_answer_mean_sec"] = float(nov26.A2/nov26.A1)   # own calc from total/count
k["call_answer_90th_sec"] = float(nov26.A114)
for cat, cnt, tot, mean, p90, std_mean, std_p90 in [
    ("c1","A8","A24","A25","A26",7,15), ("c2","A10","A30","A31","A32",18,40),
    ("c3","A11","A33","A34","A35",None,120), ("c4","A12","A36","A37","A38",None,180)]:
    k[f"{cat}_incidents"] = int(nov26[cnt])
    k[f"{cat}_mean_min"] = float(nov26[tot]/nov26[cnt]/60)  # own calc
    k[f"{cat}_mean_min_nov25"] = float(nov25[tot]/nov25[cnt]/60)
    k[f"{cat}_mean_min_oct26"] = float(oct26[tot]/oct26[cnt]/60)
    k[f"{cat}_p90_min"] = mins(nov26[p90]); k[f"{cat}_p90_min_nov25"] = mins(nov25[p90])
    if std_mean: k[f"{cat}_mean_vs_standard_x"] = k[f"{cat}_mean_min"]/std_mean
    k[f"{cat}_p90_vs_standard_x"] = k[f"{cat}_p90_min"]/std_p90
categorised = nov26.A8+nov26.A10+nov26.A11+nov26.A12  # C1-C4, C1T is a subset of C1
k["categorised_c1_c4"] = int(categorised)
for cat,cnt in [("c1","A8"),("c2","A10"),("c3","A11"),("c4","A12")]:
    k[f"{cat}_share_categorised_pct"] = float(nov26[cnt]/categorised*100)
# Rank of Nov 2026 C2 mean within 2026 and since Jan 2024
eng["c2_mean_min"] = eng.A30/eng.A10/60
k["c2_mean_rank_2026"] = int(eng[eng.Year==2026].c2_mean_min.rank(ascending=False)[eng[(eng.Year==2026)&(eng.Month==11)].index[0]])
k["c2_mean_rank_since_2024"] = int(eng[eng.date>="2024-01-01"].c2_mean_min.rank(ascending=False)[eng[(eng.Year==2026)&(eng.Month==11)].index[0]])
k["months_since_2024"] = int((eng.date>="2024-01-01").sum())
# Handover burden
k["handovers_known_time"] = int(nov26.A140); k["handovers_unknown_time"] = int(nov26.A148)
k["handover_mean_min"] = float(nov26.A141/nov26.A140/60) if pd.notna(nov26.A141) else mins(nov26.A142)
k["handover_p90_min"] = mins(nov26.A143)
for lbl,col in [("over15","A144"),("over30","A145"),("over60","A146")]:
    k[f"handover_{lbl}"] = int(nov26[col]); k[f"handover_{lbl}_pct"] = float(nov26[col]/nov26.A140*100)
k["handover_beyond30_hours"] = float(nov26.A147/3600)
k["handover_beyond30_hours_nov25"] = float(nov25.A147/3600)
k["handover_beyond30_yoy_pct"] = pct(nov26.A147, nov25.A147)
k["avg_beyond30_per_over30_min"] = float(nov26.A147/nov26.A145/60)
# Outcomes
k["hear_treat"] = int(nov26.A17); k["hear_treat_pct_incidents"] = float(nov26.A17/nov26.A7*100)
k["convey_ed"] = int(nov26.A53); k["convey_ed_pct"] = float(nov26.A53/nov26.A7*100)
k["see_treat"] = int(nov26.A55); k["see_treat_pct"] = float(nov26.A55/nov26.A7*100)
# 12-month weighted means (total time / total incidents), to Nov 2026 vs prior 12m
def window(end_exclusive_start, end):
    return eng[(eng.date>end_exclusive_start)&(eng.date<=end)]
for lbl, sub in [("12m_to_nov26", window("2025-11-01","2026-11-01")),
                 ("prior_12m", window("2024-11-01","2025-11-01"))]:
    k[f"{lbl}_calls"] = int(sub.A1.sum()); k[f"{lbl}_incidents"] = int(sub.A7.sum())
    k[f"{lbl}_c1_mean_min"] = float(sub.A24.sum()/sub.A8.sum()/60)
    k[f"{lbl}_c2_mean_min"] = float(sub.A30.sum()/sub.A10.sum()/60)
    k[f"{lbl}_handover_over30_pct"] = float(sub.A145.sum()/sub.A140.sum()*100)
# Monthly England series 2024-2026 + correlation (descriptive only)
series = eng[eng.date>="2024-01-01"][["date","A1","A7","A8","A10","A11","A12"]].copy()
series["c1_mean_min"] = eng.loc[series.index,"A24"]/eng.loc[series.index,"A8"]/60
series["c2_mean_min"] = eng.loc[series.index,"A30"]/eng.loc[series.index,"A10"]/60
series["c2_p90_min"] = eng.loc[series.index,"A32"]/60
series["handover_over30_pct"] = eng.loc[series.index,"A145"]/eng.loc[series.index,"A140"]*100
series.to_csv(CLEAN/"england_monthly_2024_2026.csv", index=False)
k["corr_c2mean_handover_over30_2024_2026"] = float(series.c2_mean_min.corr(series.handover_over30_pct))
# Trust table Nov 2026
t = trusts_nov.copy(); t["service"] = t["Org Code"].map(NAMES)
t["c1_mean_min"] = t.A24/t.A8/60; t["c2_mean_min"] = t.A30/t.A10/60; t["c2_p90_min"] = t.A32/60
t["handover_mean_min"] = t.A142/60; t["handover_over30_pct"] = t.A145/t.A140*100
t["handover_over60_pct"] = t.A146/t.A140*100; t["beyond30_hours"] = t.A147/3600
t["calls_share_pct"] = t.A1/nov26.A1*100
cols = ["service","Org Code","A1","calls_share_pct","A7","c1_mean_min","c2_mean_min","c2_p90_min",
        "handover_mean_min","handover_over30_pct","handover_over60_pct","beyond30_hours"]
t[cols].sort_values("c2_mean_min").to_csv(CLEAN/"trusts_nov2026.csv", index=False)
main10 = t[t["Org Code"]!="R1F"]  # Isle of Wight is tiny; range reported both ways
k["trust_c2_mean_min_fastest"] = float(t.c2_mean_min.min()); k["trust_c2_mean_fastest_name"] = t.loc[t.c2_mean_min.idxmin(),"service"]
k["trust_c2_mean_min_slowest"] = float(t.c2_mean_min.max()); k["trust_c2_mean_slowest_name"] = t.loc[t.c2_mean_min.idxmax(),"service"]
k["trust_c2_range_x"] = float(t.c2_mean_min.max()/t.c2_mean_min.min())
k["trust_c2_median_min"] = float(t.c2_mean_min.median())
wm = t[t["Org Code"]=="RYA"].iloc[0]
k["west_midlands"] = {c: (float(wm[c]) if c not in ("service","Org Code") else wm[c]) for c in cols}
k["west_midlands_beyond30_share_pct"] = float(wm.A147/nov26.A147*100)
k["reconciliation"] = recon
(CLEAN/"kpis.json").write_text(json.dumps(k, indent=2, default=float))

# SQL cross-checks (SQLite) on the cleaned trust + monthly tables
con = sqlite3.connect(":memory:")
t[cols].to_sql("trusts", con, index=False); series.to_sql("monthly", con, index=False)
sql = (BASE/"code/queries.sql").read_text()
for i, stmt in enumerate([s.strip() for s in sql.split(";") if s.strip() and "SELECT" in s.upper()], 1):
    pd.read_sql(stmt, con).to_csv(CLEAN/f"sql_check_{i}.csv", index=False)
print(json.dumps(k, indent=2, default=float))
