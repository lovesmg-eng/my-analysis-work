"""Restored polished design (pre human-worksheet). Same checked CISA KEV data. 1600x2000."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE/"data/clean/kpis.json").read_text())
yearly = pd.read_csv(BASE/"data/clean/yearly.csv")
vendors = pd.read_csv(BASE/"data/clean/vendors_2026.csv").head(8).iloc[::-1]

BG="#0E1B2C"; PANEL="#16283D"; INK="#F2F5F8"; MUT="#A8B6C4"; BLUE="#4DA3FF"; RED="#FF6B5E"; TEAL="#2EC4B6"; GOLD="#E9B44C"; LINE="#2A3F57"
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":INK,"axes.edgecolor":LINE,"axes.labelcolor":MUT,"xtick.color":MUT,"ytick.color":INK})
fig=plt.figure(figsize=(16,20),dpi=100); fig.patch.set_facecolor(BG)

def txt(x,y,s,size=16,weight="normal",color=INK,ha="left",va="top",lh=1.35):
    return fig.text(x,y,s,fontsize=size,fontweight=weight,color=color,ha=ha,va=va,linespacing=lh,zorder=6)
def panel(x,y,w,h,fc=PANEL):
    p=FancyBboxPatch((x,y-h),w,h,boxstyle="round,pad=0.003,rounding_size=0.008",facecolor=fc,edgecolor=LINE,linewidth=1.1,transform=fig.transFigure,figure=fig,zorder=0.5)
    fig.patches.append(p); return p

txt(.05,.982,"CYBERSECURITY  ·  TRUE ANALYSIS  ·  25 DEC 2026",13,"bold",GOLD)
txt(.05,.962,"Patching now runs",44,"bold")
txt(.05,.922,"on a 3-day clock",44,"bold",BLUE)
txt(.05,.885,"My own analysis of the raw CISA Known Exploited Vulnerabilities catalogue",17,color=MUT)
txt(.05,.862,"Question: are known exploited flaws arriving faster, and how much\ntime do teams now get to fix them?",17,"bold",lh=1.35)

cards=[("383","added in 2026 to 23 Dec","+57% like-for-like vs 2025",BLUE),
       ("3 days","median deadline, 2026","was 21 days in 2025",RED),
       ("60.6%","of 2026 additions","due within 3 days",RED),
       ("137","vendors in 2026","up from 99 in 2025",TEAL)]
for i,(v,l,note,c) in enumerate(cards):
    x=.05+i*.23
    panel(x,.815,.21,.075)
    txt(x+.015,.805,v,30,"bold",c)
    txt(x+.015,.772,l,12.5)
    txt(x+.015,.755,note,11.5,color=MUT)

y=yearly[yearly.added_year>=2023]
panel(.04,.715,.58,.21); panel(.65,.715,.31,.21)
txt(.06,.705,"1  Additions jumped in 2026",18,"bold")
txt(.06,.685,"2026 to 23 Dec only. Like-for-like: 383 vs 244 in 2025.",11.5,color=MUT)
ax=fig.add_axes([.085,.535,.49,.13]); ax.set_facecolor(PANEL); ax.set_zorder(3)
ax.bar(y.added_year.astype(str),y.additions,color=["#5B7A99","#5B7A99",TEAL,BLUE],width=.58)
for xi,v in zip(y.added_year.astype(str),y.additions): ax.text(xi,v+10,str(v),ha="center",fontsize=14,fontweight="bold",color=INK)
ax.set_ylim(0,445); ax.set_ylabel("CVEs added",fontsize=11); ax.tick_params(labelsize=13,length=0)
for s in ["top","right","left"]: ax.spines[s].set_visible(False)
ax.grid(axis="y",color=LINE,lw=.7); ax.set_axisbelow(True)

txt(.67,.705,"2  Deadline collapsed",18,"bold")
txt(.67,.685,"Due date minus date added.",11.5,color=MUT)
ax2=fig.add_axes([.705,.535,.22,.13]); ax2.set_facecolor(PANEL); ax2.set_zorder(3)
ax2.bar(y.added_year.astype(str),y.median_window_days,color=[TEAL,TEAL,TEAL,RED],width=.58)
for xi,v in zip(y.added_year.astype(str),y.median_window_days): ax2.text(xi,v+.7,f"{v:.0f}d",ha="center",fontsize=14,fontweight="bold",color=INK)
ax2.set_ylim(0,26); ax2.set_ylabel("Median days",fontsize=11); ax2.tick_params(labelsize=13,length=0)
for s in ["top","right","left"]: ax2.spines[s].set_visible(False)
ax2.grid(axis="y",color=LINE,lw=.7); ax2.set_axisbelow(True)

panel(.04,.485,.58,.21)
txt(.06,.475,"3  Risk is spreading beyond the big names",18,"bold")
txt(.06,.455,"Top 5 vendors = 27.9% of 2026 additions (40.9% full catalogue).",11.5,color=MUT)
ax3=fig.add_axes([.14,.315,.42,.125]); ax3.set_facecolor(PANEL); ax3.set_zorder(3)
ax3.barh(vendors.vendor,vendors.additions_2026,color=TEAL,height=.58)
for yi,(v,s) in enumerate(zip(vendors.additions_2026,vendors.share_2026_pct)):
    ax3.text(v+1,yi,f"{v} · {s}%",va="center",fontsize=12,color=INK)
ax3.set_xlim(0,58); ax3.set_xlabel("2026 additions (share of 383)",fontsize=11); ax3.tick_params(labelsize=12,length=0)
for s in ["top","right","left"]: ax3.spines[s].set_visible(False)
ax3.grid(axis="x",color=LINE,lw=.7); ax3.set_axisbelow(True)

panel(.65,.485,.31,.21)
txt(.67,.475,"Key findings",18,"bold",TEAL)
txt(.67,.448,
 "• 144 additions in last 90 days.\n"
 "• Microsoft leads: 46 (12.0%).\n"
 "• Old flaws: 7.6% of 2026\n"
 "  additions have CVE year\n"
 "  at least 5 years old.\n"
 "• Top weaknesses: CWE-78\n"
 "  (20), CWE-287 (17),\n"
 "  CWE-94 (16).",13,lh=1.45)

panel(.04,.255,.92,.105)
txt(.06,.242,"How I did it",17,"bold",BLUE)
txt(.06,.218,
 "Downloaded raw CISA KEV CSV + JSON direct from cisa.gov, 25 Dec 2026. Catalogue 2026.12.23, released 23 Dec 2026.\n"
 "1,867 rows reconciled, 0 duplicates, 0 excluded. Parsed dates in Python; yearly totals cross-checked in SQL.\n"
 "Window = due date − date added. Vendor share = vendor ÷ 383. Age proxy = year added − CVE year.",12.5,color=MUT,lh=1.45)

txt(.05,.142,"Limitations",17,"bold",RED)
txt(.05,.118,
 "KEV lists flaws CISA knows are exploited, not every vulnerability. Absence is not proof of safety.\n"
 "Due date is a US federal deadline, not proof anyone patched that fast; shorter window may reflect policy.\n"
 "Known ransomware: 19.6% catalogue, 1.4% last 90 days. Unknown does not mean no, likely reporting lag.\n"
 "CVE year is a rough age proxy, not a disclosure date.",12.5,color=MUT,lh=1.45)

fig.add_artist(plt.Line2D([.05,.95],[.068,.068],color=GOLD,lw=2.2,transform=fig.transFigure))
txt(.05,.062,"Recommendation: build the 72-hour path before you need it.",16,"bold",TEAL)
txt(.05,.042,"Asset inventory, named owner, emergency change route, tested mitigation if patching takes over 3 days.",13)
txt(.05,.026,"Source: CISA KEV catalogue 2026.12.23 (additions 3 Nov 2021–23 Dec 2026).",11,color=MUT)
# footer required
txt(.05,.008,"Analysis by Emmanuel Chukwukereuba",13,"bold",va="bottom")
txt(.95,.008,"CLE",16,"bold",GOLD,ha="right",va="bottom")
fig.savefig(BASE/"dashboard.png",facecolor=BG)
print(BASE/"dashboard.png")
