import pandas as pd, numpy as np, json, pathlib, re, sqlite3
base=pathlib.Path.home()/"workspace/user/files"
out=pathlib.Path.home()/"workspace/goals/linkedin-true-analysis-dashboards/files/2026-12-27-futureland"
files={
 "school":base/"BD14CB4C-E615-46FC-BDEA-27C708C95D6A-Admin_Data_school_census_futureland.csv",
 "survey":base/"8DC43B95-A289-4613-B043-DC443FA59B23-Admin_data_survey_futureland.csv",
 "tax":base/"CE4A79A2-2617-44A4-A1DF-F8657F2CDA25-Admin_data_tax_futureland.csv",
 "gp":base/"8E1EFD5C-2395-4AB7-97D9-A9747BDCFBD9-Admin_Data_gp_futureland.csv"}
dfs={k:pd.read_csv(v,dtype=str,keep_default_na=False) for k,v in files.items()}
def norm(s): return s.astype(str).str.strip().str.lower().str.replace(r'[^a-z0-9]','',regex=True)
def key(df,fn):
 return norm(df[fn])+"|"+norm(df['Surname'])+"|"+pd.to_datetime(df['Date_of_Birth'] if 'Date_of_Birth' in df else df['DateOfBirth'],errors='coerce',dayfirst=True).dt.strftime('%Y-%m-%d').fillna('')+"|"+norm(df['Sex'])
keys={k:key(d,'Forename' if k=='tax' else 'First_Name') for k,d in dfs.items()}
kpis={}
for k,d in dfs.items():
 kpis[k]={'rows':len(d),'columns':len(d.columns),'unique_person_keys':int(keys[k].nunique()),'duplicate_keys':int(len(d)-keys[k].nunique()),'missing_cells_pct':round(float((d.astype(str).apply(lambda c:c.str.strip().eq(''))).mean().mean()*100),2)}
# dates
for k,col in [('school','Reference_day'),('survey','Reference_Date'),('tax','Reference_Date'),('gp','Last_Interaction_Date')]:
 dt=pd.to_datetime(dfs[k][col],errors='coerce',dayfirst=True); kpis[k]['date_min']=str(dt.min().date()) if dt.notna().any() else None; kpis[k]['date_max']=str(dt.max().date()) if dt.notna().any() else None; kpis[k]['invalid_dates']=int(dt.isna().sum()); kpis[k]['future_after_2026']=int((dt>'2026-12-31').sum())
# linkage matrix
link=[]
names=list(dfs)
for i,a in enumerate(names):
 for b in names[i+1:]:
  inter=len(set(keys[a])&set(keys[b])); link.append({'pair':f'{a}-{b}','matched_keys':inter,'pct_of_smaller':round(inter/min(keys[a].nunique(),keys[b].nunique())*100,1)})
allkeys=set().union(*[set(v) for v in keys.values()])
inall=set(keys['school'])&set(keys['survey'])&set(keys['tax'])&set(keys['gp'])
# survey aggregates
s=dfs['survey'].copy(); s['income']=pd.to_numeric(s['Annual_Income_GBP'].str.replace(',',''),errors='coerce')
emp=s['Employment_Status'].value_counts(); sex=s['Sex'].value_counts()
# tax
t=dfs['tax'].copy(); t['taxpaid']=pd.to_numeric(t['Paid_tax_GBP'].str.replace(',',''),errors='coerce')
# GP NHS uniqueness (aggregate only)
gp=dfs['gp']; sc=dfs['school']
kpis['linkage']=link; kpis['unique_people_all']=len(allkeys); kpis['in_all_four']=len(inall)
kpis['survey_income']={'recorded':int(s.income.notna().sum()),'missing':int(s.income.isna().sum()),'median':float(s.income.median()),'mean':round(float(s.income.mean()),0),'p90':float(s.income.quantile(.9))}
kpis['survey_employment_top']={str(k):int(v) for k,v in emp.head(5).items()}
kpis['survey_sex']={str(k):int(v) for k,v in sex.items()}
kpis['tax_paid']={'recorded':int(t.taxpaid.notna().sum()),'median':float(t.taxpaid.median()),'mean':round(float(t.taxpaid.mean()),0),'total_m':round(float(t.taxpaid.sum()/1e6),2),'zero_or_negative':int((t.taxpaid<=0).sum())}
kpis['nhs']={'gp_unique':int(gp.NHS_Number.nunique()),'school_unique':int(sc.NHS_Number.nunique()),'shared_nhs':int(len(set(gp.NHS_Number)&set(sc.NHS_Number)))}
# SQL crosscheck linkage counts using hashed keys only in memory
con=sqlite3.connect(':memory:')
for k in names: pd.DataFrame({'k':[hash(x) for x in keys[k].unique()]}).to_sql(k,con,index=False)
sql={}
for a,b in [('survey','gp'),('school','gp'),('survey','tax')]:
 sql[f'{a}-{b}']=con.execute(f"SELECT COUNT(*) FROM {a} JOIN {b} ON {a}.k={b}.k").fetchone()[0]
kpis['sql_crosscheck']=sql
(out/'data/clean/kpis.json').write_text(json.dumps(kpis,indent=2))
pd.DataFrame(link).to_csv(out/'data/clean/linkage_summary.csv',index=False)
pd.DataFrame([{'dataset':k,**{x:y for x,y in v.items() if not isinstance(y,(dict,list))}} for k,v in kpis.items() if isinstance(v,dict) and 'rows' in v]).to_csv(out/'data/clean/dataset_summary.csv',index=False)
print(json.dumps(kpis,indent=2))
