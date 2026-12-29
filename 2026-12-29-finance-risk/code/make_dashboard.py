import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.dates as mdates

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE / "data/clean/kpis.json").read_text())
m = pd.read_csv(BASE / "data/clean/monthly_england_wales_clean.csv", parse_dates=["date"])

BG, INK, MUT = "#faf6ef", "#2b2118", "#6f6257"
BURG, AMBER, TEAL, SAND = "#7a1f2b", "#d98a1f", "#1f6f6b", "#e8dcc8"
plt.rcParams["font.family"] = "DejaVu Sans"

fig = plt.figure(figsize=(16, 11.5), dpi=150)
fig.patch.set_facecolor(BG)

def box(x, y, w, h, fc="white", ec="#e2d5c0", r=0.012):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                      transform=fig.transFigure, fc=fc, ec=ec, lw=1.2, zorder=1))

def text(x, y, s, size=13, weight="normal", color=INK, ha="left", va="top", style="normal"):
    fig.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha, va=va, style=style, zorder=5)

# Header
text(0.035, 0.975, "Household debt risk: personal insolvency", 30, "bold")
text(0.035, 0.932, "England and Wales, November 2026  |  Finance risk assessment", 15, color=MUT)
box(0.815, 0.938, 0.15, 0.045, fc=BURG, ec=BURG)
text(0.89, 0.971, "RISK: AMBER-RED", 15.5, "bold", "white", ha="center")
text(0.965, 0.928, "elevated and rising", 12.5, color=BURG, ha="right", style="italic")
text(0.035, 0.908, "Dataset source: Insolvency Service, Individual Insolvency Statistics November 2026 (published 18 December 2026). Seasonally adjusted unless stated.", 11.5, color=MUT)

# KPI cards
cards = [
    ("13,038", "entered insolvency in Nov 2026", "4th-highest month since 2000;\n-1.8% on October, still near record", BURG),
    ("29.2 per 10,000", "adults, 12 months to Nov 2026", "1 in 342 adults, up from 24.8\n(1 in 403) a year earlier", BURG),
    ("8,382 IVAs  (64.3%)", "of November cases", "DROs 4,007 (30.7%); bankruptcies\n649 (5.0%). IVAs drive the rise", AMBER),
    ("5,439", "Breathing Space registrations", "-24% year on year after a major\nadviser tightened its criteria", TEAL),
]
for i, (big, label, sub, col) in enumerate(cards):
    x = 0.035 + i * 0.238
    box(x, 0.775, 0.222, 0.115)
    fig.patches.append(plt.Rectangle((x, 0.775), 0.006, 0.115, transform=fig.transFigure, fc=col, ec=col, zorder=2))
    text(x + 0.018, 0.878, big, 20, "bold", col)
    text(x + 0.018, 0.838, label, 12, "bold")
    text(x + 0.018, 0.812, sub, 11, color=MUT)

# Left chart: stacked monthly Jan 2023 - Nov 2026
box(0.035, 0.405, 0.575, 0.345)
text(0.055, 0.735, "Monthly insolvencies by type, Jan 2023 to Nov 2026", 14.5, "bold")
ax = fig.add_axes([0.075, 0.44, 0.505, 0.235])
ax.set_zorder(3)
ax.patch.set_alpha(0)
s = m[m.date >= "2023-01-01"]
ax.bar(s.date, s.iva_sa, width=24, color=BURG, label="IVA")
ax.bar(s.date, s.dro_sa, width=24, bottom=s.iva_sa, color=AMBER, label="Debt relief order")
ax.bar(s.date, s.bankruptcy_sa, width=24, bottom=s.iva_sa + s.dro_sa, color=TEAL, label="Bankruptcy")
ax.axhline(k["avg_2016_19"]["total_sa"], color=INK, ls="--", lw=1.2)
ax.text(s.date.iloc[2], k["avg_2016_19"]["total_sa"] + 420, "2016-19 monthly average: 8,890", fontsize=10, color=INK, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))
ax.annotate("Nov 2026: 13,038", xy=(s.date.iloc[-1], 13038), xytext=(-118, 14),
            textcoords="offset points", fontsize=11, fontweight="bold", color=BURG,
            arrowprops=dict(arrowstyle="-", color=BURG))
ax.set_ylim(0, 15000)
ax.set_ylabel("People per month", fontsize=11)
ax.tick_params(labelsize=10)
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
ax.grid(axis="y", color="#e8ddcb", lw=0.8)
ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=10.5, loc="upper left", ncols=3, bbox_to_anchor=(-0.01, 1.10))

# Right panel: 12-month picture + risk drivers
box(0.63, 0.405, 0.335, 0.345)
text(0.65, 0.735, "The 12-month picture", 14.5, "bold")
rows = [
    ("Total cases (12m)", "144,710", "+17.8% on prior 12m"),
    ("IVA share of cases", "60.6%", "up from 56.4%"),
    ("DRO share", "33.4%", "flat at a high level"),
    ("Bankruptcy share", "6.0%", "649 in November"),
    ("Sep-Nov avg / month", "12,801", "+7.5% vs Jun-Aug"),
    ("Nov vs 2016-19 avg", "+46.7%", "13,038 vs 8,890"),
]
y = 0.700
for label, val, note in rows:
    text(0.65, y, label, 12, color=MUT)
    text(0.835, y, val, 13.5, "bold", ha="right")
    text(0.845, y, note, 11, color=MUT)
    y -= 0.037
text(0.65, y - 0.008,
     "Why AMBER-RED: the level is near record,\nthe 12-month rate is rising, and growth is\nconcentrated in IVAs, the route most\nsensitive to how debt help is sold.",
     12, color=BURG)

# Bottom three columns
cols = [
    ("What the data says", BURG,
     "October and November 2026 were the 3rd and\n4th-highest months in the series. The Sep-Nov\naverage of 12,801 a month is 7.5% above\nJun-Aug, so this is not one odd month.\nIVAs rose 26.8% over 12 months; DROs rose\n4.6% and bankruptcies 16.4%. November\nwas 46.7% above the 2016-19 monthly\naverage of 8,890 people."),
    ("Limitations", AMBER,
     "The 38% year-on-year rise overstates growth:\nNov 2025 was depressed by registration delays\nduring a new case system, and Dec 2025\ncleared a backlog. Formal insolvency also\nexcludes informal debt plans, and DRO and\nIVA eligibility rules have changed over time,\nso long comparisons mix need with access.\nFigures are provisional and may be revised."),
    ("Recommendation", TEAL,
     "Judge household risk on the 12-month rate\nand 3-month average, not the year-on-year\nheadline. Lenders and advisers should watch\nIVA volumes and quality closely, and not\nread falling Breathing Space numbers as\nfalling need: criteria changed, not demand.\nEarly, free debt advice remains the cheapest\nway to stop arrears becoming insolvency."),
]
for i, (title, col, body) in enumerate(cols):
    x = 0.035 + i * 0.318
    box(x, 0.115, 0.302, 0.265)
    text(x + 0.018, 0.362, title, 14.5, "bold", col)
    text(x + 0.018, 0.328, body, 12.6)

text(0.035, 0.052, "Analysis by Emmanuel Chukwukereuba", 12.5, "bold")
text(0.965, 0.052, "CLE", 14, "bold", BURG, ha="right")
text(0.035, 0.028, "Source period: monthly series January 2000 to November 2026; headline month November 2026.", 10.5, color=MUT)

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print("saved", BASE / "dashboard.png")
