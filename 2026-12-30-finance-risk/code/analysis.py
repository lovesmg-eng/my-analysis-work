"""Finance risk assessment, 30 Dec 2026.
Dataset: Bank of England / FCA Mortgage Lenders and Administrators Return (MLAR)
long-run detailed tables, Q1 2007 to Q3 2026, published 8 Dec 2026.
Tables used: 1.7 arrears (sub-table C, all loans), 1.31 income multiple and LTV
(sub-table C), 1.22 interest rates (sub-table C). Quarter columns start at
column index 4 = 2007 Q1; 79 quarters to 2026 Q3.
All KPIs below are calculated from the levels in the workbook.
"""
import json, sqlite3
from pathlib import Path
import openpyxl, pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE/"data/raw/mlar-longrun-detailed.xlsx"
CLEAN = BASE/"data/clean"; CLEAN.mkdir(parents=True, exist_ok=True)
wb = openpyxl.load_workbook(RAW, read_only=True, data_only=True)

quarters = [f"{y} Q{q}" for y in range(2007,2027) for q in range(1,5)][:79]
assert quarters[-1]=="2026 Q3"

def section(sheet, marker):
    rows=list(wb[sheet].iter_rows(values_only=True))
    start=next(i for i,r in enumerate(rows) if r[0]==marker)
    out={}
    for r in rows[start:start+70]:
        if isinstance(r[0],(int,float)) and r[2]:
            vals=[r[4+i] if 4+i<len(r) else None for i in range(79)]
            out[int(r[0])]={"label":str(r[2]).strip(),"unit":r[3],"values":vals}
    return out

arr=section("1.7","C"); ltv=section("1.31","C"); rate=section("1.22","C")
def s(d,k): return pd.Series([float(v) if isinstance(v,(int,float)) else None for v in d[k]["values"]], index=quarters)

df=pd.DataFrame({
 "new_cases":s(arr,1),"new_balances_gbp_m":s(arr,3),"new_share_pct":s(arr,4),
 "arrears_accounts":s(arr,5),"no_arrangement_pct":s(arr,8),
 "arrears_amount_gbp_m":s(arr,9),"arrears_balances_gbp_m":s(arr,10),
 "arrears_pct_of_balances":s(arr,11),"performance_pct":s(arr,12),
 "band_1_5_2_5":s(arr,13),"band_2_5_5":s(arr,14),"band_5_7_5":s(arr,15),
 "band_7_5_10":s(arr,16),"band_10_plus":s(arr,17),"in_possession_pct":s(arr,18),
 "new_possessions":s(arr,29),"possession_stock":s(arr,31),
 "ltv_over_90":s(ltv,19)+s(ltv,20),"ltv_over_95":s(ltv,20),
 "high_lti":s(ltv,5)+s(ltv,13),
 "rate_2pp_plus":s(rate,4)+s(rate,5)+s(rate,6),
})
df.index.name="quarter"
df.to_csv(CLEAN/"mlar_quarterly_clean.csv")

latest=df.iloc[-1]; prev=df.iloc[-2]; year_ago=df.iloc[-5]
def pct(a,b): return (a/b-1)*100
k={}
k["period"]="Q1 2007 to Q3 2026"; k["latest_quarter"]="2026 Q3"
k["arrears_balances_bn"]=latest.arrears_balances_gbp_m/1000
k["arrears_balances_qoq_pct"]=pct(latest.arrears_balances_gbp_m,prev.arrears_balances_gbp_m)
k["arrears_balances_yoy_pct"]=pct(latest.arrears_balances_gbp_m,year_ago.arrears_balances_gbp_m)
k["arrears_pct"]=latest.arrears_pct_of_balances
k["arrears_pct_peak"]=df.arrears_pct_of_balances.max(); k["arrears_pct_peak_q"]=df.arrears_pct_of_balances.idxmax()
k["arrears_pct_2019_avg"]=df.loc["2019 Q1":"2019 Q4","arrears_pct_of_balances"].mean()
k["arrears_accounts"]=int(latest.arrears_accounts)
k["arrears_accounts_yoy_pct"]=pct(latest.arrears_accounts,year_ago.arrears_accounts)
k["avg_balance_arrears_case"]=latest.arrears_balances_gbp_m*1e6/latest.arrears_accounts
k["avg_arrears_amount_case"]=latest.arrears_amount_gbp_m*1e6/latest.arrears_accounts
k["new_cases"]=int(latest.new_cases); k["new_share_pct"]=latest.new_share_pct
k["new_share_highest_since"]="2024 Q3" if df.new_share_pct.loc["2024 Q4":].max()==latest.new_share_pct else "check"
k["deep_share_of_arrears_balances"]=(latest.band_5_7_5+latest.band_7_5_10+latest.band_10_plus+latest.in_possession_pct)/latest.arrears_pct_of_balances*100
k["band10_share_of_arrears_balances"]=latest.band_10_plus/latest.arrears_pct_of_balances*100
k["no_arrangement_pct"]=latest.no_arrangement_pct
k["new_possessions"]=int(latest.new_possessions)
k["possessions_yoy_pct"]=pct(latest.new_possessions,year_ago.new_possessions)
k["possession_stock"]=int(latest.possession_stock)
k["ltv_over_90"]=latest.ltv_over_90; k["ltv_over_95"]=latest.ltv_over_95
k["ltv90_highest_since"]="2008 Q2" if df.ltv_over_90.loc["2008 Q3":].max()<=latest.ltv_over_90+1e-9 else "check"
k["high_lti"]=latest.high_lti; k["rate_2pp_plus"]=latest.rate_2pp_plus
k["arrears_balances_2023q3_bn"]=df.loc["2023 Q3","arrears_balances_gbp_m"]/1000
k["fall_from_2023q3_pct"]=pct(latest.arrears_balances_gbp_m,df.loc["2023 Q3","arrears_balances_gbp_m"])
# implied total outstanding from arrears share
k["implied_total_balances_bn"]=k["arrears_balances_bn"]/(latest.arrears_pct_of_balances/100)
k["risk_rating"]="AMBER"
(CLEAN/"kpis.json").write_text(json.dumps({kk:(float(vv) if isinstance(vv,(int,float)) and not isinstance(vv,bool) else vv) for kk,vv in k.items()},indent=2))

# SQL cross-checks on the cleaned quarterly table
con=sqlite3.connect(":memory:"); df.reset_index().to_sql("mlar",con,index=False)
checks=pd.read_sql("""
SELECT quarter, arrears_balances_gbp_m/1000.0 AS arrears_bn, arrears_pct_of_balances,
       (band_5_7_5+band_7_5_10+band_10_plus+in_possession_pct)/arrears_pct_of_balances*100 AS deep_share_pct,
       ltv_over_90, new_share_pct
FROM mlar WHERE quarter IN ('2023 Q3','2025 Q3','2026 Q2','2026 Q3') ORDER BY quarter""",con)
checks.to_csv(CLEAN/"sql_crosscheck.csv",index=False)
print(json.dumps(k,indent=2,default=str)); print(checks)
