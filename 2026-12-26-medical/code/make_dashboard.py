import json
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE/"data/clean/kpis.json").read_text())
series = pd.read_csv(BASE/"data/clean/england_monthly_2024_2026.csv", parse_dates=["date"])
trusts = pd.read_csv(BASE/"data/clean/trusts_nov2026.csv")

NAVY="#0B2C4A"; BLUE="#005EB8"; SKY="#41B6E6"; AMBER="#ED8B00"; RED="#C0392B"
GREEN="#007A33"; GREY="#5B6770"; BG="#EEF4FA"; CARD="white"
plt.rcParams["font.family"]="DejaVu Sans"
fig = plt.figure(figsize=(16,20), dpi=100); fig.patch.set_facecolor(BG)

def card(x,y,w,h,fc=CARD):
    fig.patches.append(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.008,rounding_size=0.012",
        transform=fig.transFigure, fc=fc, ec="#D4E2EF", lw=1.2, zorder=1))
def txt(x,y,s,size=15,weight="normal",color=NAVY,ha="left",va="top"):
    fig.text(x,y,s,fontsize=size,fontweight=weight,color=color,ha=ha,va=va,zorder=5,linespacing=1.35)

# Header
fig.patches.append(plt.Rectangle((0,0.905),1,0.095,transform=fig.transFigure,fc=NAVY,ec="none",zorder=1))
txt(0.045,0.985,"NHS AMBULANCE RESPONSE  •  ENGLAND",13,"bold",SKY)
txt(0.045,0.962,"November 2026: demand surged,\nCategory 2 waits hit the year's worst",30,"bold","white")
txt(0.955,0.982,"TRUE ANALYSIS\nraw data, findings",13,"bold","white",ha="right")
txt(0.045,0.898,"Dataset source: NHS England AmbSYS dataset — Ambulance Quality Indicators",13,"bold",NAVY)
txt(0.045,0.882,"File: AmbSYS-to-Nov-2026.csv  •  Period analysed: November 2026  •  england.nhs.uk/statistics/statistical-work-areas/ambulance-quality-indicators/",11,"normal",GREY)

# KPI cards
cards=[("999 CALLS ANSWERED","957,582","+10.0% vs Nov 2025\n31,919 per day",BLUE),
 ("INCIDENTS","894,930","+11.5% vs Nov 2025",BLUE),
 ("CATEGORY 2 MEAN","36.8 min","Standard 18 min  •  2.05×\n90th centile 76.6 min",RED),
 ("HANDOVER >30 MIN","31.7%","129,408 handovers\n97,174 hrs beyond 30 min",AMBER)]
for i,(lab,val,sub,col) in enumerate(cards):
    x=0.045+i*0.2325; card(x,0.755,0.215,0.112)
    fig.patches.append(plt.Rectangle((x,0.855),0.215,0.012,transform=fig.transFigure,fc=col,ec="none",zorder=2))
    txt(x+0.015,0.845,lab,12,"bold",GREY); txt(x+0.015,0.826,val,27,"bold",NAVY)
    txt(x+0.015,0.791,sub,12.5,"normal",GREY)

# Chart 1: monthly C2 mean
card(0.045,0.505,0.565,0.238)
txt(0.065,0.730,"Category 2 mean response, monthly (minutes)",16,"bold")
ax=fig.add_axes([0.075,0.540,0.505,0.155]); ax.set_facecolor("white"); ax.set_zorder(3)
ax.plot(series.date,series.c2_mean_min,color=BLUE,lw=2.6,marker="o",ms=3.5)
ax.axhline(18,color=RED,lw=1.8,ls="--"); ax.text(series.date.iloc[1],19.2,"Standard: 18 min",color=RED,fontsize=11,weight="bold")
ax.scatter([series.date.iloc[-1]],[series.c2_mean_min.iloc[-1]],s=90,color=RED,zorder=5)
ax.annotate("Nov 2026\n36.8 min",xy=(series.date.iloc[-1],36.8),xytext=(-78,8),textcoords="offset points",
            fontsize=12,weight="bold",color=RED,arrowprops=dict(arrowstyle="->",color=RED))
ax.set_ylim(12,48); ax.grid(axis="y",alpha=.25); ax.tick_params(labelsize=10.5)
for s in ["top","right"]: ax.spines[s].set_visible(False)
txt(0.065,0.522,"Worst month of 2026; 5th worst since Jan 2024. 12m mean improved: 30.8 vs 31.8m.",11.5,"normal",GREY)

