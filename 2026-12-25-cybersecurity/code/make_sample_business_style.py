from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io, os
base=os.path.expanduser('~/workspace/goals/linkedin-true-analysis-dashboards/files/2026-12-25-cybersecurity')
W,H=1920,1220
bg=(216,208,213); panel=(205,197,203); card=(198,190,196); white=(245,242,244); ink=(20,20,25); blue='#1687e8'
img=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(img)
def F(s,b=False):
 p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 return ImageFont.truetype(p,s)
def txt(x,y,s,size=22,b=False,anchor='la',color=ink):
 d.text((x,y),s,font=F(size,b),fill=color,anchor=anchor)
def box(x,y,w,h,fill=panel,outline=white,width=3):
 d.rectangle([x,y,x+w,y+h],fill=fill,outline=outline,width=width)
# title
txt(W//2,18,'CYBERSECURITY PERFORMANCE DASHBOARD.',42,True,'ma')
txt(W//2,72,'Known Exploited Vulnerabilities | Vendor | Deadline | Weakness Insights.',29,True,'ma')
# KPI
kpis=[('383','Additions 2026'),('+57%','Like-for-like Growth'),('3 days','Median Deadline'),('60.6%','Due Within 3 Days'),('137','Vendors in 2026'),('1,867','Catalogue Total'),('19.6%','Ransomware Known')]
x=14; w=262
for v,l in kpis:
 box(x,122,w,112,white,white,2); box(x+12,134,w-24,88,card,card,1)
 txt(x+w//2,146,v,38,True,'ma'); txt(x+w//2,194,l,19,False,'ma'); x+=w+9
# chart helper
def chart(fig):
 buf=io.BytesIO(); fig.savefig(buf,format='png',dpi=150,facecolor='#cdc5cb',bbox_inches='tight',pad_inches=.08); plt.close(fig); buf.seek(0); return Image.open(buf).convert('RGB')
def paste(im,x,y,w,h):
 im=im.resize((w,h)); img.paste(im,(x,y))
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#777','axes.labelcolor':'#222','xtick.color':'#222','ytick.color':'#222'})
# row1 panels
panels=[(8,246,500,300),(516,246,560,300),(1084,246,828,300),(8,554,500,300),(516,554,560,300),(1084,554,500,300),(1592,554,320,300)]
for p in panels: box(*p)
# line
fig,ax=plt.subplots(figsize=(4.8,2.7)); years=[2021,2022,2023,2024,2025,2026]; vals=[311,555,187,186,245,383]
ax.plot(years,vals,color=blue,lw=3,marker='o'); ax.set_title('Additions by Year',loc='left',fontsize=13); ax.set_ylabel('Additions'); ax.set_xticks(years); ax.spines[['top','right']].set_visible(False); ax.set_facecolor('#cdc5cb'); fig.patch.set_facecolor('#cdc5cb')
paste(chart(fig),16,254,484,284)
# vendor horiz
vendors=['Fortinet','Google','Apple','Mitel','Cisco','Microsoft']; vv=[11,11,13,13,24,46]
fig,ax=plt.subplots(figsize=(5.4,2.7)); ax.barh(vendors,vv,color=blue); ax.set_title('Top Vendors 2026',loc='left',fontsize=13); ax.set_xlabel('Additions'); ax.spines[['top','right']].set_visible(False); ax.set_facecolor('#cdc5cb'); fig.patch.set_facecolor('#cdc5cb')
for i,v in enumerate(vv): ax.text(v+1,i,str(v),va='center')
ax.set_xlim(0,54)
paste(chart(fig),524,254,544,284)
# median vertical
fig,ax=plt.subplots(figsize=(7.8,2.7)); med=[181,21,21,21,21,3]
ax.bar([str(y) for y in years],med,color=blue); ax.set_title('Median Remediation Deadline by Year (days)',loc='left',fontsize=13); ax.set_ylabel('Days'); ax.spines[['top','right']].set_visible(False); ax.set_facecolor('#cdc5cb'); fig.patch.set_facecolor('#cdc5cb')
for i,v in enumerate(med): ax.text(i,v+4,str(v),ha='center')
ax.set_ylim(0,205)
paste(chart(fig),1092,254,812,284)
# CWE horiz
cwe=['CWE-918','CWE-89','CWE-22','CWE-502','CWE-94','CWE-287','CWE-78']; cv=[12,13,14,14,16,17,20]
fig,ax=plt.subplots(figsize=(4.8,2.7)); ax.barh(cwe,cv,color=blue); ax.set_title('Top Weakness Types 2026',loc='left',fontsize=13); ax.set_xlabel('Mentions'); ax.spines[['top','right']].set_visible(False); ax.set_facecolor('#cdc5cb'); fig.patch.set_facecolor('#cdc5cb')
paste(chart(fig),16,562,484,284)
# donut deadline
fig,ax=plt.subplots(figsize=(5.4,2.7)); vals2=[232,106,44,1]; labels=['≤3 days 232','8–14 days 106','15–21 days 44','4–7 days 1']
ax.pie(vals2,colors=['#1687e8','#7b2d8b','#e86a92','#f28c28'],startangle=90,wedgeprops=dict(width=.42,edgecolor='#cdc5cb')); ax.set_title('2026 Deadline Bands',loc='left',fontsize=13); ax.legend(labels,loc='center left',bbox_to_anchor=(.92,.5),frameon=False,fontsize=9); fig.patch.set_facecolor('#cdc5cb')
paste(chart(fig),524,562,544,284)
# donut ransomware 2026
fig,ax=plt.subplots(figsize=(4.8,2.7)); ax.pie([353,30],colors=['#1687e8','#7b2d8b'],startangle=90,wedgeprops=dict(width=.42,edgecolor='#cdc5cb')); ax.set_title('Ransomware Use 2026',loc='left',fontsize=13); ax.legend(['Unknown 353','Known 30'],loc='center left',bbox_to_anchor=(.9,.5),frameon=False,fontsize=9); fig.patch.set_facecolor('#cdc5cb')
paste(chart(fig),1092,562,484,284)
# concentration panel instead map
txt(1608,570,'Vendor Concentration',21,True)
txt(1608,612,'Top 5 share 2026',19); txt(1608,640,'27.9%',42,True)
txt(1608,700,'Top 5 share all years',19); txt(1608,728,'40.9%',42,True)
txt(1608,792,'Risk is spreading\nacross more vendors.',19)
# bottom table insights filters
box(8,862,620,300,white,white,2)
txt(20,872,'Vendor',20,True); txt(300,872,'Additions 2026',20,True); txt(500,872,'Share',20,True)
rows=[('Microsoft',46,'12.0%'),('Cisco',24,'6.3%'),('Mitel',13,'3.4%'),('Apple',13,'3.4%'),('Fortinet',11,'2.9%'),('Google',11,'2.9%')]
y=908
for r in rows:
 txt(20,y,r[0],20); txt(360,y,str(r[1]),20,False,'ra'); txt(580,y,r[2],20,False,'ra'); y+=36
d.line([16,y+2,612,y+2],fill=ink,width=2); txt(20,y+10,'Total 2026',20,True); txt(360,y+10,'383',20,True,'ra'); txt(580,y+10,'100%',20,True,'ra')
box(636,862,330,300)
txt(650,872,'Key Insights:',20,True)
insights='383 additions in 2026,\nup 57% like for like.\nMedian deadline fell\nfrom 21 to 3 days.\n60.6% due within\n3 days. Build the\n72 hour patch path.'
txt(650,908,insights,21)
# filters
filters=[('Year',['2023','2024','2025','2026']),('Vendor',['Microsoft','Cisco','Apple','Fortinet']),('Weakness',['CWE-78','CWE-287','CWE-94','CWE-502']),('Deadline',['≤3 days','8–14 days','15–21 days','Known ransomware'])]
x=974
for title,items in filters:
 w=228 if title!='Deadline' else 244
 box(x,862,w,300)
 txt(x+14,872,title,21,True)
 yy=916
 for it in items:
  d.rectangle([x+14,yy+3,x+34,yy+23],outline=ink,width=2)
  txt(x+44,yy,it,18)
  yy+=48
 x+=w+8
# footer
txt(16,1178,'Source: CISA KEV catalogue v2026.12.23, additions to 23 Dec 2026. Analysis by Emmanuel Chukwukereuba',20,True)
txt(1904,1178,'CLE',24,True,'ra')
out=os.path.join(base,'dashboard-sample-business-style.png'); img.save(out); print(out)
