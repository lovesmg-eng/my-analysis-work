"""Adult social care workforce, England 2025/26.
Skills for Care ASC-WDS regional and trended downloads.
Calculations are done here from the downloaded workbooks.
"""
import json, sqlite3
from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]
RAW, CLEAN = BASE/"data/raw", BASE/"data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)
ALL = "All sectors - LA, IND and DPR"

def num(s): return pd.to_numeric(s, errors="coerce")

reg = pd.read_excel(RAW/"Regional-area-data-download-2025-26.xlsx",
                    sheet_name="Regional data 2025-26")
tr = pd.read_excel(RAW/"Trended-data-download-2016-17-to-2025-26.xlsx",
                   sheet_name="Trended data 2016-17 to 2025-26")

# --- England headline and role groups ---
eng = reg[(reg.Area=="England")&(reg.Sector==ALL)&(reg.Service=="All services")].copy()
roles = eng[eng["Job Role"].isin(["All job roles","Direct care","Managers",
    "Regulated professions","Other","Care worker","Senior care worker",
    "Registered manager","Registered nurse"])][
    ["Job Role","Total posts","Filled posts","Vacant posts","Vacancy rate",
     "Turnover rate","Leavers","Hourly Pay","Zero-hours contract - Yes",
     "Nationality - British","Nationality - Non EU","Age - 55 and over",
     "Quals - Has relevant SC qualifications"]].copy()
for c in roles.columns[1:]: roles[c]=num(roles[c])
head = roles[roles["Job Role"]=="All job roles"].iloc[0]
roles["vacancy_share_pct"] = roles["Vacant posts"]/head["Vacant posts"]*100
roles["leavers_per_vacancy"] = roles["Leavers"]/roles["Vacant posts"]
roles.to_csv(CLEAN/"england_roles_2025_26.csv", index=False)

# --- Services (all roles and care workers) ---
svc_all = reg[(reg.Area=="England")&(reg.Sector==ALL)]
svc = svc_all[svc_all["Job Role"].isin(["All job roles","Care worker"])][
    ["Service","Job Role","Filled posts","Vacant posts","Vacancy rate",
     "Turnover rate","Leavers","Hourly Pay","Zero-hours contract - Yes"]].copy()
for c in svc.columns[2:]: svc[c]=num(svc[c])
svc["vacancy_share_pct"] = svc["Vacant posts"]/head["Vacant posts"]*100
svc.to_csv(CLEAN/"england_services_2025_26.csv", index=False)

# --- Regions: posts from all-sector rows; turnover/pay from LA+IND rows ---
r_posts = reg[(reg["Area level"]=="Regional")&(reg.Sector==ALL)&
              (reg.Service=="All services")&(reg["Job Role"]=="All job roles")]
r_laind = reg[(reg["Area level"]=="Regional")&(reg.Sector=="All sectors - LA and IND")&
              (reg.Service=="All services")&(reg["Job Role"]=="All job roles")]
regions = pd.DataFrame({
    "region": r_posts.Region.values,
    "filled_posts": num(r_posts["Filled posts"]).values,
    "vacant_posts": num(r_posts["Vacant posts"]).values,
    "vacancy_rate": num(r_posts["Vacancy rate"]).values,
})
la = pd.DataFrame({
    "region": r_laind.Region.values,
    "turnover_rate_la_ind": num(r_laind["Turnover rate (LA + IND only) "]).values,
    "leavers_la_ind": num(r_laind["Leavers (LA + IND only) count"]).values,
    "hourly_pay_la_ind": num(r_laind["Hourly Pay (LA + IND only) "]).values,
    "zero_hours_la_ind": num(r_laind["Zero-hours contract - Yes (LA + IND only) "]).values,
})
regions = regions.merge(la, on="region").sort_values("vacancy_rate", ascending=False)
regions.to_csv(CLEAN/"regions_2025_26.csv", index=False)

# --- Trend 2016/17 to 2025/26, England and West Midlands and Worcestershire ---
def trend(mask, label):
    d = tr[mask][["Year","Total posts","Filled posts","Vacant posts","Vacancy rate"]].copy()
    for c in d.columns[1:]: d[c]=num(d[c])
    d["area"]=label
    return d.sort_values("Year")
trend_eng = trend((tr["Area Level"]=="National")&(tr.Sector==ALL)&
                  (tr.Service=="All services")&(tr["Job role group"]=="All job roles"), "England")
trend_wm = trend((tr["Area Level"]=="Regional")&(tr.Region=="West Midlands")&(tr.Sector==ALL)&
                 (tr.Service=="All services")&(tr["Job role group"]=="All job roles"), "West Midlands")
trend_wor = trend((tr["Local Authority"]=="Worcestershire")&(tr["Area Level"]=="Local authority")&
                  (tr.Sector==ALL)&(tr.Service=="All services")&(tr["Job role group"]=="All job roles"),
                  "Worcestershire")
trend_dc = trend((tr["Area Level"]=="National")&(tr.Sector==ALL)&
                 (tr.Service=="All services")&(tr["Job role group"]=="Direct care"), "England direct care")
pd.concat([trend_eng,trend_wm,trend_wor,trend_dc]).to_csv(CLEAN/"trend_2016_17_to_2025_26.csv", index=False)

