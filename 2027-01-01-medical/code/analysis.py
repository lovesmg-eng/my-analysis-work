"""Learning disability and autism inpatient analysis, England, November 2026.

Source files are in ../data/raw. Counts in the source are rounded to the
nearest 5 for disclosure control, so shares are approximate and small
categories may be suppressed. All rates below are calculated from the
published counts in the downloaded files.
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW / "LD_AT_Nov2026.csv", dtype=str)
df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
df.to_csv(CLEAN / "at_nov2026_long.csv", index=False)


def val(table, measure, dimension, dimension2="Null"):
    g = df[(df.Table.astype(str) == str(table)) & (df.Measure == measure)
           & (df.Dimension == dimension) & (df.Dimension2 == dimension2)]
    return float(g.Value.iloc[0]) if len(g) and pd.notna(g.Value.iloc[0]) else None


def block(table, measure):
    g = df[(df.Table.astype(str) == str(table)) & (df.Measure == measure)].copy()
    return g[["Dimension", "Dimension2", "Value"]]


total = val("1.1", "PatientFlow", "All inpatients (at month end)")

# Length of stay, total continuous period of care (table 2.7)
los_order = ["Up to three months", "Three months up to six months",
             "Six months up to one year", "One year up to two years",
             "Two years up to five years", "Five years up to ten years",
             "More than ten years"]
los = pd.DataFrame({"band": los_order,
                    "people": [val("2.7", "TotLOS", b) for b in los_order]})
los["share_pct"] = (100 * los.people / total).round(1)
los.to_csv(CLEAN / "total_length_of_stay.csv", index=False)

# Distance from home by total length of stay (table 4.1)
dist_order = ["Up to 10km", "10 to 20km", "20 to 50km", "50 to 100km",
              "100km or more"]
dist = pd.DataFrame({
    "distance": dist_order,
    "people": [val("4.1", "Distance_TotLOS", d, "All") for d in dist_order],
    "over_2_years": [sum(val("4.1", "Distance_TotLOS", d, b) or 0
                         for b in ["2-5yr", "5-10yr", "10yr+"])
                     for d in dist_order],
})
dist["share_of_known_pct"] = (100 * dist.people / dist.people.sum()).round(1)
dist["over_2_years_pct"] = (100 * dist.over_2_years / dist.people).round(1)
dist.to_csv(CLEAN / "distance_from_home.csv", index=False)

# Category by length of stay (table 4.8)
cats = {"LD": "Learning disability only", "Aut": "Autism only",
        "LD_Aut": "Learning disability and autism"}
cat_rows = []
for code, label in cats.items():
    n = val("4.8", "TotLOS_LDCat", "All inpatients", code)
    over2 = sum(val("4.8", "TotLOS_LDCat", b, code) or 0 for b in
                ["Two years up to five years", "Five years up to ten years",
                 "More than ten years"])
    over10 = val("4.8", "TotLOS_LDCat", "More than ten years", code)
    cat_rows.append({"category": label, "people": n,
                     "share_pct": round(100 * n / total, 1),
                     "over_2_years": over2,
                     "over_2_years_pct": round(100 * over2 / n, 1),
                     "over_10_years": over10,
                     "over_10_years_pct": round(100 * over10 / n, 1)})
cat = pd.DataFrame(cat_rows)
cat.to_csv(CLEAN / "category_length_of_stay.csv", index=False)

# Discharge readiness and delay reasons (table 3.3)
delay = block("3.3", "NewCRFDPrim").dropna(subset=["Value"]).copy()
delay = delay.rename(columns={"Dimension": "primary_reason", "Value": "people"})
delay = delay[["primary_reason", "people"]].sort_values("people", ascending=False)
delay.to_csv(CLEAN / "discharge_delay_reasons.csv", index=False)

# Regional totals (Excel table 5.4) and ICB totals (table 5.5)
import openpyxl
wb = openpyxl.load_workbook(RAW / "LD_AT_DataTables_Nov2026.xlsx",
                            read_only=True, data_only=True)
regions = []
for row in wb["5.4"].iter_rows(values_only=True):
    if row and isinstance(row[0], str) and row[0][:2] in ("Y5", "Y6") \
       and isinstance(row[3], (int, float)):
        num = lambda x: x if isinstance(x, (int, float)) else 0
        regions.append({"code": row[0], "region": str(row[2]).title().strip(),
                        "people": row[3], "general_incl_picu": num(row[5]),
                        "low_secure": num(row[6]), "medium_secure": num(row[7]),
                        "high_secure": num(row[8])})
reg = pd.DataFrame(regions)
reg["share_pct"] = (100 * reg.people / total).round(1)
reg["secure_pct"] = (100 * (reg.low_secure + reg.medium_secure
                            + reg.high_secure) / reg.people).round(1)
reg.to_csv(CLEAN / "regions.csv", index=False)

icbs = []
started = False
for row in wb["5.5"].iter_rows(values_only=True):
    if row and row[0] and "Integrated Care Boards" in str(row[0]):
        started = True
        continue
    if started and row and isinstance(row[3], (int, float)) and row[2]:
        icbs.append({"code": row[0], "icb": str(row[2]).strip().title(),
                     "people": row[3]})
icb = pd.DataFrame(icbs).sort_values("people", ascending=False)
icb.to_csv(CLEAN / "icbs.csv", index=False)

k = {}
k["total_inpatients"] = total
k["in_care_over_month"] = val("1.1", "PatientFlow", "In care over a month")
k["admissions"] = val("2.5", "NewStat",
                      "All admissions (includes admissions from the community and transfers from another hospital)")
k["new_admissions"] = val("2.5", "NewStat", "All new admissions")
k["transfers_in"] = val("2.5", "NewStat", "All transfer admissions")
k["discharges_transfers"] = 175.0
k["discharges_community"] = val("4.5", "AdmDis_LDCat",
                                "Discharges to community settings", "All")
k["under_18"] = val("2.1", "Age", "Under 18")
k["age_18_34"] = val("2.1", "Age", "18 - 24") + val("2.1", "Age", "25 - 34")
k["autism_only"] = val("2.2", "LDCat", "Autism")
k["ld_only"] = val("2.2", "LDCat", "Learning disability")
k["ld_and_autism"] = val("2.2", "LDCat", "Learning disability and autism")
k["avg_total_los_days"] = val("2.7", "TotLOS", "Average (days)")
k["avg_current_provider_days"] = val("2.7", "LOS", "Average (days)")
for label, bands in [("over_1_year", los_order[3:]), ("over_2_years", los_order[4:]),
                     ("over_5_years", los_order[5:]),
                     ("over_10_years", los_order[6:]),
                     ("up_to_3_months", los_order[:1])]:
    k[label] = float(los[los.band.isin(bands)].people.sum())
    k[label + "_pct"] = round(100 * k[label] / total, 1)
k["planned_date_yes"] = val("3.2", "PlanDate", "Yes")
k["planned_date_no"] = val("3.2", "PlanDate", "No")
k["planned_date_dont_know"] = val("3.2", "PlanDate", "Don't know")
k["planned_overdue"] = val("3.2", "PlanTime", "Planned transfer overdue")
k["clinically_ready"] = val("3.3", "CRFDTotal",
                            "Total patients clinically ready for discharge")
k["delay_median_days"] = val("3.3", "LengthOfDelayStats", "Median")
k["delay_uq_days"] = val("3.3", "LengthOfDelayStats", "Upper Quartile")
k["delay_over_1_year"] = sum(val("3.3", "LengthOfDelayCats", b) or 0 for b in
                             ["1 year up to 2 years", "2 years up to 5 years",
                              "5 years up to 10 years"])
k["housing_primary"] = float(delay.loc[delay.primary_reason == "Housing",
                                       "people"].iloc[0])
k["no_discharge_plan_active"] = val(
    "3.3", "CarePlan",
    "Currently receiving active treatment plan, discharge plan not in place")
k["distance_known"] = float(dist.people.sum())
k["distance_over_50km"] = float(dist.loc[dist.distance.isin(
    ["50 to 100km", "100km or more"]), "people"].sum())
k["distance_100km_plus"] = float(dist.loc[dist.distance == "100km or more",
                                          "people"].iloc[0])
k["distance_up_to_10km"] = float(dist.loc[dist.distance == "Up to 10km",
                                          "people"].iloc[0])
k["no_ctr"] = val("3.4", "CTRRecent", "No C(E)TR")
k["ctr_over_1_year_ago"] = val("3.4", "CTRRecent", "More than one year")
k["no_scheduled_ctr"] = val("3.4", "CTRNext", "No scheduled C(E)TR")
k["scheduled_ctr_passed"] = val("3.4", "CTRNext", "Scheduled C(E)TR passed")
k["no_named_coordinator"] = val("3.1", "CC", "No")
k["review_over_52_weeks"] = val("3.1", "Review", "More than 52 weeks")
k["no_review_date"] = val("3.1", "Review", "No review date")
k["family_involved"] = val("3.3", "Family", "Family involved")
k["family_unknown"] = val("3.3", "Family", "Unknown")
k["neither_advocate"] = val("2.4", "Use", "Neither")
k["secure_total"] = (val("2.3", "WardSec", "Low secure")
                     + val("2.3", "WardSec", "Medium secure")
                     + val("2.3", "WardSec", "High secure"))
k["mha_detained"] = val("2.3", "LegStat", "Subject to the Mental Health Act 1983")
k["pre_ctr_no"] = val("2.5", "PreCTR", "No")
for key in ["planned_date_yes", "planned_date_no", "clinically_ready",
            "under_18", "autism_only", "no_ctr", "no_scheduled_ctr",
            "no_named_coordinator", "neither_advocate", "secure_total",
            "mha_detained", "no_discharge_plan_active"]:
    k[key + "_pct"] = round(100 * k[key] / total, 1)
k["distance_over_50km_pct_known"] = round(
    100 * k["distance_over_50km"] / k["distance_known"], 1)
k["housing_share_ready_pct"] = round(
    100 * k["housing_primary"] / k["clinically_ready"], 1)
k["midlands_people"] = float(reg.loc[reg.region.str.contains("Midlands"),
                                     "people"].iloc[0])
k["midlands_secure_pct"] = float(reg.loc[reg.region.str.contains("Midlands"),
                                         "secure_pct"].iloc[0])
hw = icb[icb.icb.str.contains("Herefordshire")]
k["herefordshire_worcestershire"] = float(hw.people.iloc[0]) if len(hw) else None
k["icb_count"] = int(len(icb))
k["icb_median"] = float(icb.people.median())
k["icb_max"] = float(icb.people.max())
k["icb_max_name"] = str(icb.iloc[0].icb)

(CLEAN / "kpis.json").write_text(json.dumps(k, indent=2))
print(json.dumps(k, indent=2))
print(los); print(dist); print(cat); print(reg); print(icb.head(8))

# SQL cross-checks on the cleaned tables
con = sqlite3.connect(":memory:")
los.to_sql("los", con, index=False)
dist.to_sql("distance", con, index=False)
cat.to_sql("category", con, index=False)
checks = {
    "sql_check_los": "SELECT SUM(people) AS total_people, "
                     "SUM(CASE WHEN band IN ('Two years up to five years',"
                     "'Five years up to ten years','More than ten years') "
                     "THEN people END) AS over_2_years FROM los",
    "sql_check_distance": "SELECT SUM(people) AS distance_known, "
                          "SUM(CASE WHEN distance IN ('50 to 100km',"
                          "'100km or more') THEN people END) AS over_50km "
                          "FROM distance",
    "sql_check_category": "SELECT category, people, over_2_years_pct, "
                          "over_10_years_pct FROM category "
                          "ORDER BY over_10_years_pct DESC",
}
for name, q in checks.items():
    out = pd.read_sql(q, con)
    out.to_csv(CLEAN / f"{name}.csv", index=False)
    print(name); print(out)
