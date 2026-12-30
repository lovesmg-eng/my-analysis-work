"""Dashboard: UK house prices, October 2026. Reads data/clean outputs only."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
CLEAN = BASE / "data" / "clean"
k = json.loads((CLEAN / "kpis.json").read_text())
places = pd.read_csv(CLEAN / "nations_and_regions_oct2026.csv")
types = pd.read_csv(CLEAN / "property_types_uk_oct2026.csv")
monthly = pd.read_csv(CLEAN / "uk_monthly_jan2023_oct2026.csv", parse_dates=["Date"])

GREEN, GOLD, CREAM, INK, MUTED, RED = "#14532d", "#c9a227", "#faf6ec", "#1c2420", "#5c665f", "#b3402e"
plt.rcParams["font.family"] = "DejaVu Sans"

fig = plt.figure(figsize=(16, 11.5), dpi=150)
fig.patch.set_facecolor(CREAM)

# Header
fig.add_axes([0, 0.885, 1, 0.115]).axis("off")
header = fig.axes[-1]
header.add_patch(plt.Rectangle((0, 0), 1, 1, transform=header.transAxes, color=GREEN, zorder=0))
header.text(0.035, 0.78, "FINANCE  ·  UK HOUSE PRICES", color=GOLD, fontsize=13,
            fontweight="bold", transform=header.transAxes)
header.text(0.035, 0.30, "Up 1.1% nationally. Down in London, the South East and for flats.",
            color="white", fontsize=25, fontweight="bold", family="DejaVu Serif",
            transform=header.transAxes)
header.text(0.965, 0.78, "October 2026", color="white", fontsize=14, ha="right",
            transform=header.transAxes)
header.text(0.965, 0.30, "12 months to Oct 2026", color="#d8e4d8", fontsize=11.5,
            ha="right", transform=header.transAxes)
fig.text(0.035, 0.862,
         "Dataset source: UK House Price Index full file, October 2026 "
         "(HM Land Registry, ONS, Registers of Scotland, LPS; published 16 December 2026)",
         fontsize=11, color=MUTED)

# KPI cards
cards = [
    ("UK AVERAGE PRICE", "£272,566", "+1.1% in a year  (+£2,883)"),
    ("SINCE THE AUGUST PEAK", "−0.7%", "£1,894 below £274,460; −0.3% in October"),
    ("LOCAL AREAS FALLING", "115 of 360", "31.9% of local authorities down year on year"),
    ("LONDON", "−3.8%", "£536,220, down £21,102 in a year"),
]
for i, (label, value, note) in enumerate(cards):
    x = 0.035 + i * 0.2375
    ax = fig.add_axes([x, 0.735, 0.2225, 0.105]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, transform=ax.transAxes, facecolor="white",
                                edgecolor="#e3dcc8", boxstyle="round,pad=0.012,rounding_size=0.03"))
    ax.add_patch(plt.Rectangle((0, 0.92), 1, 0.08, transform=ax.transAxes, color=GOLD))
    ax.text(0.06, 0.72, label, fontsize=10.5, color=MUTED, fontweight="bold", transform=ax.transAxes)
    ax.text(0.06, 0.36, value, fontsize=25, color=GREEN, fontweight="bold",
            family="DejaVu Serif", transform=ax.transAxes)
    ax.text(0.06, 0.10, note, fontsize=10, color=INK, transform=ax.transAxes)

# Left: UK monthly price
ax = fig.add_axes([0.055, 0.415, 0.42, 0.27])
ax.set_facecolor(CREAM)
ax.plot(monthly.Date, monthly.AveragePrice / 1000, color=GREEN, lw=2.6)
ax.fill_between(monthly.Date, monthly.AveragePrice / 1000, 245, color=GREEN, alpha=0.10)
peak = monthly.loc[monthly.AveragePrice.idxmax()]
last = monthly.iloc[-1]
ax.scatter([peak.Date, last.Date], [peak.AveragePrice / 1000, last.AveragePrice / 1000],
           color=[GOLD, RED], s=55, zorder=5)
ax.annotate("Peak: £274,460\nAug 2026", (peak.Date, peak.AveragePrice / 1000),
            xytext=(-95, 12), textcoords="offset points", fontsize=10.5, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.annotate("£272,566\nOct 2026", (last.Date, last.AveragePrice / 1000),
            xytext=(-70, -38), textcoords="offset points", fontsize=10.5, color=RED,
            fontweight="bold")
ax.set_ylim(248, 280)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"£{v:,.0f}k"))
ax.set_title("UK average price, Jan 2023 to Oct 2026", fontsize=13.5, fontweight="bold",
             color=INK, loc="left", pad=10)
ax.tick_params(labelsize=10, colors=MUTED)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
for s in ["left", "bottom"]:
    ax.spines[s].set_color("#cfc8ae")
ax.grid(axis="y", color="#e3dcc8", lw=0.8); ax.set_axisbelow(True)

# Right: nations and regions ranked
ranked = places.sort_values("change_12m_pct")
ax = fig.add_axes([0.565, 0.375, 0.40, 0.315])
ax.set_facecolor(CREAM)
colours = [RED if v < 0 else GREEN for v in ranked.change_12m_pct]
ax.barh(ranked.area, ranked.change_12m_pct, color=colours, height=0.68)
ax.axvline(0, color=INK, lw=1)
for y, v in enumerate(ranked.change_12m_pct):
    ax.text(v + (0.18 if v >= 0 else -0.18), y, f"{v:+.1f}%",
            va="center", ha="left" if v >= 0 else "right", fontsize=10,
            color=RED if v < 0 else GREEN, fontweight="bold")
ax.set_xlim(-5.6, 9.2)
ax.set_title("Change in average price, year to Oct 2026 (Northern Ireland: Q3)",
             fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=10)
ax.tick_params(labelsize=10.5, colors=INK)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cfc8ae")
ax.grid(axis="x", color="#e3dcc8", lw=0.8); ax.set_axisbelow(True)

# Bottom left: property types
ax = fig.add_axes([0.115, 0.115, 0.36, 0.235])
ax.set_facecolor(CREAM)
t = types.sort_values("change_12m_pct")
ax.barh(t.property_type, t.change_12m_pct,
        color=[RED if v < 0 else GREEN for v in t.change_12m_pct], height=0.6)
ax.axvline(0, color=INK, lw=1)
for y, (_, r) in enumerate(t.iterrows()):
    v = r.change_12m_pct
    ax.text(v + (0.12 if v >= 0 else -0.12), y, f"{v:+.1f}%  (£{r.price_oct_2026:,.0f})",
            va="center", ha="left" if v >= 0 else "right", fontsize=10.5,
            color=RED if v < 0 else GREEN, fontweight="bold")
ax.set_xlim(-7.6, 6.4)
ax.set_title("By property type (UK): flats are the only faller", fontsize=13.5,
             fontweight="bold", color=INK, loc="left", pad=10)
ax.tick_params(labelsize=10.5, colors=INK)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cfc8ae")
ax.grid(axis="x", color="#e3dcc8", lw=0.8); ax.set_axisbelow(True)

# Bottom right: reading of the data
ax = fig.add_axes([0.525, 0.095, 0.44, 0.255]); ax.axis("off")
ax.add_patch(FancyBboxPatch((0, 0), 1, 1, transform=ax.transAxes, facecolor="white",
                            edgecolor="#e3dcc8", boxstyle="round,pad=0.012,rounding_size=0.03"))
ax.text(0.045, 0.90, "What this means", fontsize=13.5, fontweight="bold", color=GREEN,
        transform=ax.transAxes)
lines = [
    "•  Growth is regional, not national: Northern Ireland +7.4%, North East",
    "    +4.9% and North West +3.4%, against London −3.8% and England +0.6%.",
    "•  First-time buyers in England paid £244,775, up just 0.5% in a year;",
    "    cash prices rose 0.2%, mortgage prices 0.7%.",
    "•  Locally, the West Midlands averaged £237,660 (+1.6%) and Wyre",
    "    Forest £238,935 (+2.0%), both ahead of the UK rate.",
    "•  Recommendation: judge a purchase or valuation on the local area and",
    "    property type. The UK average hides a 31.9% share of falling areas.",
]
ax.text(0.045, 0.78, "\n".join(lines), fontsize=11, color=INK, va="top",
        transform=ax.transAxes, linespacing=1.45)

fig.text(0.035, 0.055,
         "Method: changes calculated from average price levels in the dataset; local authorities are the 360 district, unitary and council areas. "
         "Northern Ireland is quarterly (Q3 2026).",
         fontsize=10, color=MUTED)
fig.text(0.035, 0.032,
         "Limitations: recent months are provisional and revised as registrations complete; sales volumes are not yet final after August 2026; "
         "prices are not adjusted for inflation.",
         fontsize=10, color=MUTED)
fig.text(0.035, 0.008, "Analysis by Emmanuel Chukwukereuba", fontsize=11.5,
         fontweight="bold", color=GREEN)
fig.text(0.965, 0.008, "CLE", fontsize=13, fontweight="bold", color=GOLD, ha="right")

fig.savefig(BASE / "dashboard.png", facecolor=CREAM)
print("saved", BASE / "dashboard.png")
