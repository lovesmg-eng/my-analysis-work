"""Dashboard: UK consumer price inflation, November 2026 (1800 x 1350)."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
k = json.loads((CLEAN / "kpis.json").read_text())
hist = list(csv.DictReader(open(CLEAN / "cpi_annual_rate_history.csv")))
divs = k["divisions"]

CREAM = "#FAF6EF"
INK = "#2B2118"
BURGUNDY = "#7A1F2B"
AMBER = "#C98A1B"
TEAL = "#1F6F6B"
MUTED = "#6E6257"
CARD = "#FFFFFF"
LINE = "#E3D9C8"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(18, 13.5), dpi=100)
fig.patch.set_facecolor(CREAM)

# Header
fig.text(0.045, 0.955, "FINANCE  |  UK INFLATION", fontsize=15, color=BURGUNDY,
         fontweight="bold")
fig.text(0.045, 0.918, "Inflation is stuck at 3.6%. Food is no longer the problem.",
         fontsize=30, color=INK, fontweight="bold")
fig.text(0.045, 0.888,
         "Transport and housing now supply almost half the annual rate, while food inflation has eased to 1.5%.",
         fontsize=16.5, color=MUTED)
fig.text(0.045, 0.862,
         "Dataset source: Office for National Statistics, Consumer price inflation time series (MM23)  |  "
         "Period: November 2026, released 16 December 2026",
         fontsize=13, color=MUTED)

# KPI cards
cards = [
    ("CPI inflation", "3.6%", "12 months to Nov 2026\n26 months above 2% target"),
    ("Transport + housing", "1.58 pp", "of 3.54 pp total division\ncontributions to the rate"),
    ("Breadth", "9 of 12", "divisions rising faster\nthan 2% a year"),
    ("£100 basket, Nov 2019", "£133.18", "same basket today, prices\nup 33.2% in seven years"),
]
for i, (label, value, note) in enumerate(cards):
    x = 0.045 + i * 0.232
    box = FancyBboxPatch((x, 0.735), 0.212, 0.105,
                         boxstyle="round,pad=0.004,rounding_size=0.012",
                         transform=fig.transFigure, facecolor=CARD,
                         edgecolor=LINE, linewidth=1.2)
    fig.patches.append(box)
    fig.text(x + 0.016, 0.812, label.upper(), fontsize=12.5, color=MUTED,
             fontweight="bold")
    fig.text(x + 0.016, 0.778, value, fontsize=29, color=BURGUNDY,
             fontweight="bold")
    fig.text(x + 0.016, 0.762, note, fontsize=11.3,
             color=INK, va="top", wrap=True)

# Left chart: annual rate history
ax = fig.add_axes([0.055, 0.335, 0.435, 0.345])
x = [int(r["year"]) + (int(r["month"]) - 1) / 12 for r in hist]
cpi = [float(r["cpi_12m_pct"]) for r in hist]
core = [float(r["core_12m_pct"]) for r in hist]
ax.plot(x, cpi, color=BURGUNDY, lw=2.6, label="CPI, 12-month rate")
ax.plot(x, core, color=TEAL, lw=2.0, label="Core CPI (excl. energy, food,\nalcohol and tobacco)")
ax.axhline(2.0, color=AMBER, lw=1.6, ls="--")
ax.text(2019.05, 2.35, "2% target", fontsize=11.5, color="#9A6A10")
ax.annotate("Peak 11.1%\nOct 2022", xy=(2022.75, 11.09), xytext=(2020.6, 10.2),
            fontsize=12, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.1))
ax.annotate("3.6%\nNov 2026", xy=(x[-1], cpi[-1]), xytext=(2025.55, 5.6),
            fontsize=12.5, color=BURGUNDY, fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=BURGUNDY, lw=1.1))
ax.set_xlim(2019, 2027.05)
ax.set_ylim(0, 12)
ax.set_xticks(range(2019, 2028))
ax.set_ylabel("% a year", fontsize=12.5, color=MUTED)
ax.set_title("The fall from the peak has stalled above target",
             fontsize=16, color=INK, fontweight="bold", loc="left", pad=10)
ax.legend(frameon=False, fontsize=11.5, loc="upper right")
ax.grid(axis="y", color=LINE, lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(LINE)
ax.tick_params(colors=MUTED, labelsize=11.5)

# Right chart: division contributions
ax2 = fig.add_axes([0.615, 0.335, 0.335, 0.345])
labels = [d["division"][3:] for d in divs][::-1]
vals = [d["contribution_pp"] for d in divs][::-1]
rates = [d["rate_12m_pct"] for d in divs][::-1]
colours = [BURGUNDY if lab in ("Transport", "Housing, water and fuels")
           else "#D8C7A8" for lab in labels]
ax2.barh(labels, vals, color=colours, height=0.68)
for i, (v, r) in enumerate(zip(vals, rates)):
    ax2.text(v + 0.02, i, f"{v:.2f} pp  ({r:.1f}%)", va="center",
             fontsize=11.5, color=INK)
ax2.set_xlim(0, 1.22)
ax2.set_xlabel("Contribution to the 3.6% annual rate (percentage points); "
               "division rate in brackets", fontsize=11.5, color=MUTED)
ax2.set_title("Where the 3.6% comes from, by division",
              fontsize=16, color=INK, fontweight="bold", loc="left", pad=10)
ax2.grid(axis="x", color=LINE, lw=0.8)
ax2.set_axisbelow(True)
for s in ("top", "right", "bottom"):
    ax2.spines[s].set_visible(False)
ax2.spines["left"].set_color(LINE)
ax2.tick_params(colors=INK, labelsize=11.5)

# Bottom panels
panels = [
    ("What this means", 0.045,
     "Vehicle fuels rose 27.9% in a year and household energy 7.9%, with actual\n"
     "rents up 4.1%. Services inflation is 3.7% and core CPI 2.7%, so pressure is\n"
     "broad, not one item: the median division rose 3.7%. Since November 2019\n"
     "housing, water and fuels are up 47.0% and food 39.9%, even though food\n"
     "inflation has now cooled. Budgets feel the price level, not just the rate."),
    ("Limitations", 0.525,
     "CPI is not seasonally adjusted, so one-month moves need care; the three-\n"
     "month average rate is 3.6% (Sep to Nov). Rates here are calculated from\n"
     "index levels published to one decimal place, which puts core CPI at 2.7%\n"
     "against the published 2.8%. Division contributions sum to 3.54 pp, with\n"
     "rounding making up the rest. CPI excludes owner occupiers' housing costs."),
]
for title, x, body in panels:
    box = FancyBboxPatch((x, 0.085), 0.43, 0.205,
                         boxstyle="round,pad=0.004,rounding_size=0.012",
                         transform=fig.transFigure, facecolor=CARD,
                         edgecolor=LINE, linewidth=1.2)
    fig.patches.append(box)
    fig.text(x + 0.018, 0.252, title, fontsize=15.5, color=BURGUNDY,
             fontweight="bold")
    fig.text(x + 0.018, 0.228, body, fontsize=12.8, color=INK, va="top",
             linespacing=1.45)

fig.text(0.045, 0.038, "Analysis by Emmanuel Chukwukereuba", fontsize=14,
         color=INK, fontweight="bold")
fig.text(0.955, 0.038, "CLE", fontsize=15, color=BURGUNDY, fontweight="bold",
         ha="right")

fig.savefig(ROOT / "dashboard.png", facecolor=CREAM)
print("saved", ROOT / "dashboard.png")
