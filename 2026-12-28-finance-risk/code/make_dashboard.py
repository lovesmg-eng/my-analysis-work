"""Dashboard: company insolvency risk assessment, England and Wales, Nov 2026."""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE/"data/clean/kpis.json").read_text())
m = pd.read_csv(BASE/"data/clean/monthly_england_wales_clean.csv", parse_dates=["date"])
sec = pd.read_csv(BASE/"data/clean/sector_12m_clean.csv")

WINE, AMBER, SLATE, INK, GREY, BG, GREEN = "#6B1F2A","#D97706","#334155","#1F2937","#64748B","#FAF7F2","#15803D"
fig = plt.figure(figsize=(16,11.5), dpi=150); fig.patch.set_facecolor(BG)

fig.text(0.035,0.965,"Company Insolvency Risk: Easing From the Peak, Still Elevated",
         fontsize=25,fontweight="bold",color=WINE,va="top")
fig.text(0.035,0.927,"Dataset source: Insolvency Service, Company Insolvency Statistics November 2026 (GOV.UK)  |  "
         "England and Wales  |  Published 18 December 2026",fontsize=12.5,color=GREY,va="top")

# Risk rating panel (left, deliberately uneven layout)
box=FancyBboxPatch((0.035,0.735),0.205,0.165,boxstyle="round,pad=0.004,rounding_size=0.012",
                   facecolor="#FEF3C7",edgecolor=AMBER,lw=2,transform=fig.transFigure); fig.add_artist(box)
fig.text(0.052,0.888,"OVERALL RISK RATING",fontsize=11.5,color=GREY,va="top",fontweight="bold")
fig.text(0.052,0.868,"AMBER",fontsize=34,color=AMBER,va="top",fontweight="bold")
fig.text(0.052,0.812,"Elevated, but improving.\nOne in 203 companies entered\ninsolvency in the 12 months\nto November 2026.",fontsize=11.5,color=INK,va="top",linespacing=1.4)

cards=[("Insolvencies, November 2026\nseasonally adjusted","1,929","+9.5% on October\n+4.7% on Nov 2025"),
       ("12-month insolvency rate\nper 10,000 companies","49.3","Down from 52.9 a year ago\nPeak 57.6 (Feb 2024)"),
       ("Insolvencies, 12 months\nto November 2026","22,628","6.2% lower than the\nprior 12 months"),
       ("Liquidation share\nNovember 2026","91.3%","CVLs 76.0% + compulsory\n15.3%; rescue routes rare")]
for i,(label,value,note) in enumerate(cards):
    x=0.262+i*0.1785
    b=FancyBboxPatch((x,0.735),0.166,0.165,boxstyle="round,pad=0.004,rounding_size=0.012",
                     facecolor="white",edgecolor="#E7DDD3",transform=fig.transFigure); fig.add_artist(b)
    fig.text(x+0.012,0.888,label,fontsize=10.5,color=GREY,va="top",linespacing=1.35)
    fig.text(x+0.012,0.838,value,fontsize=26,fontweight="bold",color=WINE,va="top")
    fig.text(x+0.012,0.782,note,fontsize=10,color=SLATE,va="top",linespacing=1.35)

# Chart 1 monthly trend
recent=m[m.date>="2023-01-01"].copy(); recent["avg12"]=m.total_ew_sa.rolling(12).mean().loc[recent.index]
ax1=fig.add_axes([0.05,0.43,0.44,0.255]); ax1.set_facecolor("white")
ax1.bar(recent.date,recent.total_ew_sa,width=22,color="#E8B4B8",label="Monthly (seasonally adjusted)")
ax1.plot(recent.date,recent.avg12,color=WINE,lw=2.6,label="12-month average")
ax1.set_title("Monthly company insolvencies, Jan 2023 to Nov 2026",fontsize=12.5,color=WINE,loc="left",fontweight="bold")
ax1.tick_params(labelsize=10,colors=GREY); ax1.set_ylim(1400,2650); ax1.grid(axis="y",color="#EFE6DA")
for s in ax1.spines.values(): s.set_color("#E7DDD3")
ax1.legend(fontsize=9.5,frameon=False,loc="lower left")
ax1.annotate("Nov 2026: 1,929",xy=(pd.Timestamp("2026-11-01"),1929),xytext=(pd.Timestamp("2025-01-01"),2480),
             fontsize=10.5,color=WINE,arrowprops=dict(arrowstyle="->",color=WINE))