# Category vs standard table
card(0.632,0.505,0.323,0.238)
txt(0.652,0.730,"Response vs standard, Nov 2026",16,"bold")
rows=[("Cat 1  life-threatening","8.2m mean","7m  •  1.17×",AMBER,"90th 14.8m (std 15m) ✓"),
      ("Cat 2  emergency","36.8m mean","18m  •  2.05×",RED,"90th 76.6m (std 40m)"),
      ("Cat 3  urgent","140.9m mean","90th std 120m",RED,"90th 336.8m  •  2.81×"),
      ("Cat 4  less urgent","187.1m mean","90th std 180m",RED,"90th 469.3m  •  2.61×")]
y=0.695
for name,val,std,col,sub in rows:
    txt(0.652,y,name,13,"bold"); txt(0.935,y,val,13,"bold",col,ha="right")
    txt(0.652,y-0.022,f"{std}   •   {sub}",11.5,"normal",GREY); y-=0.050
txt(0.652,0.512,"C2 = 65.0% of categorised C1–C4 incidents.",11.5,"normal",GREY)

# Chart 2: trust C2 bars
card(0.045,0.205,0.565,0.282)
txt(0.065,0.474,"Category 2 mean by ambulance service, Nov 2026 (minutes)",16,"bold")
t=trusts.sort_values("c2_mean_min")
ax2=fig.add_axes([0.185,0.232,0.395,0.218]); ax2.set_facecolor("white"); ax2.set_zorder(3)
cols=[GREEN if s=="West Midlands" else (RED if v>=40 else BLUE) for s,v in zip(t.service,t.c2_mean_min)]
ax2.barh(t.service,t.c2_mean_min,color=cols,height=.62)
ax2.axvline(18,color=RED,lw=1.8,ls="--"); ax2.axvline(36.8,color=NAVY,lw=1.4,ls=":")
ax2.text(18.4,10.55,"std 18",color=RED,fontsize=10,weight="bold")
ax2.text(37.2,10.55,"England 36.8",color=NAVY,fontsize=10,weight="bold")
for i,v in enumerate(t.c2_mean_min): ax2.text(v+0.7,i,f"{v:.1f}",va="center",fontsize=10.5,weight="bold",color=NAVY)
ax2.set_xlim(0,57); ax2.tick_params(labelsize=10.5); ax2.grid(axis="x",alpha=.25)
for s in ["top","right"]: ax2.spines[s].set_visible(False)
txt(0.065,0.218,"Fastest North East 22.0m, slowest East Midlands 50.3m: a 2.29× spread. No service met 18m.",11.5,"normal",GREY)

# Handover + West Midlands
card(0.632,0.205,0.323,0.282)
txt(0.652,0.474,"Handover burden",16,"bold")
txt(0.652,0.445,"69.8% over 15 min  •  31.7% over 30\n10.5% over 60 min (42,686)\nMean handover 35.1 min, 90th 76.3 min\nTime beyond 30 min up 36.9% year on year",13,"normal",NAVY)
fig.patches.append(plt.Rectangle((0.652,0.352),0.283,0.002,transform=fig.transFigure,fc="#D4E2EF",ec="none",zorder=2))
txt(0.652,0.342,"West Midlands spotlight",15,"bold",GREEN)
txt(0.652,0.317,"C2 mean 29.4m beats England (36.8m),\nbut handover mean 64.5m is the worst\nin England: 40.3% over 30 min, 24.3%\nover 60. It holds 31.9% of England's\ntime beyond 30 min on 11.1% of calls.",13,"normal",NAVY)
txt(0.652,0.232,"Response and handover must be\nmanaged as one system.",12.5,"bold",AMBER)

# Method / limitations / recommendation
card(0.045,0.045,0.910,0.142)
txt(0.065,0.175,"How I calculated this  •  KPIs  •  Limitations  •  Recommendation",15,"bold")
txt(0.065,0.150,"Method: downloaded the raw AmbSYS CSV (2,128 rows, 153 columns, 0 duplicates) from NHS England. Converted '.' missing codes to null and seconds to\n"
 "minutes. Recomputed every mean as total time ÷ incidents (not copied), reconciled the 11 services to the England total exactly, and used incident-\n"
 "weighted 12-month means. KPIs: calls/incidents per day, mean and 90th centile by category vs standard, handover over 15/30/60 min, hours beyond\n"
 "30 min, service spread. Limitations: monthly aggregates, no patient-level acuity, geography or hospital case mix; 17,586 handovers had unknown time;\n"
 "correlation is not causation. Recommendation: track C2 response and handover hours together weekly by service and hospital, and target handover\n"
 "recovery in the Midlands and East first, where long waits and lost crew hours combine.",11.8,"normal",GREY)

txt(0.045,0.030,"Analysis by Emmanuel Chukwukereuba",14,"bold",NAVY)
txt(0.955,0.030,"CLE",16,"bold",GREEN,ha="right")
fig.savefig(BASE/"dashboard.png",facecolor=BG)
print("saved", BASE/"dashboard.png")
