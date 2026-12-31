"""Dashboard: UK household debt risk, Quarter 3 2026 (1800 x 1350)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
k = json.loads((ROOT / "data/clean/kpis.json").read_text())
d = pd.read_csv(ROOT / "data/clean/household_quarterly_series.csv")

GREEN, GOLD, INK, CREAM, AMBER, MUTED = (
    "#14532d", "#b8860b", "#1c2420", "#faf6ec", "#d97706", "#5b6660")

fig = plt.figure(figsize=(18, 13.5), dpi=100)
fig.patch.set_facecolor(CREAM)

# Left rail: title and risk rating
rail = fig.add_axes([0, 0, 0.235, 1]); rail.axis("off")
rail.add_patch(plt.Rectangle((0, 0), 1, 1, transform=rail.transAxes,
                             facecolor=GREEN, zorder=0))
rail.text(0.09, 0.945, "FINANCE RISK\nASSESSMENT", color=GOLD, fontsize=15,
          weight="bold", va="top", linespacing=1.35)
rail.text(0.09, 0.845, "UK household\ndebt has\nstopped falling", color="white",
          fontsize=27, weight="bold", va="top", linespacing=1.18)
rail.text(0.09, 0.615, "Debt was 117.0% of annual\ndisposable income in\nQuarter 3 2026, flat for\nthree quarters after years\nof decline.",
          color="#d9e8dc", fontsize=14.5, va="top", linespacing=1.45)
rail.add_patch(plt.Rectangle((0.09, 0.30), 0.82, 0.155,
                             transform=rail.transAxes, facecolor="white",
                             edgecolor="none"))
rail.text(0.5, 0.432, "RISK RATING", ha="center", color=MUTED, fontsize=12,
          weight="bold")
rail.text(0.5, 0.375, "AMBER", ha="center", color=AMBER, fontsize=38,
          weight="bold")
rail.text(0.5, 0.322, "Stable leverage,\nthinning buffer", ha="center",
          color=INK, fontsize=12.5, linespacing=1.3)
rail.text(0.09, 0.235, "Dataset source: ONS UK\nEconomic Accounts (UKEA),\nreleased 22 December 2026.\nPeriod: Quarter 3 2026,\nhistory from 2005.",
          color="#bcd2c1", fontsize=12, va="top", linespacing=1.45)

# KPI cards
cards = [
    ("Household debt", "£2,238bn", "+£59.2bn in a year (+2.7%)"),
    ("Debt to income", "117.0%", "116.6% a year earlier"),
    ("Interest paid", "£83.8bn", "4.38% of income, down\nfrom 4.78%"),
    ("Saving ratio", "7.9%", "8.5% a year earlier"),
]
for i, (label, value, note) in enumerate(cards):
    x = 0.265 + i * 0.182
    ax = fig.add_axes([x, 0.845, 0.168, 0.125]); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes,
                               facecolor="white", edgecolor="#ddd3b8"))
    ax.text(0.07, 0.88, label.upper(), fontsize=11, color=MUTED,
            weight="bold", va="top")
    ax.text(0.07, 0.68, value, fontsize=27, color=GREEN, weight="bold",
            va="top")
    ax.text(0.07, 0.30, note, fontsize=11.5, color=INK, va="top",
            linespacing=1.35)

# Chart 1: debt to income since 2005
ax1 = fig.add_axes([0.285, 0.475, 0.68, 0.315])
s = d[d["year"] >= 2005].copy()
s["t"] = s["year"] + (s["q"] - 1) / 4
ax1.plot(s["t"], s["debt_income_calculated_pct"], color=GREEN, lw=2.6)
ax1.fill_between(s["t"], s["debt_income_calculated_pct"], 105,
                 color=GREEN, alpha=0.10)
ax1.annotate("Peak 156.7%\n2008 Q3", (2008.5, 156.7), xytext=(2010.5, 149),
             fontsize=12, color=INK,
             arrowprops=dict(arrowstyle="-", color=MUTED))
ax1.annotate("117.0%, flat for\nthree quarters", (2026.5, 117.0),
             xytext=(2020.2, 122), fontsize=12.5, color=AMBER,
             weight="bold", arrowprops=dict(arrowstyle="-", color=AMBER))
ax1.set_ylim(105, 162); ax1.set_xlim(2005, 2027)
ax1.set_title("Household debt as a percentage of annual disposable income",
              loc="left", fontsize=16, weight="bold", color=INK, pad=10)
ax1.set_ylabel("% of income", fontsize=12)
ax1.grid(axis="y", color="#ddd3b8", lw=0.7); ax1.set_axisbelow(True)
for side in ["top", "right"]:
    ax1.spines[side].set_visible(False)
ax1.tick_params(labelsize=11.5)

# Chart 2: interest burden and saving ratio since 2015
ax2 = fig.add_axes([0.285, 0.155, 0.40, 0.255])
s2 = d[d["year"] >= 2015].copy()
s2["t"] = s2["year"] + (s2["q"] - 1) / 4
ax2.plot(s2["t"], s2["interest_burden_pct_income"], color=AMBER, lw=2.5,
         label="Interest paid, % of income")
ax2.plot(s2["t"], s2["saving_ratio_pct"], color=GREEN, lw=2.5,
         label="Saving ratio, %")
ax2.set_title("Cheaper debt service, smaller saving buffer", loc="left",
              fontsize=15, weight="bold", color=INK, pad=10)
ax2.grid(axis="y", color="#ddd3b8", lw=0.7); ax2.set_axisbelow(True)
for side in ["top", "right"]:
    ax2.spines[side].set_visible(False)
ax2.tick_params(labelsize=11)
ax2.legend(fontsize=10.5, frameon=False, loc="upper left")

# Stress test panel
ax3 = fig.add_axes([0.715, 0.155, 0.25, 0.255]); ax3.axis("off")
ax3.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax3.transAxes,
                            facecolor="#fdf0dd", edgecolor=AMBER))
ax3.text(0.07, 0.93, "STRESS TEST", fontsize=12, weight="bold",
         color=AMBER, va="top")
ax3.text(0.07, 0.80, "If the average rate on\nthe whole loan stock\nrose by 1 point:", fontsize=13,
         color=INK, va="top", linespacing=1.4)
ax3.text(0.07, 0.47, "+£22.4bn a year", fontsize=21, weight="bold",
         color=INK, va="top")
ax3.text(0.07, 0.30, "That is 1.17% of income.\nWith no change in spending,\nthe saving ratio would fall\nfrom 7.9% to about 6.7%.",
         fontsize=12.5, color=INK, va="top", linespacing=1.45)

fig.text(0.265, 0.118,
         "What supports the rating: deposits of £2,332bn cover 104% of household debt, households received £9.8bn more interest than they paid\n"
         "over the year, and the sector was a net lender at 1.8% of GDP. What holds it at amber: debt grew 2.7% against income growth of\n"
         "2.3%, and only 3.2 points of the 7.9% saving ratio came from non-pension saving.",
         fontsize=12.5, color=INK, va="top", linespacing=1.5)
fig.text(0.265, 0.052,
         "Method: debt divided by four-quarter disposable income; interest burden is four-quarter interest paid over the same income.\n"
         "Limitations: sector totals hide distribution, so indebted households may hold few of the deposits. Figures are revised each release.",
         fontsize=11, color=MUTED, va="top", linespacing=1.5)
fig.text(0.265, 0.012, "Analysis by Emmanuel Chukwukereuba", fontsize=12,
         weight="bold", color=GREEN)
fig.text(0.965, 0.012, "CLE", fontsize=13, weight="bold", color=GOLD,
         ha="right")

fig.savefig(ROOT / "dashboard.png", facecolor=CREAM)
print("dashboard.png written")