# Chart 2 sector change
names={"F":"Construction","G":"Wholesale & retail","I":"Accommodation & food","N":"Admin & support",
       "M":"Professional services","C":"Manufacturing","J":"Information & comms","L":"Real estate"}
top=sec.head(8).copy(); top["name"]=top.Section.map(names); top=top.sort_values("change_pct")
ax2=fig.add_axes([0.575,0.43,0.39,0.255]); ax2.set_facecolor("white")
colours=[ "#B91C1C" if v>0 else GREEN for v in top.change_pct]
ax2.barh(top.name,top.change_pct,color=colours,alpha=0.88)
for y,(v,n) in enumerate(zip(top.change_pct,top.insolvencies_12m_to_nov_2026)):
    ax2.text(v+(0.7 if v>=0 else -0.7),y,f"{v:+.1f}%  ({n:,.0f})",va="center",
             ha="left" if v>=0 else "right",fontsize=9.5,color=INK)
ax2.set_xlim(-30,44); ax2.axvline(0,color=GREY,lw=1)
ax2.set_title("Largest sectors: 12m change to Nov 2026 vs prior 12m",
              fontsize=12.5,color=WINE,loc="left",fontweight="bold")
ax2.tick_params(labelsize=10,colors=GREY); ax2.grid(axis="x",color="#EFE6DA")
for s in ax2.spines.values(): s.set_color("#E7DDD3")

# Bottom: scorecard + reading
fig.text(0.035,0.385,"Risk scorecard",fontsize=15,fontweight="bold",color=WINE,va="top")
rows=[("Level","AMBER","49.3 per 10,000 is 9.9% above the 2016 to 2019 average of 44.8, but well below the Feb 2024 peak of 57.6."),
      ("Trend","GREEN","12-month total down 6.2% to 22,628; Sep to Nov average 1,856 a month vs 1,958 a year earlier. November alone rose."),
      ("Concentration","AMBER","Construction, wholesale & retail and accommodation & food = 45.6% of all insolvencies (top five 63.4%)."),
      ("Procedure mix","AMBER","91.3% liquidations in November. Administrations rose 21.2% over 12 months, CVAs only 20 in November."),
      ("Sector watch","RED","Real estate insolvencies up 28.4% to 994, the only large sector rising. Construction fell just 2.2% to 3,884.")]
badge={"AMBER":AMBER,"GREEN":GREEN,"RED":"#B91C1C"}
y=0.352
for label,rating,text in rows:
    fig.text(0.035,y,label,fontsize=11.5,fontweight="bold",color=INK,va="top")
    b=FancyBboxPatch((0.155,y-0.020),0.062,0.026,boxstyle="round,pad=0.002,rounding_size=0.008",
                     facecolor=badge[rating],edgecolor="none",transform=fig.transFigure); fig.add_artist(b)
    fig.text(0.186,y-0.007,rating,fontsize=9.5,fontweight="bold",color="white",va="center",ha="center")
    fig.text(0.232,y,text,fontsize=11.5,color=SLATE,va="top")
    y-=0.037

fig.text(0.035,0.152,"What this means:  credit risk is concentrated, not general. Tighten terms and monitor exposure in construction, hospitality,\n"
         "retail and real estate; do not read one month's rise as a new wave while the 12-month rate is falling.",
         fontsize=12,color=INK,va="top",linespacing=1.45)
fig.text(0.035,0.088,"Limitations: provisional and revised monthly; registration date, not failure date; sector counts are not seasonally adjusted and\n"
         "latest-month industry coding can be incomplete; counts say nothing about debt size, jobs or creditor losses.",
         fontsize=10.5,color=GREY,va="top",linespacing=1.4)
fig.text(0.035,0.028,"Analysis by Emmanuel Chukwukereuba",fontsize=12,fontweight="bold",color=WINE,va="bottom")
fig.text(0.965,0.028,"CLE",fontsize=14,fontweight="bold",color=WINE,va="bottom",ha="right")
fig.savefig(BASE/"dashboard.png",facecolor=BG)
print("saved",BASE/"dashboard.png")
