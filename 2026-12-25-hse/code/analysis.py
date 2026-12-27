"""HSE analysis 2026-12-25: working days lost / ill health (LFS).
Downloads are in ../data/raw (direct from hse.gov.uk, published 19 Nov 2026).
Cleans, reconciles, calculates KPIs in Python + SQL (sqlite). No published
HSE headline analysis is copied as a finding."""
import hashlib, json, re, sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, CLEAN = ROOT/"data/raw", ROOT/"data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)
URLS = {f: f"https://www.hse.gov.uk/statistics/assets/docs/{f}.xlsx"
        for f in ["lfswdl","lfsilltyp","lfsillind","lfsinjsum"]}

def load(fname, sheet):
    raw = pd.read_excel(RAW/fname, sheet_name=sheet, header=None)
    hdr = int(raw[raw[0].astype(str).str.startswith("Sort key")].index[0])
    df = pd.read_excel(RAW/fname, sheet_name=sheet, header=hdr)
    df.columns = [re.sub(r"\s+"," ",str(c).split("\n")[0]).strip() for c in df.columns]
    return df

def num(s):  # [U1]/[U2]/[Z] -> NaN, never zero
    return pd.to_numeric(s.astype(str).str.replace(",","",regex=False), errors="coerce")

def year_clean(s):
    return s.astype(str).str.replace(r"\s*\[Note.*?\]\s*","",regex=True).str.strip()

