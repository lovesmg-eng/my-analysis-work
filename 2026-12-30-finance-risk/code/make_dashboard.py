import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE=Path(__file__).resolve().parents[1]
k=json.loads((BASE/"data/clean/kpis.json").read_text())
df=pd.read_csv(BASE/"data/clean/mlar_quarterly_clean.csv",index_col="quarter")
recent=df.loc["2019 Q1":]

CREAM="#FBF6EE"; INK="#2B2118"; MAROON="#7A1F1F"; AMBER="#D97706"; TEAL="#0F766E"; GREY="#6B5D4F"
fig=plt.figure(figsize=(10,12.5),dpi=160); fig.patch.set_facecolor(CREAM)

def box(x,y,w,h,fc="white",ec="#E7DCC8"):
    fig.patches.append(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.008,rounding_size=0.012",
        transform=fig.transFigure,fc=fc,ec=ec,lw=1.2,zorder=1))
def text(x,y,s,size=11,color=INK,weight="normal",ha="left",va="top",lh=1.35):
    fig.text(x,y,s,fontsize=size,color=color,fontweight=weight,ha=ha,va=va,linespacing=lh,zorder=3)

text(0.05,0.972,"UK mortgage arrears risk",23,MAROON,"bold")
text(0.05,0.945,"The stock is healing. New lending is taking more risk.",13.5,INK,"bold")
text(0.94,0.970,"RISK: AMBER",14,"white","bold",ha="right",va="top")
box(0.780,0.938,0.170,0.040,fc=AMBER,ec=AMBER)
text(0.05,0.922,"Dataset source: Bank of England and FCA Mortgage Lenders and Administrators Return (MLAR)\nlong-run detailed tables, Q1 2007 to Q3 2026, published 8 December 2026. Arrears means missed\npayments of at least 1.5% of the outstanding balance, or the property in possession.",9.5,GREY)

cards=[
 ("£19.4bn","balances in arrears\n1.10% of all mortgage balances\n-5.7% in a year"),
 ("158,362","accounts in arrears\n-7.3% in a year\naverage balance £122,479"),
 ("9.6%","of arrears balances are new\n13,711 entered arrears in Q3\nhighest share since Q3 2024"),
 ("9.0%","of new advances over 90% LTV\nhighest share since Q2 2008\n45.1% high loan to income"),
]
for i,(big,small) in enumerate(cards):
    x=0.05+i*0.2325; box(x,0.780,0.2175,0.095)
    text(x+0.014,0.863,big,19,MAROON if i<2 else AMBER,"bold")
    text(x+0.014,0.833,small,8.4,INK)

# chart 1 arrears %
ax=fig.add_axes([0.07,0.548,0.40,0.190]); ax.set_facecolor("white")
ax.plot(range(len(recent)),recent.arrears_pct_of_balances,color=MAROON,lw=2.4)
ax.axhline(0.949,color=GREY,ls="--",lw=1.2)
ax.annotate("2019 average 0.95%",(1,0.965),fontsize=8,color=GREY)
ax.annotate("1.10%",(len(recent)-1,1.10),fontsize=10,fontweight="bold",color=MAROON,ha="right",va="bottom")
ax.set_xticks([0,7,15,23,30]); ax.set_xticklabels(["2019","2021","2023","2025","Q3 26"],fontsize=8)
ax.set_title("Arrears balances, % of all mortgage balances",fontsize=10.5,fontweight="bold",loc="left",color=INK)
ax.tick_params(labelsize=8); [ax.spines[s].set_visible(False) for s in ["top","right"]]
ax.grid(axis="y",alpha=.25)

# chart 2 LTV>90
ax2=fig.add_axes([0.555,0.548,0.40,0.190]); ax2.set_facecolor("white")
ax2.bar(range(len(recent)),recent.ltv_over_90,color=AMBER,width=.8)
ax2.annotate("9.0%",(len(recent)-1,9.0),fontsize=10,fontweight="bold",color=MAROON,ha="right",va="bottom")
ax2.set_xticks([0,7,15,23,30]); ax2.set_xticklabels(["2019","2021","2023","2025","Q3 26"],fontsize=8)
ax2.set_title("New advances over 90% loan to value, %",fontsize=10.5,fontweight="bold",loc="left",color=INK)
ax2.tick_params(labelsize=8); [ax2.spines[s].set_visible(False) for s in ["top","right"]]
ax2.grid(axis="y",alpha=.25)

box(0.05,0.315,0.90,0.195)
text(0.07,0.497,"What the numbers say",13,MAROON,"bold")
text(0.07,0.473,
 "•  Arrears are falling but not back to normal. At 1.10% of balances they sit above the 2019 average\n"
 "    of 0.95%, though far below the 3.64% peak of Q1 2009.\n"
 "•  The tail is heavy. 56.1% of arrears balances are deep cases, at least 5% behind or in\n"
 "    possession, and 27.8% are 10% or more behind. 80.2% of cases have no arrangement in place.\n"
 "•  Possessions fell to 2,017 in the quarter, down 18.7% in a year, with 8,716 properties held.\n"
 "•  Risk is moving to the front end. New arrears cases rose to 9.6% of the stock, 6.4% of new\n"
 "    advances were priced at least 2 points above Bank Rate, and high LTV lending is at an\n"
 "    18-year high share.",10.2)

box(0.05,0.175,0.44,0.120,fc="#FFF4E0")
text(0.07,0.283,"Risk rating: AMBER",12.5,MAROON,"bold")
text(0.07,0.257,"Improving stock, rising inflow and\nleverage. Watch new arrears cases and\nthe over 90% LTV share next quarter.",10)
box(0.51,0.175,0.44,0.120)
text(0.53,0.283,"Limitations",12.5,MAROON,"bold")
text(0.53,0.257,"Quarterly and not seasonally adjusted.\nArrears below 1.5% of balance are not\ncounted. Figures can be revised.",10)

text(0.05,0.105,"Recommendation: lenders and advisers should stress test high LTV, high loan to income cases\nagainst a rate rise, and contact new arrears cases early, before they reach the deep bands.",10.2,INK,"bold")
text(0.05,0.035,"Analysis by Emmanuel Chukwukereuba",10.5,GREY,"bold")
text(0.95,0.035,"CLE",12,MAROON,"bold",ha="right")
fig.savefig(BASE/"dashboard.png",facecolor=CREAM)
print("saved",BASE/"dashboard.png")
