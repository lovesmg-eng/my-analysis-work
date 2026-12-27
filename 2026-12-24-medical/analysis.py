import pandas as pd, numpy as np, json, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

base=pathlib.Path(__file__).parent
raw=base/'data/AE_2425_ECDS_pla_output.csv'
df=pd.read_csv(raw,encoding='latin1',low_memory=False)
# Cleaning: trim labels, numeric values, drop exact duplicates
df['MEASURE_TYPE']=df['MEASURE_TYPE'].astype(str).str.strip()
df['MEASURE']=df['MEASURE'].astype(str).str.strip()
df['MEASURE_VALUE']=pd.to_numeric(df['MEASURE_VALUE'],errors='coerce')
before=len(df); df=df.drop_duplicates(); dupes=before-len(df)
missing=int(df['MEASURE_VALUE'].isna().sum())

nat=df[df.GEOGRAPHY_LEVEL=='National']
total=float(nat[(nat.MEASURE_TYPE=='Total')].MEASURE_VALUE.iloc[0])

def nat_series(t):
    g=nat[nat.MEASURE_TYPE==t].copy()
    g['share']=g.MEASURE_VALUE/g.MEASURE_VALUE.sum()*100
    return g

duration=nat_series('Duration in Department')
over4=float(duration[duration.MEASURE=='04:01 or above'].MEASURE_VALUE.iloc[0])
over4_rate=over4/total*100
# check duration sum reconciles
duration_sum=float(duration.MEASURE_VALUE.sum())

imd=nat_series('IMD Decile')
most=float(imd[imd.MEASURE=='Most deprived 10%'].MEASURE_VALUE.iloc[0])
least=float(imd[imd.MEASURE=='Least deprived 10%'].MEASURE_VALUE.iloc[0])
imd_ratio=most/least

hour=nat_series('Hour of Arrival').sort_values('MEASURE')
peak=hour.loc[hour.MEASURE_VALUE.idxmax()]
peak_window=float(hour[hour.MEASURE.isin(['08','09','10','11','12','13','14','15','16','17'])].MEASURE_VALUE.sum()/total*100)

acuity=nat_series('Acuity')
unknown_acuity=float(acuity[acuity.MEASURE=='Not Known'].share.iloc[0])
low_acuity=float(acuity[acuity.MEASURE.isin(['4 - Standard','5 - Non-urgent'])].MEASURE_VALUE.sum()/total*100)

# Provider waiting times + department mix
wait=df[(df.GEOGRAPHY_LEVEL=='Provider')&(df.MEASURE_TYPE=='Waiting Times')].pivot_table(
    index=['ORG_CODE','ORG_DESCRIPTION'],columns='MEASURE',values='MEASURE_VALUE',aggfunc='sum').reset_index()
dept=df[(df.GEOGRAPHY_LEVEL=='Provider')&(df.MEASURE_TYPE=='Department Type')].pivot_table(
    index=['ORG_CODE'],columns='MEASURE',values='MEASURE_VALUE',aggfunc='sum',fill_value=0).reset_index()
p=wait.merge(dept,on='ORG_CODE',how='left')
p['type1_share']=p['01 Major A&E Consultant Led']/p['Total Attendances']*100
# Senior filter: major A&E dominant and enough volume, reduces UTC/MIU distortion
major=p[(p['Total Attendances']>=50000)&(p['type1_share']>=50)].copy()
major['over4_rate']=major['More Than 4 Hours From Arrival To Departure']/major['Total Attendances']*100
major['over12_rate']=major['More Than 12 Hours From Arrival To Departure']/major['Total Attendances']*100
major['admission_rate']=major['Total Admissions']/major['Total Attendances']*100
corr_adm_over4=float(major[['admission_rate','over4_rate']].corr().iloc[0,1])
corr_vol_over4=float(major[['Total Attendances','over4_rate']].corr().iloc[0,1])
q=major['over4_rate'].quantile([.25,.5,.75])
top=major.nlargest(5,'over4_rate')[['ORG_DESCRIPTION','Total Attendances','over4_rate','over12_rate','admission_rate']]
bottom=major.nsmallest(5,'over4_rate')[['ORG_DESCRIPTION','Total Attendances','over4_rate','over12_rate','admission_rate']]
major.to_csv(base/'data/clean_major_providers.csv',index=False)
imd.to_csv(base/'data/clean_imd.csv',index=False); hour.to_csv(base/'data/clean_hour.csv',index=False)

