"""Dashboard: UK unsecured consumer credit risk, October 2026."""
import csv
import json
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
k = json.loads((CLEAN / "kpis.json").read_text())
monthly = list(csv.DictReader(open(CLEAN / "consumer_credit_monthly.csv")))
ccs = list(csv.DictReader(open(CLEAN / "credit_conditions_survey.csv")))

BG = "#faf6f0"
INK = "#2b2135"
PLUM = "#5b2a5e"
AMBER = "#d98a1f"
TEAL = "#1f7a6d"
RED = "#b3402e"
GREY = "#6f6472"
CARD = "#ffffff"

fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(BG)

def box(x, y, w, h, fc=CARD, ec="#e3d8c8", r=0.012):
    fig.patches.append(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
        transform=fig.transFigure, fc=fc, ec=ec, lw=1.2, zorder=1))

def text(x, y, s, size=15, color=INK, weight="normal", ha="left", va="top",
         style="normal"):
    fig.text(x, y, s, fontsize=size, color=color, fontweight=weight,
             ha=ha, va=va, style=style, zorder=5, linespacing=1.35)

# Header
text(0.045, 0.978, "UK unsecured credit risk assessment", 34, PLUM, "bold")
text(0.045, 0.950, "Borrowing is growing near 10% a year, and card defaults "
                    "are still rising", 19, INK)
text(0.045, 0.930, "Dataset source: Bank of England Money and Credit and "
                    "Effective Rates, October 2026 (30 November 2026);\n"
                    "Credit Conditions Survey 2026 Q3; quarterly write-offs "
                    "to Q3 2026", 12.5, GREY)
# risk badge
box(0.815, 0.938, 0.14, 0.045, fc=RED, ec=RED)
text(0.885, 0.968, "RISK: AMBER-RED", 15, "white", "bold", ha="center")
text(0.885, 0.948, "elevated and rising", 11, "white", ha="center")

# KPI cards
kpis = [
    ("£262.6bn", "consumer credit owed\n(excl. student loans)"),
    ("9.8%", "annual growth, sixth\nmonth at 9% or more"),
    ("£84.1bn", "on credit cards, up\n13.0% in a year"),
    ("21.48%", "average rate on\ninterest-charging cards"),
    ("£1.46bn", "card write-offs in a year,\nup 28.8%"),
]
for i, (value, label) in enumerate(kpis):
    x = 0.045 + i * 0.184
    box(x, 0.832, 0.172, 0.068)
    text(x + 0.086, 0.892, value, 24, PLUM if i != 4 else RED, "bold",
         ha="center")
    text(x + 0.086, 0.865, label, 11.5, GREY, ha="center")

# Chart 1: balances
box(0.045, 0.585, 0.545, 0.245)
text(0.065, 0.818, "Balances keep setting records", 17, INK, "bold")
text(0.065, 0.798, "£ billion outstanding, seasonally adjusted", 12, GREY)
ax = fig.add_axes([0.085, 0.605, 0.475, 0.175])
rows = [r for r in monthly if r["date"] >= "2019-01-01"]
dates = [date.fromisoformat(r["date"]) for r in rows]
total = [float(r["consumer_credit_bn"]) for r in rows]
card = [float(r["credit_card_bn"]) for r in rows]
ax.fill_between(dates, total, color=PLUM, alpha=0.16)
ax.plot(dates, total, color=PLUM, lw=2.6, label="All consumer credit")
ax.plot(dates, card, color=AMBER, lw=2.6, label="Credit cards")
ax.annotate("£262.6bn", (dates[-1], total[-1]), xytext=(-58, 8),
            textcoords="offset points", fontsize=12, fontweight="bold",
            color=PLUM)
ax.annotate("£84.1bn", (dates[-1], card[-1]), xytext=(-58, -18),
            textcoords="offset points", fontsize=12, fontweight="bold",
            color="#a8640f")
