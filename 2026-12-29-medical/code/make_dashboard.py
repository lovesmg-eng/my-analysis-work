"""Dashboard: NHS acute discharge delays, England, November 2026."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

BASE = Path(__file__).resolve().parents[1]
CLEAN = BASE / "data/clean"
k = json.loads((CLEAN / "kpis.json").read_text())

INK = "#17352e"
TEAL = "#0e7c6b"
TEAL_D = "#0a5c50"
AMBER = "#d98a1f"
RED = "#b3402e"
GREY = "#5c6b66"
BG = "#f7f5ef"
CARD = "#ffffff"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(BG)

# Header
fig.text(0.045, 0.965, "NHS HOSPITAL DISCHARGE DELAYS", fontsize=17,
         fontweight="bold", color=TEAL_D)
fig.text(0.045, 0.918, "14,108 patients a day were fit\nto leave. They were still in a bed.",
         fontsize=37, fontweight="bold", color=INK, va="top", linespacing=1.15)
fig.text(0.045, 0.852,
         "Dataset source: NHS England Acute Discharge Situation Report dataset  |  "
         "England, November 2026 (daily returns, type 1 acute trusts)",
         fontsize=13.5, color=GREY)
fig.add_artist(Rectangle((0.045, 0.842), 0.91, 0.004, transform=fig.transFigure,
                         facecolor=TEAL, edgecolor="none"))

# KPI cards
cards = [
    ("59.1%", "of patients no longer meeting\nthe criteria to reside were\nstill in hospital that day", RED),
    ("423,224", "delayed bed days in\nNovember, costed at\n£237.9 million in the dataset", INK),
    ("16.0 days", "average delay for Pathway 3\n(new care home or hospice\nadmission)", AMBER),
    ("+7.0%", "rise in patients remaining\nvs November 2025\n(13,179 a day)", TEAL_D),
]
for i, (big, small, colour) in enumerate(cards):
    x = 0.045 + i * 0.2325
    fig.add_artist(FancyBboxPatch((x, 0.738), 0.215, 0.088,
                                  boxstyle="round,pad=0.004,rounding_size=0.008",
                                  transform=fig.transFigure, facecolor=CARD,
                                  edgecolor="#ddd8cb"))
    fig.add_artist(Rectangle((x + 0.006, 0.746), 0.007, 0.072,
                             transform=fig.transFigure, facecolor=colour, edgecolor="none"))
    fig.text(x + 0.022, 0.812, big, fontsize=27, fontweight="bold", color=INK, va="top")
    fig.text(x + 0.022, 0.776, small, fontsize=11.5, color=INK, va="top", linespacing=1.35)


def style(ax):
    ax.set_facecolor(BG)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#b9beb9")
    ax.tick_params(labelsize=11.5, colors=INK)
    ax.grid(axis="x", color="#e2ded2", linewidth=0.8)
    ax.set_axisbelow(True)


# Pathway average delay + share of delayed days
fig.text(0.045, 0.712, "The longer the pathway, the longer the wait", fontsize=19,
         fontweight="bold", color=INK)
fig.text(0.045, 0.692, "Average delay in days, patients delayed one or more nights, November 2026",
         fontsize=12, color=GREY)
ax = fig.add_axes([0.235, 0.548, 0.70, 0.128])
labels = ["Pathway 0\nno new care", "Pathway 1\nhome with support",
          "Pathway 2\nrehab bed", "Pathway 3\nnew care home"]
avgs = [3.2, 6.4, 9.4, 16.0]
shares = ["23% of delayed days", "39% of delayed days",
          "18% of delayed days", "20% of delayed days"]
colours = [TEAL, "#2e9e8b", AMBER, RED]
bars = ax.barh(labels[::-1], avgs[::-1], color=colours[::-1], height=0.58)
for bar, v, s in zip(bars, avgs[::-1], shares[::-1]):
    ax.text(v + 0.35, bar.get_y() + bar.get_height() / 2, f"{v:.1f} days   {s}",
            va="center", fontsize=12.5, fontweight="bold", color=INK)
ax.set_xlim(0, 23)
ax.set_xlabel("average days delayed", fontsize=11.5, color=GREY)
style(ax)

# Two panels: delay reasons + regions
fig.text(0.045, 0.505, "Why patients with a 7+ day stay were still waiting", fontsize=17,
         fontweight="bold", color=INK)
fig.text(0.045, 0.487, "Share of patients by delay reason group, daily average", fontsize=11.5, color=GREY)
ax2 = fig.add_axes([0.205, 0.362, 0.27, 0.112])
cats = ["Capacity", "Interface\nprocess", "Hospital\nprocess", "Care transfer\nhub process", "Wellbeing\nconcerns"]
vals = [30.8, 30.4, 20.1, 13.1, 5.6]
bars = ax2.barh(cats[::-1], vals[::-1], color=[GREY, TEAL_D, AMBER, TEAL, "#8fb8ad"][::-1], height=0.6)
for bar, v in zip(bars, vals[::-1]):
    ax2.text(v + 0.7, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%",
             va="center", fontsize=11.5, fontweight="bold", color=INK)
ax2.set_xlim(0, 38)
style(ax2)

fig.text(0.545, 0.505, "Remaining in hospital, by region", fontsize=17,
         fontweight="bold", color=INK)
fig.text(0.545, 0.487, "Share of patients fit to leave still in a bed that day", fontsize=11.5, color=GREY)
ax3 = fig.add_axes([0.715, 0.362, 0.20, 0.112])
regions = ["London", "South West", "North West", "South East",
           "North East and Yorkshire", "Midlands", "East of England"]
rvals = [64.5, 63.0, 62.8, 61.7, 60.6, 51.3, 47.7]
bars = ax3.barh(regions[::-1], rvals[::-1],
                color=[TEAL if v < 55 else RED if v > 63 else AMBER for v in rvals[::-1]], height=0.6)
for bar, v in zip(bars, rvals[::-1]):
    ax3.text(v + 1, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%",
             va="center", fontsize=11, fontweight="bold", color=INK)
ax3.set_xlim(0, 78)
ax3.axvline(59.1, color=INK, linestyle="--", linewidth=1.1)
ax3.text(59.1, 6.85, "England 59.1%", fontsize=10.5, color=INK, ha="center")
style(ax3)

# Trend + weekend
fig.text(0.045, 0.322, "Patients remaining each day: highest in a year",
         fontsize=17, fontweight="bold", color=INK)
ts = pd.read_csv(CLEAN / "timeseries_monthly_remaining.csv", index_col=0)
recent = ts.loc["2025-10":"2026-11"]
ax4 = fig.add_axes([0.065, 0.205, 0.52, 0.098])
ax4.set_facecolor(BG)
ax4.plot(range(len(recent)), recent["mean"].values, color=TEAL_D, linewidth=2.6, marker="o", markersize=5)
ax4.fill_between(range(len(recent)), recent["mean"].values, 12500, color=TEAL, alpha=0.13)
labels_m = ["Oct 25", "Nov", "Dec", "Jan 26", "Feb", "Mar", "Apr", "May",
            "Jun", "Jul", "Aug", "Sep", "Oct", "Nov 26"]
ax4.set_xticks(range(len(recent)))
ax4.set_xticklabels(labels_m, fontsize=10.5)
ax4.set_ylim(12500, 14500)
ax4.annotate("14,108", (len(recent) - 1, recent["mean"].iloc[-1]),
             textcoords="offset points", xytext=(-8, 10), fontsize=13,
             fontweight="bold", color=RED)
ax4.grid(axis="y", color="#e2ded2", linewidth=0.8)
for s in ["top", "right"]:
    ax4.spines[s].set_visible(False)
ax4.tick_params(labelsize=11, colors=INK)

fig.text(0.645, 0.322, "Weekends slow discharge", fontsize=17, fontweight="bold", color=INK)
fig.text(0.645, 0.288,
         "Discharges of patients fit to leave\naveraged 11,072 on weekdays and\n6,746 at weekends, 39% lower.\n\n"
         "The single biggest delay reason was\nwaiting for confirmation of care\nneeds and pathway, about 1,095\npatients a day.",
         fontsize=13, color=INK, va="top", linespacing=1.45)

# Findings, limitations, recommendation
fig.text(0.045, 0.172, "What stands out", fontsize=18, fontweight="bold", color=INK)
fig.text(0.045, 0.152,
         "Pathway 1, going home with new support, is only 37% of delayed patients but 39% of all delayed days, the largest block.\n"
         "Pathway 3 is the opposite problem: just 8% of delayed patients, yet 20% of delayed days, because a new care home\n"
         "placement takes 18.5 days on average. Even Pathway 0, where no new care is needed, still waits 3.2 days.",
         fontsize=13.5, color=INK, va="top", linespacing=1.5)
fig.text(0.045, 0.088,
         "Limitations: daily sitrep returns are unvalidated management information from type 1 acute trusts, adults only.\n"
         "The costed delayed bed day total (423,224) uses a different count from pathway days delayed (298,763), so the\n"
         "two should not be mixed. Regional and provider comparisons are not adjusted for case mix or local services.",
         fontsize=11.5, color=GREY, va="top", linespacing=1.45)
fig.text(0.045, 0.056,
         "Recommendation: clear the care needs and pathway confirmation step first, and protect weekend discharge\n"
         "capacity for Pathway 1, where the delayed days are concentrated.",
         fontsize=13, color=INK, va="top", linespacing=1.45)

fig.add_artist(Rectangle((0.045, 0.026), 0.91, 0.004, transform=fig.transFigure,
                         facecolor=AMBER, edgecolor="none"))
fig.text(0.045, 0.010, "Analysis by Emmanuel Chukwukereuba", fontsize=14,
         fontweight="bold", color=INK)
fig.text(0.955, 0.010, "CLE", fontsize=15, fontweight="bold", color=TEAL_D, ha="right")

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print("saved", BASE / "dashboard.png")
