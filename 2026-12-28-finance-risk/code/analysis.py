"""Company insolvency risk assessment, England and Wales, to November 2026.

Dataset source: Insolvency Service, Company Insolvency Statistics November 2026
(published 18 December 2026), long-run monthly CSV (January 2000 to November 2026)
and Excel data tables Table 1a/1c. Downloaded from GOV.UK.
All KPIs below are calculated from the downloaded series.
"""
import glob, json, sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW, CLEAN = BASE / "data/raw", BASE / "data/clean"
CLEAN.mkdir(parents=True, exist_ok=True)

lr = pd.read_csv(glob.glob(str(RAW / "Long-Run*.csv"))[0], na_values=["[x]", "[z]"])
lr["date"] = pd.to_datetime(lr["period"])
cols = ["date","period","year","month","total_ew_sa","compliq_ew_sa","cvl_ew_sa",
        "admin_ew_sa","total_ew_nsa","cva_ew_nsa","tot_rate_ew","compliq_rate_ew","cvl_rate_ew"]
monthly = lr[cols].copy()
monthly.to_csv(CLEAN / "monthly_england_wales_clean.csv", index=False)

# Sector table (Table 1c, SIC sections, not seasonally adjusted)
xl = glob.glob(str(RAW / "*.xlsx"))[0]
t1c = pd.read_excel(xl, sheet_name="Table_1c", header=7)
months = [c for c in t1c.columns if isinstance(c, str) and len(c) > 4 and c[-4:].isdigit()]
last12, prior12 = months[-12:], months[-24:-12]   # Dec 2025-Nov 2026 vs Dec 2024-Nov 2025
sec = t1c[(t1c.Section.astype(str).str.len() == 1) & t1c.Division.isna() & t1c.Group.isna()].copy()
sec["insolvencies_12m_to_nov_2026"] = sec[last12].apply(pd.to_numeric, errors="coerce").sum(axis=1)
sec["insolvencies_prior_12m"] = sec[prior12].apply(pd.to_numeric, errors="coerce").sum(axis=1)
sec["change"] = sec.insolvencies_12m_to_nov_2026 - sec.insolvencies_prior_12m
sec["change_pct"] = sec.change / sec.prior12 if False else sec.change / sec.insolvencies_prior_12m * 100
total12 = sec.insolvencies_12m_to_nov_2026.sum()
sec["share_pct"] = sec.insolvencies_12m_to_nov_2026 / total12 * 100
sector = sec[["Section","Description","insolvencies_12m_to_nov_2026","insolvencies_prior_12m",
              "change","change_pct","share_pct"]].sort_values("insolvencies_12m_to_nov_2026", ascending=False)
sector.to_csv(CLEAN / "sector_12m_clean.csv", index=False)

def s12(c, back=0):  # 12-month sum ending `back` months before latest
    end = len(monthly) - back
    return float(monthly[c].iloc[end-12:end].sum())

nov, oct_, nov25 = monthly.iloc[-1], monthly.iloc[-2], monthly.iloc[-13]
k = {
 "nov_2026_sa": int(nov.total_ew_sa), "oct_2026_sa": int(oct_.total_ew_sa),
 "nov_mom_pct": (nov.total_ew_sa/oct_.total_ew_sa-1)*100,
 "nov_yoy_pct": (nov.total_ew_sa/nov25.total_ew_sa-1)*100,
 "rate_12m_per_10k": float(nov.tot_rate_ew), "one_in": round(10000/nov.tot_rate_ew),
 "rate_nov_2025": float(nov25.tot_rate_ew),
 "rate_peak_recent": float(monthly[monthly.year>=2022].tot_rate_ew.max()),
 "rate_peak_period": str(monthly.loc[monthly[monthly.year>=2022].tot_rate_ew.idxmax(), "period"]),
 "rate_2016_19_avg": float(monthly[(monthly.year>=2016)&(monthly.year<=2019)].tot_rate_ew.mean()),
 "total_12m_nsa": int(total12), "total_prior_12m_nsa": int(sec.insolvencies_prior_12m.sum()),
 "total_12m_change_pct": (total12/sec.insolvencies_prior_12m.sum()-1)*100,
 "cvl_share_nov_pct": nov.cvl_ew_sa/nov.total_ew_sa*100,
 "compulsory_share_nov_pct": nov.compliq_ew_sa/nov.total_ew_sa*100,
 "admin_share_nov_pct": nov.admin_ew_sa/nov.total_ew_sa*100,
 "cva_nov": int(nov.cva_ew_nsa),
 "liquidation_share_nov_pct": (nov.cvl_ew_sa+nov.compliq_ew_sa)/nov.total_ew_sa*100,
 "admin_12m_sa": s12("admin_ew_sa"), "admin_prior_12m_sa": s12("admin_ew_sa",12),
 "admin_12m_change_pct": (s12("admin_ew_sa")/s12("admin_ew_sa",12)-1)*100,
 "cvl_12m_change_pct": (s12("cvl_ew_sa")/s12("cvl_ew_sa",12)-1)*100,
 "compulsory_12m_change_pct": (s12("compliq_ew_sa")/s12("compliq_ew_sa",12)-1)*100,
 "avg_3m_sep_nov": float(monthly.total_ew_sa.tail(3).mean()),
 "avg_3m_prior": float(monthly.total_ew_sa.iloc[-6:-3].mean()),
 "avg_3m_same_2025": float(monthly.total_ew_sa.iloc[-15:-12].mean()),
 "top3_share_pct": float(sector.head(3).share_pct.sum()),
 "top5_share_pct": float(sector.head(5).share_pct.sum()),
 "sectors": sector.head(8).to_dict("records"),
 "real_estate": sector[sector.Section=="L"].iloc[0].to_dict(),
}
k["rate_vs_prepandemic_pct"] = (k["rate_12m_per_10k"]/k["rate_2016_19_avg"]-1)*100
(CLEAN / "kpis.json").write_text(json.dumps(k, indent=2, default=float))
print(json.dumps({x:y for x,y in k.items() if x not in ("sectors","real_estate")}, indent=2, default=float))
print(sector.head(8).to_string(index=False))

# SQL checks on the cleaned tables
con = sqlite3.connect(":memory:")
monthly.to_sql("monthly", con, index=False); sector.to_sql("sector", con, index=False)
queries = {
 "sql_latest_month.csv": "SELECT period,total_ew_sa,compliq_ew_sa,cvl_ew_sa,admin_ew_sa,tot_rate_ew FROM monthly ORDER BY date DESC LIMIT 1",
 "sql_12m_procedures.csv": """SELECT SUM(total_ew_sa) total_sa, SUM(compliq_ew_sa) compulsory,
   SUM(cvl_ew_sa) cvl, SUM(admin_ew_sa) administrations FROM (SELECT * FROM monthly ORDER BY date DESC LIMIT 12)""",
 "sql_sector_risk.csv": """SELECT Section,Description,insolvencies_12m_to_nov_2026,change_pct,share_pct
   FROM sector ORDER BY insolvencies_12m_to_nov_2026 DESC LIMIT 8""",
}
for name, q in queries.items():
    pd.read_sql(q, con).to_csv(CLEAN / name, index=False)
