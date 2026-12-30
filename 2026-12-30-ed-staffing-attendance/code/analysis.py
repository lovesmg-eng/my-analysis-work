import pandas as pd, numpy as np, json, sqlite3, hashlib, pathlib
from scipy import stats
base=pathlib.Path.home()/"workspace/goals/linkedin-true-analysis-dashboards/files/2026-12-30-ed-staffing-attendance"
raw=base/"data/raw"; clean=base/"data/clean"; clean.mkdir(parents=True,exist_ok=True)
# Workforce Table 2 org level Sep 2026
wf=pd.read_excel(raw/"workforce-sep2026.xlsx",sheet_name="2",header=5)
wf=wf.rename(columns={wf.columns[6]:"org_name",wf.columns[7]:"org_code",wf.columns[8]:"all_fte",wf.columns[9]:"clinical_fte",wf.columns[10]:"doctors_fte",wf.columns[11]:"consultants_fte",wf.columns[21]:"nurses_fte",wf.columns[25]:"support_fte"})
wf=wf[["org_code","org_name","all_fte","clinical_fte","doctors_fte","consultants_fte","nurses_fte","support_fte"]]
wf=wf[wf.org_code.astype(str).str.len()==3].drop_duplicates("org_code")
# A&E Sep 2026
ae=pd.read_csv(raw/"ae-sep2026.csv")
ae=ae.rename(columns={"Org Code":"org_code","Org name":"ae_name","A&E attendances Type 1":"type1","Attendances over 4hrs Type 1":"over4_type1","Emergency admissions via A&E - Type 1":"adm_type1","Patients who have waited 4-12 hs from DTA to admission":"dta4_12","Patients who have waited 12+ hrs from DTA to admission":"dta12"})
ae=ae[["org_code","ae_name","type1","over4_type1","adm_type1","dta4_12","dta12"]]
# Beds Q2 clean from prior true analysis, raw workbook saved here
beds=pd.read_csv(pathlib.Path.home()/"workspace/goals/linkedin-true-analysis-dashboards/files/2026-12-30-medical/data/clean/acute_providers_q2_ranked.csv")
beds=beds[["org_code","occupancy_general_acute","free_general_acute","available_general_acute"]].rename(columns={"occupancy_general_acute":"bed_occ"})
df=ae.merge(wf,on="org_code",how="inner").merge(beds,on="org_code",how="left")
df=df[(df.type1>=5000)&(df.all_fte>500)].copy()
df["within4_pct"]=100*(1-df.over4_type1/df.type1)
df["adm_rate"]=100*df.adm_type1/df.type1
df["dta12_per1000adm"]=1000*df.dta12/df.adm_type1.replace(0,np.nan)
for c in ["all_fte","clinical_fte","doctors_fte","consultants_fte","nurses_fte"]:
    df[c+"_per1000"]=1000*df[c]/df.type1
df=df.sort_values("clinical_fte_per1000")
df.to_csv(clean/"trusts_sep2026.csv",index=False)
# SQL checks
con=sqlite3.connect(":memory:"); df.to_sql("t",con,index=False)
queries={
"sql_check_1_totals":"SELECT COUNT(*) trusts, SUM(type1) type1_attendances, SUM(all_fte) all_fte, SUM(clinical_fte) clinical_fte FROM t",
"sql_check_2_quartiles":"SELECT CASE WHEN clinical_fte_per1000 < (SELECT AVG(clinical_fte_per1000) FROM t) THEN 'below_mean_staffing' ELSE 'above_mean_staffing' END grp, COUNT(*) trusts, AVG(within4_pct) within4, AVG(bed_occ)*100 bed_occ FROM t GROUP BY grp"}
for k,q in queries.items(): pd.read_sql(q,con).to_csv(clean/f"{k}.csv",index=False)
def corr(x,y):
    d=df[[x,y]].dropna(); r,p=stats.pearsonr(d[x],d[y]); rho,ps=stats.spearmanr(d[x],d[y]); return {"n":len(d),"pearson_r":round(r,3),"p":float(p),"spearman":round(rho,3),"spearman_p":float(ps)}
def ols(y,xs):
    d=df[[y]+xs].dropna(); X=np.column_stack([np.ones(len(d))]+[d[x].values for x in xs]); beta=np.linalg.lstsq(X,d[y].values,rcond=None)[0]
    resid=d[y].values-X@beta; dof=len(d)-len(xs)-1; s2=(resid@resid)/dof; se=np.sqrt(np.diag(s2*np.linalg.inv(X.T@X)))
    r2=1-(resid@resid)/(((d[y]-d[y].mean())**2).sum())
    return {"n":len(d),"r2":round(float(r2),3),"coef":{x:round(float(b),4) for x,b in zip(xs,beta[1:])},"se":{x:round(float(s),4) for x,s in zip(xs,se[1:])},"t":{x:round(float(b/s),2) for x,b,s in zip(xs,beta[1:],se[1:])}}
df["staff_q"]=pd.qcut(df.clinical_fte_per1000,4,labels=["Q1 lowest","Q2","Q3","Q4 highest"])
q=df.groupby("staff_q",observed=True).agg(trusts=("org_code","count"),staff_per1000=("clinical_fte_per1000","median"),within4=("within4_pct","median"),bed_occ=("bed_occ",lambda s:100*s.median()),adm_rate=("adm_rate","median"),dta12=("dta12_per1000adm","median")).reset_index()
q.to_csv(clean/"staffing_quartiles.csv",index=False)
k={
"trusts":len(df),"type1_attendances":int(df.type1.sum()),
"clinical_per1000_median":round(df.clinical_fte_per1000.median(),2),
"clinical_per1000_iqr":[round(df.clinical_fte_per1000.quantile(.25),2),round(df.clinical_fte_per1000.quantile(.75),2)],
"clinical_per1000_range":[round(df.clinical_fte_per1000.min(),2),round(df.clinical_fte_per1000.max(),2)],
"within4_median":round(df.within4_pct.median(),1),
"corr_clinical_within4":corr("clinical_fte_per1000","within4_pct"),
"corr_doctors_within4":corr("doctors_fte_per1000","within4_pct"),
"corr_nurses_within4":corr("nurses_fte_per1000","within4_pct"),
"corr_bedocc_within4":corr("bed_occ","within4_pct"),
"corr_clinical_dta12":corr("clinical_fte_per1000","dta12_per1000adm"),
"ols_within4_staff_bed_adm":ols("within4_pct",["clinical_fte_per1000","bed_occ","adm_rate"]),
"ols_within4_bed_only":ols("within4_pct",["bed_occ"]),
"quartiles":q.round(2).to_dict("records"),
"top_staffed":df.nlargest(5,"clinical_fte_per1000")[["org_code","org_name","clinical_fte_per1000","within4_pct"]].round(2).to_dict("records"),
"bottom_staffed":df.nsmallest(5,"clinical_fte_per1000")[["org_code","org_name","clinical_fte_per1000","within4_pct"]].round(2).to_dict("records")}
# national ED doctors context Table 4
t4=pd.read_excel(raw/"workforce-sep2026.xlsx",sheet_name="4",header=4)
last=t4.columns[-1]
em=t4[(t4.iloc[:,2].astype(str).str.contains("Emergency",case=False))&(t4.iloc[:,0]=="FTE")]
k["emergency_medicine_rows"]=em.iloc[:,:5].assign(value=em[last].values).to_dict("records")
k["workforce_last_col"]=str(last)
json.dump(k,open(clean/"kpis.json","w"),indent=2,default=str)
print(json.dumps(k,indent=2,default=str))