ax.set_zorder(3)
ax.patch.set_alpha(0)
ax.set_ylim(50, 285)
ax.grid(axis="y", color="#e8dfd2", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cbbfae")
ax.tick_params(labelsize=10.5, colors=GREY)
ax.legend(frameon=False, fontsize=11, loc="upper left")

# Chart 2: CCS defaults
box(0.615, 0.585, 0.34, 0.245)
text(0.635, 0.818, "Lenders report rising defaults", 17, INK, "bold")
text(0.635, 0.798, "Net balance of lenders reporting higher\ndefault rates (survey, not a default rate)",
     11.5, GREY)
ax2 = fig.add_axes([0.655, 0.605, 0.275, 0.150])
q = [r["quarter"].replace("20", "'", 1) for r in ccs]
card_def = [float(r["credit_card_defaults_past"]) for r in ccs]
other_def = [float(r["other_unsecured_defaults_past"]) for r in ccs]
xpos = range(len(q))
ax2.bar([x - 0.2 for x in xpos], card_def, width=0.4, color=RED,
        label="Credit cards")
ax2.bar([x + 0.2 for x in xpos], other_def, width=0.4, color=TEAL,
        label="Other unsecured")
ax2.set_zorder(3)
ax2.patch.set_alpha(0)
ax2.axhline(0, color=GREY, lw=0.9)
ax2.set_xticks(list(xpos))
ax2.set_xticklabels(q, fontsize=9.5)
ax2.grid(axis="y", color="#e8dfd2", lw=0.8)
ax2.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax2.spines[s].set_visible(False)
ax2.spines["bottom"].set_color("#cbbfae")
ax2.tick_params(labelsize=10, colors=GREY)
ax2.legend(frameon=False, fontsize=10, loc="upper left")
ax2.annotate("+25.7", (5 - 0.2, 25.7), xytext=(-14, 5),
             textcoords="offset points", fontsize=11, fontweight="bold",
             color=RED)

# Chart 3: reconciliation
box(0.045, 0.345, 0.545, 0.225)
text(0.065, 0.558, "Why balances rose less than borrowing", 17, INK, "bold")
text(0.065, 0.538, "12 months to October 2026, £ billion. The gap is "
                    "write-offs,\nloan sales and other adjustments removing "
                    "balances.", 11.5, GREY)
ax3 = fig.add_axes([0.085, 0.365, 0.475, 0.125])
labels = ["Net borrowing\n(all)", "Rise in balances\n(all)", "Removed /\nadjusted (all)",
          "Net card\nborrowing", "Rise in card\nbalances", "Removed /\nadjusted (cards)"]
vals = [23.7, 18.0, 5.7, 9.8, 7.0, 2.8]
cols = [PLUM, "#9a7ba3", RED, AMBER, "#e8b96a", RED]
bars = ax3.bar(labels, vals, color=cols, width=0.62)
for b, v in zip(bars, vals):
    ax3.annotate(f"£{v:.1f}bn", (b.get_x() + b.get_width() / 2, v),
                 xytext=(0, 4), textcoords="offset points", ha="center",
                 fontsize=11, fontweight="bold", color=INK)
ax3.set_zorder(3)
ax3.patch.set_alpha(0)
ax3.set_ylim(0, 27)
ax3.grid(axis="y", color="#e8dfd2", lw=0.8)
ax3.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax3.spines[s].set_visible(False)
ax3.spines["bottom"].set_color("#cbbfae")
ax3.tick_params(labelsize=9.5, colors=GREY)

# Findings panel
box(0.615, 0.345, 0.34, 0.225, fc="#f3e9f4", ec="#d9c4de")
text(0.635, 0.558, "What the numbers say", 17, PLUM, "bold")
findings = (
    "• Net borrowing averaged £2.0bn a month in\n"
    "  2026, against £1.1bn in 2019. Cards supplied\n"
    "  39% of the £18.0bn rise in balances.\n"
    "• About 40% of card balances bear interest,\n"
    "  roughly £33bn, costing about £7.1bn a year\n"
    "  at the 21.48% average rate.\n"
    "• Card write-offs were 1.81% of average card\n"
    "  balances, over four times the 0.42% rate on\n"
    "  other consumer credit.\n"
    "• Lenders expect card defaults to rise again\n"
    "  in Q4 (+23.1), while other unsecured\n"
    "  defaults ease (-7.8)."
)
text(0.635, 0.535, findings, 12.3, INK)

# Methodology, limitations, recommendation
box(0.045, 0.075, 0.91, 0.255)
text(0.065, 0.318, "Method and limitations", 16, INK, "bold")
method = (
    "KPIs: balances and card share, annual growth, net borrowing, effective card rate, implied interest-bearing share (composite rate 8.49% divided by\n"
    "interest-charging rate 21.48%), write-offs as a share of average balances, and lender default balances. Growth rates and shares were calculated\n"
    "from the series levels and flows; published growth (9.8% all consumer credit, 13.0% cards) is transactions-based, so it exceeds the 7.4% and 9.1%\n"
    "rises in balance levels because write-offs and adjustments remove balances.\n"
    "Limitations: totals hide who holds the debt; the interest-bearing share is an approximation from two average rates; write-offs cover banks and\n"
    "building societies and lag arrears; survey balances show direction reported by lenders, not the share of borrowers defaulting; October predates\n"
    "the November Bank Rate rise to 4%."
)
text(0.065, 0.295, method, 12.2, INK)
text(0.065, 0.155, "Risk view", 16, RED, "bold")
risk = (
    "AMBER-RED. Credit is expanding at close to 10% a year into a 21.5% card rate, defaults have risen for six quarters in lender reports, and\n"
    "write-offs are climbing. The offset is that other unsecured defaults are expected to ease and losses given default are stable. Watch the Q4\n"
    "survey on 14 January and November borrowing on 5 January: if card growth stays above 12% while defaults rise again, move to RED."
)
text(0.065, 0.132, risk, 12.2, INK)

text(0.045, 0.038, "Analysis by Emmanuel Chukwukereuba", 14, PLUM, "bold")
text(0.955, 0.038, "CLE", 16, AMBER, "bold", ha="right")

fig.savefig(ROOT / "dashboard.png", facecolor=BG)
print(ROOT / "dashboard.png")
