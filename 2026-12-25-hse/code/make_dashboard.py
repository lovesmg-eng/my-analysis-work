import json, pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT=Path(__file__).resolve().parent.parent
k=json.loads((ROOT/"data/clean/kpis.json").read_text())
trend=pd.read_csv(ROOT/"data/clean/sql_trend.csv")
types=pd.read_csv(ROOT/"data/clean/sql_type_shares_2025_26.csv").dropna(subset=["days_k"]).head(5)
ind=pd.read_csv(ROOT/"data/clean/sql_industry_2025_26.csv").head(6)

BG,INK,TEAL,BURG,GOLD,MUT="#FBF6EC","#1F2A2E","#0E6B6B","#8C2F39","#C99700","#5B6B6F"
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":INK,"axes.edgecolor":"#D8CDB8",
 "axes.labelcolor":INK,"xtick.color":MUT,"ytick.color":MUT})
fig=plt.figure(figsize=(16,11),dpi=150); fig.patch.set_facecolor(BG)
fig.text(.045,.955,"HSE TRUE ANALYSIS  •  WORKING DAYS LOST",fontsize=13,weight="bold",color=BURG)
fig.text(.045,.905,"Ill health, not injury, now drives\nlost working time in Great Britain",fontsize=31,weight="bold",va="top",linespacing=1.08)
fig.text(.045,.805,"My findings from raw HSE Labour Force Survey dataset files (LFSWDL, LFSILLTYP,\nLFSILLIND, LFSINJSUM), published 19 Nov 2026, downloaded direct from hse.gov.uk, 25 Dec 2026.",
 fontsize=12.5,color=MUT,va="top",linespacing=1.45)

cards=[("39.64m","days lost in 2025/26\n1.42 per worker"),("88.4%","of days lost were\nill health, not injury"),
("52.0%","of ill-health days:\nstress, depression\nor anxiety"),("5,660","ill-health cases per\n100,000 in health &\nsocial work*")]
for i,(v,l) in enumerate(cards):
    x=.045+i*.232
    fig.patches.append(FancyBboxPatch((x,.615),.21,.125,boxstyle="round,pad=0.008,rounding_size=0.012",
        fc="white",ec="#E3D7BE",transform=fig.transFigure,figure=fig))
    fig.text(x+.015,.715,v,fontsize=27,weight="bold",color=TEAL if i%2==0 else BURG)
    fig.text(x+.015,.675,l,fontsize=11.5,color=MUT,va="top",linespacing=1.35)

# trend
ax=fig.add_axes([.055,.325,.43,.225]); ax.set_facecolor(BG)
x=range(len(trend)); ill=(trend.days_k-trend.inj_days_k)/1000; inj=trend.inj_days_k/1000
ax.bar(x,ill,color=TEAL,label="Ill health"); ax.bar(x,inj,bottom=ill,color=GOLD,label="Injury")
ax.set_xticks(list(x)); ax.set_xticklabels([y.replace("/","/\n") for y in trend.year],fontsize=8)
ax.set_ylabel("Million days lost",fontsize=10); ax.set_ylim(0,45); ax.grid(axis="y",color="#E3D7BE",lw=.7); ax.set_axisbelow(True)
for s in ["top","right"]: ax.spines[s].set_visible(False)
ax.legend(frameon=False,fontsize=9,loc="upper left",ncol=2)
ax.set_title("Days lost stay well above pre-2019 levels\n(no 2020/21 estimate; 2019/20 collection disrupted)",fontsize=13,weight="bold",loc="left",pad=10)
ax.annotate("39.64m",xy=(len(trend)-1,39.64),xytext=(len(trend)-1.4,42),fontsize=11,weight="bold",color=BURG)

# type shares
ax2=fig.add_axes([.555,.325,.40,.225]); ax2.set_facecolor(BG)
labels=["Stress, depression\nor anxiety","Musculoskeletal\ndisorders","Other illness","Breathing / lung","Heart / circulatory"]
y=range(len(types))[::-1]
ax2.barh(list(y),types.case_share_pct,color="#B9D6D2",height=.55,label="Share of cases")
ax2.barh([i-.0 for i in y],types.days_share_pct,color=BURG,height=.28,label="Share of ill-health days")
ax2.set_yticks(list(y)); ax2.set_yticklabels(labels,fontsize=9.5)
ax2.set_xlabel("% of all ill health, 2025/26",fontsize=10); ax2.grid(axis="x",color="#E3D7BE",lw=.7); ax2.set_axisbelow(True)
for s in ["top","right"]: ax2.spines[s].set_visible(False)
ax2.legend(frameon=False,fontsize=9,loc="lower right")
ax2.set_title("Two conditions = 73.3% of ill-health days lost",fontsize=13,weight="bold",loc="left",pad=10)
for yi,v in zip(y,types.days_share_pct): ax2.text(v+1,yi,f"{v:.1f}%",va="center",fontsize=10,weight="bold",color=BURG)
ax2.set_xlim(0,62)

# industry + findings
fig.text(.045,.285,"Where prevalence is highest* (cases per 100,000 workers, 2025/26)",fontsize=13,weight="bold")
names=["Health & social work","Education","Transport & storage","Public admin & defence","Other services","Arts & recreation"]
for i,(n,v) in enumerate(zip(names,ind.rate)):
    yy=.252-i*.028
    fig.text(.045,yy,n,fontsize=10.5,va="center")
    fig.patches.append(FancyBboxPatch((.245,yy-.009),.24*v/5660,.018,boxstyle="round,pad=0.001,rounding_size=0.004",
        fc=TEAL if i==0 else "#B9D6D2",ec="none",transform=fig.transFigure,figure=fig))
    fig.text(.495,yy,f"{int(v):,}",fontsize=10.5,weight="bold",va="center")

fig.text(.555,.285,"What the analysis says",fontsize=13,weight="bold")
findings=["• Stress cases up 47.0% since 2018/19 (606k to 891k);\n  musculoskeletal cases down 4.8% over the same period.",
"• Ill health averages 19.4 days per case vs 6.7 for injury,\n  so prevention and early return to work matter most.",
"• 3-year average days lost: 37.94m (2023/24-2025/26)\n  vs 30.14m (2016/17-2018/19), up 25.9%."]
fig.text(.555,.258,"\n\n".join(findings),fontsize=11,va="top",linespacing=1.45)

fig.text(.045,.068,"Method: annual LFS estimates only; [U1] suppressed cells set to missing, never zero; illness + injury reconciles exactly to total every checked year.\n"
"Limits: self-reported survey estimates with confidence intervals; most serious condition only; *industry = current/most recent job, a different base from illness type. Full method in caption.",
 fontsize=9.5,color=MUT,va="top",linespacing=1.45)
fig.text(.045,.018,"Analysis by Emmanuel Chukwukereuba",fontsize=11,weight="bold")
fig.text(.955,.018,"CLE",fontsize=13,weight="bold",color=GOLD,ha="right")
fig.savefig(ROOT/"dashboard.png",facecolor=BG)
print(ROOT/"dashboard.png")
