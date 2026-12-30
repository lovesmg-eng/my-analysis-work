"""NHS bed occupancy (KH03) Q2 2026/27, with Q1 2026/27 comparison.

Source files are the NHS England KH03 overnight workbooks saved in data/raw.
All figures below are calculated here from the provider, region and specialty
rows in those files. The England row is used only as a reconciliation check.
"""
import json, sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW, CLEAN = BASE / "data/raw", BASE / "data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)
FILES = {"2026Q1": "NHS-organisations-in-England-Quarter-1-2026-27-Overnight.xlsx",
         "2026Q2": "NHS-organisations-in-England-Quarter-2-2026-27-Overnight.xlsx"}
SECTORS = ["total", "general_acute", "learning_disability", "maternity", "mental_illness"]

def read_sector(quarter):
    df = pd.read_excel(RAW / FILES[quarter], sheet_name="NHS Trust by Sector", header=None)
    rows = df.iloc[15:].copy()  # row 16 onwards: England, blank, providers
    out = pd.DataFrame({
        "quarter": quarter,
        "region_code": rows[3], "org_code": rows[4], "org_name": rows[5],
    })
    for i, s in enumerate(SECTORS):
        out[f"available_{s}"] = pd.to_numeric(rows[6 + i], errors="coerce")
        out[f"occupied_{s}"] = pd.to_numeric(rows[12 + i], errors="coerce")
    return out.dropna(subset=["org_name"]).reset_index(drop=True)

def read_region(quarter):
    df = pd.read_excel(RAW / FILES[quarter], sheet_name="Region by Sector", header=None)
    rows = df.iloc[15:].copy()
    out = pd.DataFrame({"quarter": quarter, "region_code": rows[3], "region": rows[4]})
    for i, s in enumerate(SECTORS):
        out[f"available_{s}"] = pd.to_numeric(rows[5 + i], errors="coerce")
        out[f"occupied_{s}"] = pd.to_numeric(rows[11 + i], errors="coerce")
    return out.dropna(subset=["region"]).reset_index(drop=True)

def read_specialty(quarter):
    df = pd.read_excel(RAW / FILES[quarter], sheet_name="Occupied by Specialty", header=None)
    header = df.iloc[14]
    eng = df.iloc[15]
    recs = []
    for c in range(6, df.shape[1]):
        name = header[c]
        if pd.isna(name):
            continue
        recs.append({"quarter": quarter, "specialty": str(name).strip(),
                     "occupied_beds_england": pd.to_numeric(eng[c], errors="coerce")})
    return pd.DataFrame(recs)

trusts = pd.concat([read_sector(q) for q in FILES], ignore_index=True)
regions = pd.concat([read_region(q) for q in FILES], ignore_index=True)
spec = pd.concat([read_specialty(q) for q in FILES], ignore_index=True)

england = trusts[trusts.org_name == "England"].copy()
providers = trusts[trusts.org_name != "England"].copy()
for s in SECTORS:
    providers[f"occupancy_{s}"] = providers[f"occupied_{s}"] / providers[f"available_{s}"]
    providers[f"free_{s}"] = providers[f"available_{s}"] - providers[f"occupied_{s}"]
regions["occupancy_general_acute"] = regions.occupied_general_acute / regions.available_general_acute
regions["free_general_acute"] = regions.available_general_acute - regions.occupied_general_acute

k = {}
# Reconciliation: provider sums and region sums against the England row
for q in FILES:
    e = england[england.quarter == q].iloc[0]
    p = providers[providers.quarter == q]
    r = regions[(regions.quarter == q) & (regions.region != "England")]
    k[q] = {
        "providers": int(len(p)),
        "england_available_total": float(e.available_total),
        "provider_sum_available_total": float(p.available_total.sum()),
        "region_sum_available_total": float(r.available_total.sum()),
        "england_occupied_total": float(e.occupied_total),
        "provider_sum_occupied_total": float(p.occupied_total.sum()),
    }
    for s in SECTORS:
        k[q][f"available_{s}"] = float(e[f"available_{s}"])
        k[q][f"occupied_{s}"] = float(e[f"occupied_{s}"])
        k[q][f"occupancy_{s}"] = float(e[f"occupied_{s}"] / e[f"available_{s}"])
        k[q][f"free_{s}"] = float(e[f"available_{s}"] - e[f"occupied_{s}"])

