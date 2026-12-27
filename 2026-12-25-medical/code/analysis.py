"""True analysis: NHS England RTT waiting times, October 2026.
Downloads are saved in ../data/raw (see sources-and-method.md for URLs).
All KPIs below are calculated here from the raw full-extract CSV weekly bands.
Published headlines are not used as findings; the overview timeseries is used
only to quantify the missing-trust estimate gap in the limitations.
"""
import json, sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data/raw/20261031-RTT-October-2026-full-extract.csv"
CLEAN = BASE / "data/clean"; CLEAN.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW, low_memory=False)
rows_raw, cols_raw = df.shape
dupes = int(df.duplicated().sum())
bands = [c for c in df.columns if c.startswith("Gt ")]  # 105 weekly bands, 0-1 ... 104+
assert len(bands) == 105
for c in bands + ["Total", "Total All", "Patients with unknown clock start date"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
# Weekly bands are blank where a part has no band split (new periods); treat blank as 0 for band sums
df[bands] = df[bands].fillna(0)
df["band_sum"] = df[bands].sum(axis=1)
df["le18"] = df[bands[:18]].sum(axis=1)          # waited up to 18 weeks
df["gt52"] = df[bands[52:]].sum(axis=1)          # waited over 52 weeks
df["gt65"] = df[bands[65:]].sum(axis=1)
df["gt78"] = df[bands[78:]].sum(axis=1)
df["gt104"] = df[bands[-1]]

# England commissioner basis: exclude NONC (commissioned outside England).
# Reconciliation: provider-file total minus NONC = England reported total.
eng = df[df["Commissioner Org Code"] != "NONC"].copy()
nonc_incomplete = float(df[(df["RTT Part Type"] == "Part_2") &
                           (df["Treatment Function Code"] == "C_999") &
                           (df["Commissioner Org Code"] == "NONC")]["Total All"].sum())

def part_total(part):
    return float(eng[(eng["RTT Part Type"] == part) &
                     (eng["Treatment Function Code"] == "C_999")]["Total All"].sum())

incomplete = part_total("Part_2")
dta = part_total("Part_2A")
admitted = part_total("Part_1A")
nonadmitted = part_total("Part_1B")
completed = admitted + nonadmitted
new_periods = part_total("Part_3")

inc_total_rows = eng[(eng["RTT Part Type"] == "Part_2") & (eng["Treatment Function Code"] == "C_999")]
le18 = float(inc_total_rows["le18"].sum()); gt52 = float(inc_total_rows["gt52"].sum())
gt65 = float(inc_total_rows["gt65"].sum()); gt78 = float(inc_total_rows["gt78"].sum())
gt104 = float(inc_total_rows["gt104"].sum())
band_check = float(inc_total_rows["band_sum"].sum())

# Median / 92nd percentile from grouped weekly bands, linear interpolation inside the band
nat_bands = inc_total_rows[bands].sum().values.astype(float)
def grouped_percentile(q):
    cum = np.cumsum(nat_bands); target = q * cum[-1]
    i = int(np.searchsorted(cum, target))
    prev = cum[i-1] if i else 0.0
    return i + (target - prev) / nat_bands[i]  # band i spans weeks i to i+1
median_wk, p92_wk = grouped_percentile(0.50), grouped_percentile(0.92)

# Specialty (exclude C_999 Total rows to avoid double counting; verified they reconcile)
spec = (eng[(eng["RTT Part Type"] == "Part_2") & (eng["Treatment Function Code"] != "C_999")]
        .groupby("Treatment Function Name")[["Total All", "le18", "gt52"]].sum().reset_index()
        .rename(columns={"Total All": "incomplete"}))
spec["share_pct"] = 100 * spec["incomplete"] / spec["incomplete"].sum()
spec["pct_le18"] = 100 * spec["le18"] / spec["incomplete"]
spec["pct_gt52"] = 100 * spec["gt52"] / spec["incomplete"]
spec["share_of_gt52_pct"] = 100 * spec["gt52"] / spec["gt52"].sum()
spec = spec.sort_values("incomplete", ascending=False)
spec.to_csv(CLEAN / "specialty_incomplete.csv", index=False)
assert abs(spec["incomplete"].sum() - incomplete) < 1

# Provider variation (provider basis, all commissioners; minimum 5,000 incomplete pathways)
prov = (df[(df["RTT Part Type"] == "Part_2") & (df["Treatment Function Code"] == "C_999")]
        .groupby(["Provider Org Code", "Provider Org Name"])[["Total All", "le18", "gt52"]].sum()
        .reset_index().rename(columns={"Total All": "incomplete"}))
prov["pct_le18"] = 100 * prov["le18"] / prov["incomplete"]
prov.to_csv(CLEAN / "provider_incomplete.csv", index=False)
big = prov[prov["incomplete"] >= 5000].copy()
big.to_csv(CLEAN / "provider_incomplete_min5000.csv", index=False)

# Weekly band distribution (England incomplete)
band_df = pd.DataFrame({"band_start_week": range(105), "pathways": nat_bands})
band_df["cum_pct"] = 100 * band_df["pathways"].cumsum() / band_df["pathways"].sum()
band_df.to_csv(CLEAN / "weekly_bands_england_incomplete.csv", index=False)

# Flow by specialty: new periods vs completed (admitted + non-admitted), England basis
flow_parts = {}
for label, part in [("new", "Part_3"), ("admitted", "Part_1A"), ("nonadmitted", "Part_1B"), ("incomplete", "Part_2")]:
    flow_parts[label] = (eng[(eng["RTT Part Type"] == part) & (eng["Treatment Function Code"] != "C_999")]
                         .groupby("Treatment Function Name")["Total All"].sum())
flow = pd.DataFrame(flow_parts).fillna(0)
flow["completed"] = flow["admitted"] + flow["nonadmitted"]
flow["net_inflow"] = flow["new"] - flow["completed"]
flow["inflow_per_100_completed"] = 100 * flow["new"] / flow["completed"]
flow = flow.sort_values("net_inflow", ascending=False)
flow.to_csv(CLEAN / "specialty_flow_oct2026.csv")

# SQL cross-checks on the cleaned specialty/provider tables
con = sqlite3.connect(":memory:")
spec.to_sql("specialty", con, index=False); big.to_sql("provider_big", con, index=False)
sql_top5_share = pd.read_sql(
    "SELECT SUM(share_pct) AS top5_share_pct FROM (SELECT share_pct FROM specialty ORDER BY incomplete DESC LIMIT 5)", con)
sql_top5_share.to_csv(CLEAN / "sql_top5_specialty_share.csv", index=False)
sql_prov = pd.read_sql(
    "SELECT COUNT(*) AS providers, MIN(pct_le18) AS min_pct, MAX(pct_le18) AS max_pct FROM provider_big", con)
sql_prov.to_csv(CLEAN / "sql_provider_range.csv", index=False)
con.close()

# Missing-trust estimate gap from the overview timeseries (limitation only, not a finding)
ov = pd.read_excel(BASE / "data/raw/RTT-Overview-Timeseries-Oct26.xlsx", header=None)
oct_row = ov[ov[2].astype(str).str.startswith("2026-10-01")].iloc[0]
# cols: 6 = within 18 with estimates, 10 = >18 with estimates (see header rows in file)
england_with_estimates = float(oct_row[6]) + float(oct_row[10])

kpis = {
    "rows_raw": rows_raw, "cols_raw": cols_raw, "duplicates": dupes,
    "nonc_incomplete_excluded": nonc_incomplete,
    "incomplete_reported_england": incomplete,
    "england_with_missing_trust_estimates": england_with_estimates,
    "missing_trust_gap": england_with_estimates - incomplete,
    "band_sum_check": band_check,
    "le18": le18, "pct_le18": 100 * le18 / incomplete,
    "gt18": incomplete - le18, "pct_gt18": 100 * (incomplete - le18) / incomplete,
    "gt52": gt52, "pct_gt52": 100 * gt52 / incomplete,
    "gt65": gt65, "gt78": gt78, "gt104": gt104,
    "median_weeks_grouped": median_wk, "p92_weeks_grouped": p92_wk,
    "dta": dta, "dta_share_pct": 100 * dta / incomplete,
    "new_periods": new_periods, "completed": completed,
    "admitted": admitted, "nonadmitted": nonadmitted,
    "admitted_share_completed_pct": 100 * admitted / completed,
    "net_inflow": new_periods - completed,
    "inflow_per_100_completed": 100 * new_periods / completed,
    "months_of_completed_to_clear_stock": incomplete / completed,
    "top5_specialty_share_pct": float(sql_top5_share.iloc[0, 0]),
    "providers_min5000": int(len(big)),
    "provider_pct_le18_median": float(big["pct_le18"].median()),
    "provider_pct_le18_q1": float(big["pct_le18"].quantile(0.25)),
    "provider_pct_le18_q3": float(big["pct_le18"].quantile(0.75)),
    "provider_pct_le18_min": float(big["pct_le18"].min()),
    "provider_pct_le18_max": float(big["pct_le18"].max()),
    "unknown_clock_completed": float(eng[(eng["RTT Part Type"].isin(["Part_1A", "Part_1B"])) &
        (eng["Treatment Function Code"] == "C_999")]["Patients with unknown clock start date"].sum()),
}
(CLEAN / "kpis.json").write_text(json.dumps(kpis, indent=2))
print(json.dumps(kpis, indent=2))
print("\nTop specialties:\n", spec.head(8).round(2).to_string(index=False))
print("\nWorst pct_le18, specialty >100k:\n",
      spec[spec.incomplete > 100000].nsmallest(5, "pct_le18").round(2).to_string(index=False))
print("\nFlow:\n", flow.round(1).head(8).to_string())
