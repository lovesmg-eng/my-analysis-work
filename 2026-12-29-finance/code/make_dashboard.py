"""Dashboard: UK public sector finances, November 2026."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE / "data/clean/kpis.json").read_text())
df = pd.read_csv(BASE / "data/clean/ons_public_sector_finances_monthly.csv",
                 parse_dates=["month"], index_col="month")

CREAM, INK, BURG, GOLD, SLATE, TEAL = "#FAF6EE", "#23201B", "#7A1F2B", "#C08A2D", "#5A6470", "#1F5C57"
plt.rcParams["font.family"] = "DejaVu Sans"

fig = plt.figure(figsize=(16, 11.5), dpi=150)
fig.patch.set_facecolor(CREAM)

# Header
fig.text(0.045, 0.955, "UK public finances: borrowing fell, day-to-day deficit did not",
         fontsize=27, weight="bold", color=INK, va="top")
fig.text(0.045, 0.918,
         "November 2026 in detail, financial year April to November 2026  |  "
         "Dataset source: ONS Public sector finances time series (PUSF), released 22 December 2026",
         fontsize=13.5, color=SLATE, va="top")
fig.add_artist(plt.Line2D([0.045, 0.955], [0.895, 0.895], color=GOLD, lw=3,
                          transform=fig.transFigure))

# KPI cards
cards = [
    ("Borrowing, Nov 2026", "£8.7bn", "11.5% lower than Nov 2025\n(£9.8bn)"),
    ("Day-to-day deficit, Nov", "£9.2bn", "177% higher than Nov 2025\n(£3.3bn)"),
    ("Borrowing, Apr to Nov", "£117.1bn", "8.4% lower than a year earlier"),
    ("Net debt, end Nov", "£3,063.5bn", "95.8% of GDP, up 1.3 points\nyear on year"),
]
for i, (label, value, note) in enumerate(cards):
    x = 0.045 + i * 0.2325
    box = FancyBboxPatch((x, 0.755), 0.215, 0.115,
                         boxstyle="round,pad=0.006,rounding_size=0.012",
                         facecolor="white", edgecolor="#E3D9C6", lw=1.2,
                         transform=fig.transFigure, figure=fig)
    fig.add_artist(box)
    fig.text(x + 0.014, 0.852, label, fontsize=12.5, color=SLATE, va="top")
    fig.text(x + 0.014, 0.828, value, fontsize=25, weight="bold",
             color=BURG if i in (1, 3) else TEAL, va="top")
    fig.text(x + 0.014, 0.788, note, fontsize=11.5, color=INK, va="top", linespacing=1.35)

# Chart 1: November decomposition
ax1 = fig.add_axes([0.065, 0.42, 0.40, 0.27])
ax1.set_facecolor(CREAM)
cats = ["Nov 2025", "Nov 2026"]
curr = [3.33, 9.22]
inv = [6.48, -0.55]
ax1.bar(cats, curr, color=BURG, width=0.52, label="Current budget deficit (day-to-day)")
ax1.bar([cats[0]], [inv[0]], bottom=[curr[0]], color=GOLD, width=0.52, label="Net investment")
# Negative net investment in Nov 2026: gold segment from borrowing total up to the deficit
ax1.bar([cats[1]], [curr[1] - 8.68], bottom=[8.68], color=GOLD, width=0.52)
for i, total in enumerate([9.81, 9.22]):
    ax1.annotate(f"Borrowing £{[9.8, 8.7][i]:.1f}bn", (i, total), textcoords="offset points",
                 xytext=(0, 8), ha="center", fontsize=12, weight="bold", color=INK)
ax1.annotate("£9.2bn", (1, 4.6), ha="center", fontsize=12, color="white", weight="bold")
ax1.annotate("net investment -£0.5bn", (1, 10.6), ha="center", va="center", fontsize=10.5, color=SLATE)
ax1.set_title("Why November borrowing fell: investment, not day-to-day spending",
              fontsize=14, weight="bold", color=INK, loc="left", pad=12)
ax1.set_ylabel("£ billion", fontsize=11, color=SLATE)
ax1.set_ylim(0, 12.5)
ax1.legend(frameon=False, fontsize=10.5, loc="upper left", bbox_to_anchor=(-0.02, -0.14))
for s in ("top", "right"):
    ax1.spines[s].set_visible(False)
ax1.tick_params(labelsize=12)
ax1.grid(axis="y", color="#E3D9C6", lw=0.8)
ax1.set_axisbelow(True)

# Chart 2: debt % of GDP
ax2 = fig.add_axes([0.56, 0.42, 0.395, 0.27])
ax2.set_facecolor(CREAM)
debt = df.loc["2019-01-01":"2026-11-01", "net_debt_pct_gdp"]
ax2.plot(debt.index, debt.values, color=BURG, lw=2.6)
ax2.fill_between(debt.index, debt.values, 78, color=BURG, alpha=0.10)
ax2.annotate("95.8% of GDP\nNov 2026", (debt.index[-1], 95.8),
             xytext=(-118, -6), textcoords="offset points", fontsize=12,
             weight="bold", color=BURG,
             arrowprops=dict(arrowstyle="-", color=BURG, lw=1.2))
ax2.annotate("83.9%\nDec 2019", (pd.Timestamp("2019-12-01"), 83.9),
             xytext=(4, -34), textcoords="offset points", fontsize=10.5, color=SLATE)
ax2.set_title("Net debt is still rising as a share of the economy",
              fontsize=14, weight="bold", color=INK, loc="left", pad=12)
ax2.set_ylabel("% of GDP", fontsize=11, color=SLATE)
ax2.set_ylim(78, 101)
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)
ax2.tick_params(labelsize=11)
ax2.grid(axis="y", color="#E3D9C6", lw=0.8)
ax2.set_axisbelow(True)

# Findings / limitations
fig.text(0.045, 0.325, "What the figures show", fontsize=15, weight="bold", color=INK, va="top")
findings = (
    "•  November borrowing was reduced by a £5.9bn accounting entry for the student loan repayment threshold freeze.\n"
    "    Without it, borrowing would have been about £14.6bn, higher than a year earlier. It brought no extra cash in.\n"
    "•  April to November receipts rose 6.1% to £815.7bn, faster than current expenditure at 5.1% (£846.2bn),\n"
    "    so borrowing for the year so far is 8.4% lower.\n"
    "•  Interest is the pressure point: £99.7bn paid April to November, 12.2% of receipts (11.9% a year earlier).\n"
    "    Central government interest excluding the index-linked uplift rose 16.6%.\n"
    "•  Cash still had to be raised: the central government net cash requirement was £23.4bn in November, up 72.7%\n"
    "    year on year, and £128.5bn April to November, up 4.2% despite lower borrowing."
)
fig.text(0.045, 0.298, findings, fontsize=12.3, color=INK, va="top", wrap=True,
         linespacing=1.5)

fig.text(0.045, 0.128, "Limitations", fontsize=13, weight="bold", color=INK, va="top")
fig.text(0.045, 0.104,
         "November figures are provisional and revised in later releases. Monthly debt interest is volatile because index-linked gilts "
         "move with inflation.\nThe £5.9bn student loan entry is an estimate of higher future repayments, not cash received, and its balance sheet "
         "effect is not yet recorded.",
         fontsize=11.3, color=SLATE, va="top", linespacing=1.45)

fig.add_artist(plt.Line2D([0.045, 0.955], [0.045, 0.045], color="#E3D9C6", lw=1.2,
                          transform=fig.transFigure))
fig.text(0.045, 0.032, "Dataset source: ONS Public sector finances (PUSF), November 2026  |  "
                       "Analysis by Emmanuel Chukwukereuba",
         fontsize=12, color=SLATE, va="top")
fig.text(0.955, 0.032, "CLE", fontsize=14, weight="bold", color=BURG, va="top", ha="right")

fig.savefig(BASE / "dashboard.png", facecolor=CREAM)
print("saved", BASE / "dashboard.png")
