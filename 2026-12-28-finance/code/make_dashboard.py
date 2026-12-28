"""Dashboard: UK household borrowing, Bank of England data to October 2026."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
kpis = json.loads((BASE / "data/clean/kpis.json").read_text())
df = pd.read_csv(BASE / "data/clean/boe_monthly_clean.csv", parse_dates=["date"])
recent = df[df["date"] >= "2025-01-01"].copy()
recent["avg6"] = df["approvals_purchase"].rolling(6).mean().loc[recent.index]

NAVY, TEAL, GOLD, INK, GREY, BG = "#0B2545", "#0E7C7B", "#C9A227", "#1A1A1A", "#5A6B7B", "#F4F6F8"
fig = plt.figure(figsize=(16, 11.5), dpi=150)
fig.patch.set_facecolor(BG)

# Header
fig.text(0.04, 0.955, "UK Household Borrowing: Rates Rose While Bank Rate Stood Still",
         fontsize=25, fontweight="bold", color=NAVY, va="top")
fig.text(0.04, 0.918,
         "Dataset source: Bank of England Money and Credit and Effective Rates series  |  "
         "Period: January 2015 to October 2026  |  Latest month: October 2026",
         fontsize=12.5, color=GREY, va="top")

cards = [
    ("House purchase approvals\nOctober 2026", "54,419", "5.1% below the prior\nsix-month average"),
    ("Change from April 2026 peak\n65,061 approvals", "-16.4%", "16.0% lower than\nOctober 2025"),
    ("Effective rate, new mortgages\nOctober 2026", "4.70%", "Up from 4.03% in March\nBank Rate: 3.75%"),
    ("Consumer credit growth\n12 months to October 2026", "9.8%", "Up from 8.2% in\nDecember 2025"),
]
for i, (label, value, note) in enumerate(cards):
    x = 0.04 + i * 0.2375
    box = FancyBboxPatch((x, 0.755), 0.2175, 0.125, boxstyle="round,pad=0.004,rounding_size=0.012",
                         facecolor="white", edgecolor="#D7DEE6", transform=fig.transFigure)
    fig.add_artist(box)
    fig.text(x + 0.014, 0.862, label, fontsize=11, color=GREY, va="top", linespacing=1.35)
    fig.text(x + 0.014, 0.812, value, fontsize=27, fontweight="bold", color=NAVY, va="top")
    fig.text(x + 0.108, 0.812, note, fontsize=10.5, color=TEAL, va="top", linespacing=1.35)

# Chart 1: approvals
ax1 = fig.add_axes([0.055, 0.435, 0.42, 0.27])
ax1.set_facecolor("white")
ax1.bar(recent["date"], recent["approvals_purchase"] / 1000, width=22, color=TEAL, alpha=0.85,
        label="Monthly approvals")
ax1.plot(recent["date"], recent["avg6"] / 1000, color=GOLD, lw=2.4, label="Six-month average")
ax1.set_title("Mortgage approvals for house purchase (thousands, seasonally adjusted)",
              fontsize=12.5, color=NAVY, loc="left", fontweight="bold")
ax1.tick_params(labelsize=10, colors=GREY)
ax1.set_ylim(45, 70)
ax1.grid(axis="y", color="#E3E9EF", lw=0.8)
ax1.set_axisbelow(True)
for s in ax1.spines.values():
    s.set_color("#D7DEE6")
ax1.legend(fontsize=10, frameon=False, loc="lower left")
ax1.annotate("Apr 2026: 65.1k", xy=(pd.Timestamp("2026-04-30"), 65.06),
             xytext=(pd.Timestamp("2025-06-01"), 67.5), fontsize=10.5, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2))
ax1.annotate("Oct 2026: 54.4k", xy=(pd.Timestamp("2026-10-31"), 54.42),
             xytext=(pd.Timestamp("2026-02-01"), 47.5), fontsize=10.5, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2))

# Chart 2: rates
ax2 = fig.add_axes([0.545, 0.435, 0.42, 0.27])
ax2.set_facecolor("white")
ax2.plot(recent["date"], recent["rate_new_mortgages_pct"], color=NAVY, lw=2.6,
         label="New mortgages (effective rate)")
ax2.plot(recent["date"], recent["rate_stock_mortgages_pct"], color=TEAL, lw=2.2,
         label="Outstanding mortgage stock")
ax2.plot(recent["date"], recent["bank_rate_pct"], color=GOLD, lw=2.2, ls="--",
         label="Bank Rate (monthly average)")
ax2.set_title("Interest rates actually paid (%)", fontsize=12.5, color=NAVY, loc="left",
              fontweight="bold")
ax2.tick_params(labelsize=10, colors=GREY)
ax2.set_ylim(3.4, 5.0)
ax2.grid(axis="y", color="#E3E9EF", lw=0.8)
ax2.set_axisbelow(True)
for s in ax2.spines.values():
    s.set_color("#D7DEE6")
ax2.legend(fontsize=10, frameon=False, loc="upper left")
ax2.annotate("New: 4.70%", xy=(pd.Timestamp("2026-10-31"), 4.70),
             xytext=(pd.Timestamp("2026-05-15"), 4.82), fontsize=10.5, color=NAVY,
             arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2))

# Findings and limitations
fig.text(0.04, 0.385, "What the data shows", fontsize=15, fontweight="bold", color=NAVY, va="top")
findings = (
    "\u2022  Bank Rate was 3.75% in every month from January to October 2026, yet the effective rate on new mortgages rose from 4.03% in March to 4.70% in October.\n"
    "    The gap over Bank Rate widened from 28 to 95 basis points.\n"
    "\u2022  Approvals fell as new rates rose: 54,419 in October, 16.4% below the April 2026 peak and 16.0% below a year earlier. Remortgage approvals with a\n"
    "    different lender fell 13.3% in October alone, to 36,849.\n"
    "\u2022  New borrowers pay 66 basis points more than the average rate on the outstanding stock (4.70% against 4.04%), so households refinancing now\n"
    "    face a step up, not relief.\n"
    "\u2022  Unsecured borrowing is growing far faster than secured lending: consumer credit grew 9.8% over the year, while net mortgage lending was\n"
    "    \u00a33.99 billion in October, below its recent run rate."
)
fig.text(0.04, 0.352, findings, fontsize=12, color=INK, va="top", linespacing=1.55)

fig.text(0.04, 0.128, "Limitations", fontsize=13, fontweight="bold", color=NAVY, va="top")
limits = (
    "Approvals are seasonally adjusted and revised in later releases. Remortgage approvals cover switching to a different lender only, "
    "not product transfers with the same lender.\nEffective rates are averages across all new advances, so individual offers vary by deposit, "
    "term and credit profile. October 2026 is the latest month published, on 30 November 2026."
)
fig.text(0.04, 0.102, limits, fontsize=11, color=GREY, va="top", linespacing=1.5)

fig.text(0.04, 0.028, "Analysis by Emmanuel Chukwukereuba", fontsize=12.5, color=NAVY,
         fontweight="bold", va="bottom")
fig.text(0.96, 0.028, "CLE", fontsize=12.5, color=GOLD, fontweight="bold", va="bottom", ha="right")

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print("saved", BASE / "dashboard.png")