def row(df, role): return df[df["Job Role"]==role].iloc[0]
dc, cw, rm = row(roles,"Direct care"), row(roles,"Care worker"), row(roles,"Registered manager")
nonres = svc[(svc.Service=="CQC Non-residential")&(svc["Job Role"]=="All job roles")].iloc[0]
nonres_cw = svc[(svc.Service=="CQC Non-residential")&(svc["Job Role"]=="Care worker")].iloc[0]
careonly = svc[(svc.Service=="CQC Care only home")&(svc["Job Role"]=="All job roles")].iloc[0]
nursing = svc[(svc.Service=="CQC Care home with nursing")&(svc["Job Role"]=="All job roles")].iloc[0]
wm = regions[regions.region=="West Midlands"].iloc[0]
london = regions[regions.region=="London"].iloc[0]
ne = regions[regions.region=="North East"].iloc[0]
e21 = trend_eng[trend_eng.Year=="2021/22"].iloc[0]
e24 = trend_eng[trend_eng.Year=="2024/25"].iloc[0]
e25 = trend_eng[trend_eng.Year=="2025/26"].iloc[0]
wor25 = trend_wor[trend_wor.Year=="2025/26"].iloc[0]

kpis = {
 "filled_posts": int(head["Filled posts"]), "total_posts": int(head["Total posts"]),
 "vacant_posts": int(head["Vacant posts"]), "vacancy_rate_pct": float(head["Vacancy rate"]*100),
 "turnover_rate_pct": float(head["Turnover rate"]*100), "leavers": int(head["Leavers"]),
 "leavers_per_vacancy": float(head["Leavers"]/head["Vacant posts"]),
 "filled_growth_2024_25": int(e25["Filled posts"]-e24["Filled posts"]),
 "vacant_change_2024_25": int(e25["Vacant posts"]-e24["Vacant posts"]),
 "vacancy_rate_2021_22_pct": float(e21["Vacancy rate"]*100),
 "vacant_2021_22": int(e21["Vacant posts"]),
 "direct_care_vacant": int(dc["Vacant posts"]),
 "direct_care_vacancy_share_pct": float(dc["Vacant posts"]/head["Vacant posts"]*100),
 "direct_care_turnover_pct": float(dc["Turnover rate"]*100),
 "care_worker_vacancy_pct": float(cw["Vacancy rate"]*100),
 "care_worker_turnover_pct": float(cw["Turnover rate"]*100),
 "care_worker_leavers": int(cw["Leavers"]),
 "care_worker_hourly_pay": float(cw["Hourly Pay"]),
 "care_worker_zero_hours_pct": float(cw["Zero-hours contract - Yes"]*100),
 "care_worker_non_eu_pct": float(cw["Nationality - Non EU"]*100),
 "registered_manager_vacancy_pct": float(rm["Vacancy rate"]*100),
 "registered_manager_vacant": int(rm["Vacant posts"]),
 "nonres_vacancy_pct": float(nonres["Vacancy rate"]*100),
 "nonres_vacant": int(nonres["Vacant posts"]),
 "nonres_vacancy_share_pct": float(nonres["Vacant posts"]/head["Vacant posts"]*100),
 "nonres_care_worker_vacancy_pct": float(nonres_cw["Vacancy rate"]*100),
 "nonres_care_worker_zero_hours_pct": float(nonres_cw["Zero-hours contract - Yes"]*100),
 "care_only_home_vacancy_pct": float(careonly["Vacancy rate"]*100),
 "nursing_home_vacancy_pct": float(nursing["Vacancy rate"]*100),
 "west_midlands_vacancy_pct": float(wm.vacancy_rate*100),
 "west_midlands_vacant": int(wm.vacant_posts),
 "west_midlands_filled": int(wm.filled_posts),
 "west_midlands_turnover_la_ind_pct": float(wm.turnover_rate_la_ind*100),
 "london_vacancy_pct": float(london.vacancy_rate*100),
 "north_east_vacancy_pct": float(ne.vacancy_rate*100),
 "worcestershire_vacancy_pct": float(wor25["Vacancy rate"]*100),
 "worcestershire_vacant": int(wor25["Vacant posts"]),
 "worcestershire_filled": int(wor25["Filled posts"]),
 "hourly_pay_all": float(head["Hourly Pay"]),
 "zero_hours_all_pct": float(head["Zero-hours contract - Yes"]*100),
 "non_eu_all_pct": float(head["Nationality - Non EU"]*100),
 "age_55_plus_pct": float(head["Age - 55 and over"]*100),
}
(CLEAN/"kpis.json").write_text(json.dumps(kpis, indent=2))
print(json.dumps(kpis, indent=2))

# --- SQL cross-checks on the cleaned tables ---
con = sqlite3.connect(":memory:")
roles.to_sql("roles", con, index=False)
regions.to_sql("regions", con, index=False)
checks = {
 "sql_check_roles.csv": """SELECT "Job Role" role, "Vacant posts" vacant,
   ROUND(100.0*"Vacant posts"/(SELECT "Vacant posts" FROM roles WHERE "Job Role"='All job roles'),1) share_pct
   FROM roles WHERE "Job Role" IN ('Direct care','Managers','Regulated professions','Other')""",
 "sql_check_regions.csv": """SELECT region, vacant_posts,
   ROUND(100.0*vacant_posts/SUM(vacant_posts) OVER (),1) share_pct
   FROM regions ORDER BY vacancy_rate DESC""",
}
for fn, q in checks.items():
    pd.read_sql(q, con).to_csv(CLEAN/fn, index=False)
print("regional vacant sum", regions.vacant_posts.sum(), "vs England", head["Vacant posts"])