q2 = providers[providers.quarter == "2026Q2"].copy()
q1 = providers[providers.quarter == "2026Q1"].copy()
# Sizeable acute providers only. One provider (Countess of Chester) reports
# available general and acute beds with zero occupied in both quarters, which
# is not credible as occupancy; it stays in the England total but is excluded
# from provider distribution and free-bed calculations, and flagged.
ga2_all = q2[q2.available_general_acute >= 100].copy()
ga2 = ga2_all[ga2_all.occupied_general_acute > 0].copy()
ga1 = q1[(q1.available_general_acute >= 100) & (q1.occupied_general_acute > 0)].copy()
k["zero_occupied_ga_providers_q2"] = ga2_all[ga2_all.occupied_general_acute == 0][
    ["org_code", "org_name", "available_general_acute"]].to_dict("records")
# Completeness: providers in Q1 file but absent from Q2 file
absent = q1[~q1.org_code.isin(q2.org_code)]
k["absent_in_q2"] = absent[["org_code", "org_name", "available_general_acute",
                            "occupied_general_acute"]].to_dict("records")
# Sensitivity: England Q2 general and acute occupancy if the absent providers
# are added back at their Q1 available and occupied levels
e2 = england[england.quarter == "2026Q2"].iloc[0]
# North Bristol (RVJ) is excluded from the sensitivity: Bristol NHS Foundation
# Trust available beds roughly double in Q2, consistent with those beds
# moving into the merged trust rather than disappearing.
absent_adj = absent[absent.org_code != "RVJ"]
adj_avail = e2.available_general_acute + absent_adj.available_general_acute.sum()
adj_occ = e2.occupied_general_acute + absent_adj.occupied_general_acute.sum()
k["sensitivity_ga"] = {"available": float(adj_avail), "occupied": float(adj_occ),
                       "occupancy": float(adj_occ / adj_avail),
                       "free": float(adj_avail - adj_occ)}
k["acute_providers_100plus_q2"] = int(len(ga2))
for t in [0.85, 0.90, 0.92, 0.95, 0.98, 1.00]:
    k[f"ga_at_or_above_{int(t*100)}"] = int((ga2.occupancy_general_acute >= t).sum())
k["ga_occupancy_median"] = float(ga2.occupancy_general_acute.median())
k["ga_occupancy_q1"] = float(ga2.occupancy_general_acute.quantile(0.25))
k["ga_occupancy_q3"] = float(ga2.occupancy_general_acute.quantile(0.75))
k["ga_occupancy_min"] = float(ga2.occupancy_general_acute.min())
k["ga_occupancy_max"] = float(ga2.occupancy_general_acute.max())
top = ga2.nlargest(8, "occupancy_general_acute")[["org_code", "org_name", "available_general_acute", "occupied_general_acute", "occupancy_general_acute", "free_general_acute"]]
bot = ga2.nsmallest(5, "occupancy_general_acute")[["org_code", "org_name", "available_general_acute", "occupied_general_acute", "occupancy_general_acute", "free_general_acute"]]
k["highest_ga"] = top.to_dict("records")
k["lowest_ga"] = bot.to_dict("records")
# Concentration of free general and acute beds
free_sorted = ga2.sort_values("free_general_acute", ascending=False)
k["free_ga_total_providers100"] = float(free_sorted.free_general_acute.sum())
for n in [5, 10, 20]:
    k[f"free_ga_top{n}_share"] = float(free_sorted.head(n).free_general_acute.sum() / free_sorted.free_general_acute.sum())
