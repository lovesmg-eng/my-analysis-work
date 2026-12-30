import pandas as pd, json, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
base=pathlib.Path.home()/"workspace/goals/linkedin-true-analysis-dashboards/files/2026-12-30-ed-staffing-attendance"
d=pd.read_csv(base/"data/clean/trusts_sep2026.csv"); q=pd.read_csv(base/"data/clean/staffing_quartiles.csv"); k=json.load(open(base/"data/clean/kpis.json"))
fig=plt.figure(figsize=(16,9),dpi=160); fig.patch.set_facecolor('#071f1a')
gs=fig.add_gridspec(2,3,height_ratios=[1,1.15],hspace=.55,wspace=.35)
fig.text(.04,.94,'More staff per attendance does not mean faster A&E flow',color='white',fontsize=27,weight='bold')
fig.text(.04,.905,'115 acute trusts  |  September 2026 Type 1 attendances  |  trust clinical FTE per 1,000 attendances',color='#d9c27a',fontsize=13)
cards=[('371','median clinical FTE\nper 1,000 attendances'),('298 to 443','middle half range\n183 to 1,216 full range'),('-0.36','Spearman staffing\nvs within 4 hours'),('53.6% vs 63.6%','within 4h, highest vs\nlowest staffing quartile')]
for i,(v,l) in enumerate(cards):
 ax=fig.add_axes([.04+i*.235,.72,.21,.13]); ax.axis('off'); ax.set_facecolor('#0d332a')
 for s in ax.spines.values(): s.set_visible(False)
 ax.text(.05,.68,v,color='#f2c94c',fontsize=24,weight='bold',transform=ax.transAxes)
 ax.text(.05,.12,l,color='white',fontsize=11,transform=ax.transAxes)
ax=fig.add_axes([.05,.18,.52,.42]); ax.set_facecolor('#0d332a')
ax.scatter(d.clinical_fte_per1000,d.within4_pct,s=28,color='#57c785',edgecolor='white',linewidth=.4)
ax.set_xlim(150,850); ax.set_xlabel('Clinical FTE per 1,000 Type 1 attendances (Sep)',color='white'); ax.set_ylabel('Within 4 hours %',color='white')
ax.set_title('Each dot is one trust. Higher overall staffing, lower 4 hour performance.',color='white',fontsize=13,loc='left')
ax.tick_params(colors='white'); [s.set_color('#557') for s in ax.spines.values()]; ax.grid(alpha=.2)
ax=fig.add_axes([.64,.18,.31,.42]); ax.set_facecolor('#0d332a')
ax.bar(q.staff_q,q.within4,color=['#57c785','#9fd356','#f2c94c','#e76f51'])
for i,v in enumerate(q.within4): ax.text(i,v+1,f'{v:.1f}%',ha='center',color='white',weight='bold')
ax.set_ylim(0,75); ax.set_ylabel('Median within 4 hours %',color='white'); ax.set_title('By staffing quartile',color='white',fontsize=13,loc='left')
ax.tick_params(colors='white',labelsize=9); [s.set_color('#557') for s in ax.spines.values()]; ax.grid(axis='y',alpha=.2)
fig.text(.04,.115,'But highest staffing quartile had fewer 12 hour decision to admit waits: 77 vs 128 per 1,000 admissions. Bed occupancy alone explained almost none of 4 hour variation (R² 0.4%).',color='white',fontsize=12)
fig.text(.04,.075,'Interpretation: overall trust staffing likely marks tertiary complexity and admission case mix. It is not ED rostered staffing. No national roster collection, so hour by hour grade mix remains untested.',color='#d9e6df',fontsize=11)
fig.text(.04,.035,'Dataset source: NHS Workforce Statistics Sep 2026; NHS England A&E Sep 2026; KH03 beds Q2 2026/27',color='#a9bdb4',fontsize=10)
fig.text(.04,.012,'Analysis by Emmanuel Chukwukereuba',color='white',fontsize=11,weight='bold')
fig.text(.96,.012,'CLE',color='#f2c94c',fontsize=13,weight='bold',ha='right')
plt.savefig(base/'dashboard.png',facecolor=fig.get_facecolor(),bbox_inches='tight')
print(base/'dashboard.png')