k={
 'rows_raw':before,'duplicates_removed':dupes,'missing_values':missing,'total_attendances':total,
 'duration_sum':duration_sum,'over4':over4,'over4_rate':over4_rate,
 'imd_most':most,'imd_least':least,'imd_ratio':imd_ratio,
 'peak_hour':str(peak.MEASURE),'peak_hour_value':float(peak.MEASURE_VALUE),'peak_window_08_17_share':peak_window,
 'unknown_acuity_share':unknown_acuity,'low_acuity_share':low_acuity,
 'major_providers':len(major),'provider_over4_q1':float(q.iloc[0]),'provider_over4_median':float(q.iloc[1]),'provider_over4_q3':float(q.iloc[2]),
 'corr_admission_over4':corr_adm_over4,'corr_volume_over4':corr_vol_over4,
 'top5':top.to_dict('records'),'bottom5':bottom.to_dict('records')}
(base/'data/kpis.json').write_text(json.dumps(k,indent=2))
print(json.dumps(k,indent=2))

# Dashboard 1600x2000 portrait, dark teal/gold, different design
plt.rcParams['font.family']='DejaVu Sans'
fig=plt.figure(figsize=(16,20),dpi=100); fig.patch.set_facecolor('#06231f')
def txt(x,y,s,size=20,color='white',weight='normal',ha='left',va='top',wrap=False):
    fig.text(x,y,s,fontsize=size,color=color,weight=weight,ha=ha,va=va,linespacing=1.35)
txt(.05,.97,'A&E FLOW IN ENGLAND',38,'white','bold')
txt(.05,.945,'My analysis of the raw NHS ECDS provider file, 2024/25',20,'#bfe8dc')
txt(.05,.922,'Question: is long waiting about volume, admission pressure, or inequality?',19,'#ffd166','bold')
# KPI cards
cards=[(f"{total/1e6:.2f}m",'attendances\nin ECDS file'),(f"{over4_rate:.1f}%",'spent over\n4 hours'),(f"{imd_ratio:.2f}x",'most vs least\ndeprived attendances'),(f"{len(major)}",'major providers\nanalysed')]
for i,(v,l) in enumerate(cards):
    x=.05+i*.235
    ax=fig.add_axes([x,.835,.21,.065]); ax.axis('off'); ax.set_facecolor('#0b3b34')
    for s in ax.spines.values(): s.set_visible(False)
    ax.text(.5,.68,v,ha='center',va='center',fontsize=27,color='#ffd166',weight='bold',transform=ax.transAxes)
    ax.text(.5,.28,l,ha='center',va='center',fontsize=13,color='white',transform=ax.transAxes)