k["providers_free_under_20"] = int((ga2.free_general_acute < 20).sum())
k["providers_free_under_10"] = int((ga2.free_general_acute < 10).sum())
# Midlands acute providers
mid = ga2[ga2.region_code == "Y60"].copy()
k["midlands"] = {
    "acute_providers_100plus": int(len(mid)),
    "available_ga": float(mid.available_general_acute.sum()),
    "occupied_ga": float(mid.occupied_general_acute.sum()),
    "occupancy_ga": float(mid.occupied_general_acute.sum() / mid.available_general_acute.sum()),
    "at_or_above_95": int((mid.occupancy_general_acute >= 0.95).sum()),
    "highest": mid.nlargest(5, "occupancy_general_acute")[["org_code", "org_name", "available_general_acute", "occupancy_general_acute", "free_general_acute"]].to_dict("records"),
}
# Quarter change, matched providers
m = ga1.set_index("org_code").join(ga2.set_index("org_code"), lsuffix="_q1", rsuffix="_q2", how="inner")
k["matched_acute_providers"] = int(len(m))
k["matched_occupancy_up"] = int((m.occupancy_general_acute_q2 > m.occupancy_general_acute_q1).sum())
k["matched_available_change"] = float(m.available_general_acute_q2.sum() - m.available_general_acute_q1.sum())
k["matched_occupied_change"] = float(m.occupied_general_acute_q2.sum() - m.occupied_general_acute_q1.sum())
# Specialty share of occupied beds (England row, Q2)
s2 = spec[spec.quarter == "2026Q2"].copy()
s2["share_of_occupied"] = s2.occupied_beds_england / s2.occupied_beds_england.sum()
k["specialty_occupied_sum_q2"] = float(s2.occupied_beds_england.sum())
k["specialty_top10"] = s2.nlargest(10, "occupied_beds_england").to_dict("records")
# Mental illness pressure
mh2 = q2[q2.available_mental_illness >= 50]
k["mh_providers_50plus"] = int(len(mh2))
k["mh_at_or_above_95"] = int(((mh2.occupied_mental_illness / mh2.available_mental_illness) >= 0.95).sum())
k["mh_median_occupancy"] = float((mh2.occupied_mental_illness / mh2.available_mental_illness).median())

providers.to_csv(CLEAN / "providers_by_sector.csv", index=False)
regions.to_csv(CLEAN / "regions_by_sector.csv", index=False)
s2.sort_values("occupied_beds_england", ascending=False).to_csv(CLEAN / "specialty_occupied_q2.csv", index=False)
ga2.sort_values("occupancy_general_acute", ascending=False).to_csv(CLEAN / "acute_providers_q2_ranked.csv", index=False)

# SQL cross-checks on the cleaned provider table
con = sqlite3.connect(":memory:")
providers.to_sql("providers", con, index=False)
checks = {
    "sql_check_1_sector_totals": """SELECT quarter, COUNT(*) providers,
        ROUND(SUM(available_total),1) available_total, ROUND(SUM(occupied_total),1) occupied_total,
        ROUND(100.0*SUM(occupied_general_acute)/SUM(available_general_acute),2) ga_occupancy_pct
        FROM providers GROUP BY quarter""",
    "sql_check_2_ga_thresholds": """SELECT COUNT(*) acute_100plus,
        SUM(occupancy_general_acute>=0.92) at_92, SUM(occupancy_general_acute>=0.95) at_95,
        SUM(occupancy_general_acute>=0.98) at_98, SUM(free_general_acute<20) free_under_20
        FROM providers WHERE quarter='2026Q2' AND available_general_acute>=100 AND occupied_general_acute>0""",
    "sql_check_3_midlands": """SELECT COUNT(*) acute_100plus,
        ROUND(SUM(available_general_acute),1) available_ga,
        ROUND(100.0*SUM(occupied_general_acute)/SUM(available_general_acute),2) occupancy_pct
        FROM providers WHERE quarter='2026Q2' AND region_code='Y60' AND available_general_acute>=100 AND occupied_general_acute>0""",
}
for name, sql in checks.items():
    pd.read_sql(sql, con).to_csv(CLEAN / f"{name}.csv", index=False)

(CLEAN / "kpis.json").write_text(json.dumps(k, indent=1, default=str))
print(json.dumps(k, indent=1, default=str)[:6000])