# --- manifest ---
manifest = {"downloaded":"2026-12-25","published":"19 November 2026","files":{}}
for name,url in URLS.items():
    p = RAW/f"{name}.xlsx"
    manifest["files"][p.name] = {"url":url,"bytes":p.stat().st_size,
        "sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
(RAW/"download-manifest.json").write_text(json.dumps(manifest,indent=2))

# --- working days lost total (LFSWDL) + injury days (LFSINJSUM T4) ---
wdl = load("lfswdl.xlsx","Table-1")
wdl = wdl[wdl.Period=="Annual"].copy()
wdl["year"]=year_clean(wdl["Year(s)"]); wdl["days_k"]=num(wdl["Days lost: Estimate (000s)"])
wdl["per_worker"]=num(wdl["Days lost per worker: Estimate"])
wdl = wdl[["year","days_k","per_worker"]].dropna(subset=["days_k"])

inj = load("lfsinjsum.xlsx","Table-4"); inj=inj[inj.Period=="Annual"].copy()
inj["year"]=year_clean(inj["Year(s)"]); inj["inj_days_k"]=num(inj["Days lost: Estimate (000s)"])
inj["inj_per_case"]=num(load("lfsinjsum.xlsx","Table-5").query("Period=='Annual'")["Days lost per case: Estimate"]).values
inj = inj[["year","inj_days_k","inj_per_case"]]

# --- ill health by type: prevalence (T1) + days per case (T4) ---
prev = load("lfsilltyp.xlsx","Table-1"); days = load("lfsilltyp.xlsx","Table-4")
def tidy(df, valcol, out):
    d=df[df.Period=="Annual"].copy(); d["year"]=year_clean(d["Year(s)"])
    d[out]=num(d[valcol]); return d
prev=tidy(prev,"Prevalence: Estimate (000s)","cases_k")
prev["rate"]=num(prev["Prevalence rate per 100,000: Estimate"])
days=tidy(days,"Days lost: Estimate (000s)","days_k")
days["per_case"]=num(days["Days lost per case: Estimate"])
typ = prev[["year","Level","Type of illness","cases_k","rate"]].merge(
      days[["year","Type of illness","days_k","per_case"]], on=["year","Type of illness"], how="left")

# --- industry (current/most recent job only - different base, kept separate) ---
ind = load("lfsillind.xlsx","Table-1"); ind=ind[ind.Period=="Annual"].copy()
ind["year"]=year_clean(ind["Year(s)"]); ind["cases_k"]=num(ind["Prevalence: Estimate (000s)"])
ind["rate"]=num(ind["Prevalence rate per 100,000: Estimate"])
ind_d = load("lfsillind.xlsx","Table-9"); ind_d=ind_d[ind_d.Period=="Annual"].copy()
ind_d["year"]=year_clean(ind_d["Year(s)"]); ind_d["days_k"]=num(ind_d["Days lost: Estimate (000s)"])
ind_d["per_worker"]=num(ind_d[[c for c in ind_d.columns if "per worker" in c.lower()][0]])
ind = ind[["year","Level","Industry","cases_k","rate"]].merge(
      ind_d[["year","Industry","days_k","per_worker"]], on=["year","Industry"], how="left")

wdl.to_csv(CLEAN/"days_lost_total.csv",index=False)
inj.to_csv(CLEAN/"injury_days.csv",index=False)
typ.to_csv(CLEAN/"ill_health_by_type.csv",index=False)
ind.to_csv(CLEAN/"ill_health_by_industry.csv",index=False)

# --- SQL checks / calculations ---
con=sqlite3.connect(":memory:")
for name,df in [("wdl",wdl),("inj",inj),("typ",typ),("ind",ind)]:
    df.to_sql(name,con,index=False)
queries = {
 "sql_reconcile_2025_26": """
   SELECT w.year, w.days_k AS total_days_k, t.days_k AS illness_days_k,
          i.inj_days_k, t.days_k+i.inj_days_k AS illness_plus_injury_k,
          w.days_k-(t.days_k+i.inj_days_k) AS residual_k
   FROM wdl w JOIN typ t ON t.year=w.year AND t."Type of illness"='All illness'
   JOIN inj i ON i.year=w.year WHERE w.year IN ('2018/19','2023/24','2024/25','2025/26')""",
 "sql_type_shares_2025_26": """
   SELECT "Type of illness" AS type, cases_k, days_k, per_case,
     ROUND(100.0*cases_k/(SELECT cases_k FROM typ WHERE year='2025/26' AND Level='All'),1) AS case_share_pct,
     ROUND(100.0*days_k/(SELECT days_k FROM typ WHERE year='2025/26' AND Level='All'),1) AS days_share_pct
   FROM typ WHERE year='2025/26' AND Level='Main' ORDER BY days_k DESC""",
 "sql_industry_2025_26": """
   SELECT Industry, cases_k, rate, days_k, per_worker FROM ind
   WHERE year='2025/26' AND Level='Section' AND rate IS NOT NULL ORDER BY rate DESC""",
 "sql_trend": """
   SELECT w.year, w.days_k, w.per_worker, i.inj_days_k,
     ROUND(100.0*(w.days_k-i.inj_days_k)/w.days_k,1) AS illness_share_of_days_pct
   FROM wdl w LEFT JOIN inj i ON i.year=w.year
   WHERE w.year>='2014/15' ORDER BY w.year""",
}
for name,q in queries.items():
    pd.read_sql(q,con).to_csv(CLEAN/f"{name}.csv",index=False)
(ROOT/"code/queries.sql").write_text("\n\n".join(f"-- {k}\n{v.strip()};" for k,v in queries.items()))

# --- KPIs ---
def g(df,year,col,**kw):
    d=df[df.year==year]
    for k,v in kw.items(): d=d[d[k]==v]
    return float(d[col].iloc[0])
latest="2025/26"
total=g(wdl,latest,"days_k"); ill=g(typ,latest,"days_k",Level="All"); injd=g(inj,latest,"inj_days_k")
stress_c=g(typ,latest,"cases_k",**{"Type of illness":"Stress, depression or anxiety"})
stress_d=g(typ,latest,"days_k",**{"Type of illness":"Stress, depression or anxiety"})
msd_c=g(typ,latest,"cases_k",**{"Type of illness":"Musculoskeletal disorders"})
msd_d=g(typ,latest,"days_k",**{"Type of illness":"Musculoskeletal disorders"})
all_c=g(typ,latest,"cases_k",Level="All")
def pct(a,b): return round(100*(a/b-1),1)
kpis={
 "period":"2014/15-2025/26 (annual; no 2020/21 days-lost data)",
 "total_days_m":round(total/1000,2),"illness_days_m":round(ill/1000,2),
 "injury_days_m":round(injd/1000,2),"residual_k":round(total-ill-injd),
 "illness_share_days_pct":round(100*ill/total,1),
 "per_worker_2025_26":g(wdl,latest,"per_worker"),
 "per_worker_2018_19":g(wdl,"2018/19","per_worker"),
 "total_days_change_vs_2018_19_pct":pct(total,g(wdl,"2018/19","days_k")),
 "total_days_change_vs_2014_15_pct":pct(total,g(wdl,"2014/15","days_k")),
 "avg_days_2016_19_m":round(wdl[wdl.year.isin(["2016/17","2017/18","2018/19"])].days_k.mean()/1000,2),
 "avg_days_2023_26_m":round(wdl[wdl.year.isin(["2023/24","2024/25","2025/26"])].days_k.mean()/1000,2),
 "all_cases_k":all_c,"stress_cases_k":stress_c,"stress_days_m":round(stress_d/1000,2),
 "stress_case_share_pct":round(100*stress_c/all_c,1),
 "stress_days_share_illness_pct":round(100*stress_d/ill,1),
 "stress_per_case":g(typ,latest,"per_case",**{"Type of illness":"Stress, depression or anxiety"}),
 "msd_cases_k":msd_c,"msd_days_m":round(msd_d/1000,2),
 "msd_case_share_pct":round(100*msd_c/all_c,1),
 "msd_days_share_illness_pct":round(100*msd_d/ill,1),
 "msd_per_case":g(typ,latest,"per_case",**{"Type of illness":"Musculoskeletal disorders"}),
 "stress_plus_msd_days_share_pct":round(100*(stress_d+msd_d)/ill,1),
 "stress_cases_2018_19_k":g(typ,"2018/19","cases_k",**{"Type of illness":"Stress, depression or anxiety"}),
 "stress_cases_change_vs_2018_19_pct":pct(stress_c,g(typ,"2018/19","cases_k",**{"Type of illness":"Stress, depression or anxiety"})),
 "all_cases_2018_19_k":g(typ,"2018/19","cases_k",Level="All"),
 "all_cases_change_vs_2018_19_pct":pct(all_c,g(typ,"2018/19","cases_k",Level="All")),
 "msd_cases_change_vs_2018_19_pct":pct(msd_c,g(typ,"2018/19","cases_k",**{"Type of illness":"Musculoskeletal disorders"})),
 "injury_per_case":g(inj,latest,"inj_per_case"),
 "illness_per_case":g(typ,latest,"per_case",Level="All"),
 "health_social_rate":g(ind,latest,"rate",Industry="Human health and social work activities"),
 "health_social_cases_k":g(ind,latest,"cases_k",Industry="Human health and social work activities"),
 "health_social_days_m":round(g(ind,latest,"days_k",Industry="Human health and social work activities")/1000,2),
 "health_social_per_worker":g(ind,latest,"per_worker",Industry="Human health and social work activities"),
 "all_industry_rate_current_job":g(ind,latest,"rate",Level="All"),
 "education_rate":g(ind,latest,"rate",Industry="Education"),
 "public_admin_rate":g(ind,latest,"rate",Industry="Public administration and defence; compulsory social security"),
}
(CLEAN/"kpis.json").write_text(json.dumps(kpis,indent=2))
print(json.dumps(kpis,indent=2))