# IMD chart
ax=fig.add_axes([.07,.62,.40,.17]); ax.set_facecolor('#0b3b34')
order=['Least deprived 10%','Less deprived 10-20%','Less deprived 20-30%','Less deprived 30-40%','Less deprived 40-50%','More deprived 40-50%','More deprived 30-40%','More deprived 20-30%','More deprived 10-20%','Most deprived 10%']
g=imd.set_index('MEASURE').loc[order]
ax.barh(range(len(g)),g.MEASURE_VALUE/1e6,color=['#2ec4b6']*5+['#ffd166']*5)
ax.set_yticks(range(len(g))); ax.set_yticklabels(['Least','10-20','20-30','30-40','40-50','40-50','30-40','20-30','10-20','Most'],color='white',fontsize=11)
ax.set_xlabel('Attendances (millions)',color='white'); ax.set_title('Deprivation gradient',color='white',fontsize=18,weight='bold',loc='left')
ax.tick_params(colors='white'); [s.set_color('#2ec4b6') for s in ax.spines.values()]
# Hour chart
ax=fig.add_axes([.56,.62,.39,.17]); ax.set_facecolor('#0b3b34')
ax.plot(hour.MEASURE,hour.MEASURE_VALUE/1e6,color='#ffd166',lw=3,marker='o',ms=3)
ax.fill_between(range(len(hour)),hour.MEASURE_VALUE/1e6,color='#2ec4b6',alpha=.35)
ax.set_xticks(range(0,24,3)); ax.set_xticklabels([f'{i:02d}' for i in range(0,24,3)],color='white')
ax.set_ylabel('Millions',color='white'); ax.set_title(f"Peak arrival {k['peak_hour']}:00",color='white',fontsize=18,weight='bold',loc='left')
ax.tick_params(colors='white'); [s.set_color('#2ec4b6') for s in ax.spines.values()]
# Scatter admission vs over4
ax=fig.add_axes([.07,.38,.40,.17]); ax.set_facecolor('#0b3b34')
ax.scatter(major.admission_rate,major.over4_rate,s=np.sqrt(major['Total Attendances'])/8,color='#ffd166',alpha=.75,edgecolors='white',linewidths=.4)
ax.set_xlabel('Admission rate %',color='white'); ax.set_ylabel('Over 4 hours %',color='white')
ax.set_title(f"Admission pressure vs waiting  r={corr_adm_over4:.2f}",color='white',fontsize=17,weight='bold',loc='left')
ax.tick_params(colors='white'); [s.set_color('#2ec4b6') for s in ax.spines.values()]
# Provider spread
ax=fig.add_axes([.56,.38,.39,.17]); ax.set_facecolor('#0b3b34')
ax.hist(major.over4_rate,bins=18,color='#2ec4b6',edgecolor='#06231f')
ax.axvline(q.iloc[1],color='#ffd166',lw=3,label=f"Median {q.iloc[1]:.1f}%")
ax.set_xlabel('Provider over 4 hours %',color='white'); ax.set_ylabel('Providers',color='white')
ax.set_title('Provider variation is wide',color='white',fontsize=18,weight='bold',loc='left')
ax.legend(facecolor='#0b3b34',labelcolor='white',frameon=False); ax.tick_params(colors='white'); [s.set_color('#2ec4b6') for s in ax.spines.values()]

txt(.05,.335,'What I found',24,'#ffd166','bold')
findings=(f"1. {over4_rate:.1f}% spent over 4 hours. Provider median {q.iloc[1]:.1f}%, IQR {q.iloc[0]:.1f} to {q.iloc[2]:.1f}%.\n"
f"2. Admission rate correlates with over 4 hours (r={corr_adm_over4:.2f}); volume alone is weaker (r={corr_vol_over4:.2f}).\n"
f"3. Most deprived decile had {imd_ratio:.2f}x attendances of least deprived. Counts, not population rates.\n"
f"4. {peak_window:.1f}% arrived 08:00 to 17:59. Staffing and discharge must match daytime surge.\n"
f"5. Acuity missing for {unknown_acuity:.1f}%, so acuity conclusions need caution.")
txt(.05,.312,findings,18,'white')
txt(.05,.155,'Method in brief',22,'#ffd166','bold')
txt(.05,.135,f"Downloaded NHS Digital ECDS Provider Level Analysis CSV 2024/25. {before:,} rows, latin1 encoding,\ntrimmed labels, numeric conversion, {dupes} duplicates removed. Major provider filter: at least 50,000\nattendances and at least 50% Type 1. KPIs calculated in Python, code and clean data saved.",16,'#d9f3ec')
txt(.05,.055,'Limitations: ECDS coverage differs from MSitAE. Provider mix and recording vary. Correlation is not causation.\nSource: NHS England Digital, Hospital Accident & Emergency Activity 2024-25, ECDS Provider Level Analysis.',14,'#bfe8dc')
plt.savefig(base/'dashboard.png',facecolor=fig.get_facecolor(),bbox_inches='tight')
print('dashboard saved')
