import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
out="/home/hatch/workspace/goals/linkedin-true-analysis-dashboards/files/2026-12-27-futureland/dashboard.png"
fig=plt.figure(figsize=(16,20),dpi=100); fig.patch.set_facecolor('#071a2c')
ax=fig.add_axes([0,0,1,1]); ax.axis('off'); ax.set_xlim(0,1600); ax.set_ylim(0,2000)
def box(x,y,w,h,c='#0e2f4d'):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=18,rounding_size=24',fc=c,ec='#1e5a86',lw=2))
def txt(x,y,s,size=30,c='white',weight='normal',ha='left'):
 ax.text(x,y,s,fontsize=size,color=c,weight=weight,ha=ha,va='top',wrap=True)
txt(70,1930,'Futureland linked data',54,weight='bold')
txt(70,1865,'Four datasets. One population. How well do they join?',32,'#ffd166')
txt(70,1815,'Dataset source: Futureland school census, survey, tax and GP files supplied for analysis',24,'#bcd7ea')
cards=[('10,903','records\nanalysed'),('7,626','unique people\nby exact key'),('2','people in all\nfour datasets'),('41.5%','survey matched\nto GP')]
for i,(v,l) in enumerate(cards):
 x=70+i*375; box(x,1560,340,190); txt(x+25,1725,v,46,'#ffd166','bold'); txt(x+25,1655,l,24)
box(70,1120,1460,390)
txt(105,1475,'Linkage rate, share of smaller dataset',34,weight='bold')
pairs=[('School to GP',78.0),('Tax to GP',64.5),('Survey to Tax',42.6),('Survey to GP',41.5),('School to Survey',13.7),('School to Tax',1.6)]
for i,(l,v) in enumerate(pairs):
 y=1400-i*48; txt(105,y,l,24); ax.add_patch(plt.Rectangle((430,y-28),v*8,26,color='#2ec4b6')); txt(455+v*8,y,f'{v}%',24,'#ffd166','bold')
box(70,760,700,320); txt(105,1045,'Survey and tax',34,weight='bold')
txt(105,985,'Median income £34,600\nIncome recorded 668 of 1,000\nFull-time employed 506\nMedian tax paid £4,286\nTotal tax paid £16.02m',27)
box(830,760,700,320,'#3a2410'); txt(865,1045,'Data quality warnings',34,'#ffd166','bold')
txt(865,985,'Reference dates in 2125 to 2130\nGP duplicate person keys: 4\nSchool NHS numbers: 899 unique\nfrom 900 records\nExact matching misses variants',27)
box(70,360,1460,350); txt(105,675,'What this means',34,weight='bold')
txt(105,610,'GP is the strongest bridge, school to tax is almost disconnected.\nOnly 2 people appear in all four sources, so a single linked\npopulation view would be built on partial, biased coverage.\nFix identifiers and reference dates before policy use.',29)
txt(70,300,'Method: exact name, date of birth and sex key used internally. Aggregate results only.\nLimitations: synthetic or future dated reference fields, missing income, exact matching.',23,'#bcd7ea')
txt(70,150,'Analysis by Emmanuel Chukwukereuba',26,'#ffffff','bold'); txt(1530,150,'CLE',30,'#ffd166','bold','right')
plt.savefig(out,facecolor=fig.get_facecolor()); print(out)
