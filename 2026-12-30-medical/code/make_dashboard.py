import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE / "data/clean/kpis.json").read_text())
regions = pd.read_csv(BASE / "data/clean/regions_by_sector.csv")
acute = pd.read_csv(BASE / "data/clean/acute_providers_q2_ranked.csv")
spec = pd.read_csv(BASE / "data/clean/specialty_occupied_q2.csv")

CREAM, INK, GREEN, GOLD, RUST, MUTED, CARD = "#FAF6EE", "#1C2B23", "#14532D", "#B8860B", "#B3543F", "#5A6B60", "#FFFFFF"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.edgecolor": "#C9C2B2",
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(CREAM)

def box(x, y, w, h, face=CARD, edge="#DDD5C2", lw=1.2):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
                                      transform=fig.transFigure, facecolor=face, edgecolor=edge, linewidth=lw, zorder=1))

def text(x, y, s, size=15, weight="normal", color=INK, ha="left", va="top", style="normal"):
    fig.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha, va=va, style=style, zorder=5, linespacing=1.35)

# Header
fig.patches.append(plt.Rectangle((0, 0.925), 1, 0.075, transform=fig.transFigure, facecolor=GREEN, zorder=1))
text(0.045, 0.985, "NHS hospital beds in summer", 34, "bold", "#FFFFFF")
text(0.045, 0.952, "How much headroom was left before winter?", 20, "normal", "#E8D9A8")
text(0.955, 0.985, "Q2 2026/27", 20, "bold", "#FFFFFF", ha="right")
text(0.955, 0.955, "July to September 2026", 14, "normal", "#E8D9A8", ha="right")
text(0.045, 0.918, "Dataset source: NHS England Bed Availability and Occupancy (KH03) overnight dataset, Q2 2026/27, published 19 November 2026.", 13.5, "normal", MUTED)

# KPI cards
cards = [
    ("90.6%", "general and acute beds\noccupied", "90,508 of 99,877 beds a day\n9,369 free a day"),
    ("57 of 131", "acute trusts at 92%+\noccupancy", "29 trusts at 95% or more\n6 trusts at 98% or more"),
    ("91.4%", "median acute trust\noccupancy", "Middle half of trusts:\n88.0% to 94.2%"),
    ("92.1%", "Midlands general and\nacute occupancy", "Highest region in England\n7 of 24 trusts at 95%+"),
]
for i, (big, label, sub) in enumerate(cards):
    x = 0.045 + i * 0.2325
    box(x, 0.795, 0.215, 0.105)
    fig.patches.append(plt.Rectangle((x, 0.892), 0.215, 0.008, transform=fig.transFigure, facecolor=GOLD if i % 2 == 0 else RUST, zorder=3))
    text(x + 0.014, 0.882, big, 30, "bold", GREEN)
    text(x + 0.014, 0.848, label, 14.5, "bold")
    text(x + 0.014, 0.818, sub, 12.5, "normal", MUTED)

# Chart 1: sector occupancy
box(0.045, 0.565, 0.445, 0.215)
text(0.065, 0.768, "Occupancy by sector, England", 17, "bold")
text(0.065, 0.745, "Average daily overnight beds, Q2 2026/27", 12.5, "normal", MUTED)
ax = fig.add_axes([0.065, 0.585, 0.405, 0.135]); ax.set_facecolor(CARD); ax.set_zorder(10)
sectors = ["General &\nacute", "Mental\nillness", "Learning\ndisability", "Maternity"]
vals = [90.6, 89.6, 65.1, 63.0]
free = ["9,369 free", "1,857 free", "235 free", "2,634 free"]
bars = ax.bar(sectors, vals, color=[GREEN, RUST, GOLD, "#7A9B76"], width=0.62)
ax.set_ylim(0, 105); ax.set_ylabel("% occupied", fontsize=12)
ax.tick_params(labelsize=12); ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(color="#E5DFCF", linewidth=0.8); ax.set_axisbelow(True)
for b, v, f in zip(bars, vals, free):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}%\n{f}", ha="center", fontsize=11.5, fontweight="bold", color=INK)

# Chart 2: regions
box(0.51, 0.565, 0.445, 0.215)
text(0.53, 0.768, "General and acute occupancy by region", 17, "bold")
text(0.53, 0.745, "England 90.6%. Midlands highest, North West lowest.", 12.5, "normal", MUTED)
ax = fig.add_axes([0.615, 0.59, 0.315, 0.14]); ax.set_facecolor(CARD); ax.set_zorder(10)
r = regions[(regions.quarter == "2026Q2") & (regions.region != "England")].copy()
r["label"] = r.region.str.title().replace({"North East And Yorkshire": "North East &\nYorkshire", "East Of England": "East of England"})
r = r.sort_values("occupancy_general_acute")
cols = [RUST if x == "MIDLANDS" else GREEN if x == "NORTH WEST" else "#8AA88F" for x in r.region]
bars = ax.barh(r.label, r.occupancy_general_acute * 100, color=cols, height=0.62)
ax.set_xlim(80, 96); ax.set_xlabel("% occupied", fontsize=12)
ax.tick_params(labelsize=11.5); ax.spines[["top", "right"]].set_visible(False)
ax.xaxis.grid(color="#E5DFCF", linewidth=0.8); ax.set_axisbelow(True)
ax.axvline(90.6, color=GOLD, linewidth=2, linestyle="--")
for b, v in zip(bars, r.occupancy_general_acute * 100):
    ax.text(v + 0.25, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=11.5, fontweight="bold", color=INK)

# Chart 3: distribution
box(0.045, 0.335, 0.445, 0.215)
text(0.065, 0.538, "Trust occupancy is not evenly spread", 17, "bold")
text(0.065, 0.515, "131 acute trusts with 100+ general and acute beds", 12.5, "normal", MUTED)
ax = fig.add_axes([0.075, 0.375, 0.385, 0.12]); ax.set_facecolor(CARD); ax.set_zorder(10)
ax.hist(acute.occupancy_general_acute * 100, bins=[70, 75, 80, 85, 88, 90, 92, 94, 96, 98, 100],
        color="#8AA88F", edgecolor=CREAM)
ax.axvline(92, color=RUST, linewidth=2.2, linestyle="--")
ax.axvline(95, color=GOLD, linewidth=2.2, linestyle="--")
ax.text(92.2, ax.get_ylim()[1] * 0.92, "92%", fontsize=12, fontweight="bold", color=RUST)
ax.text(95.2, ax.get_ylim()[1] * 0.92, "95%", fontsize=12, fontweight="bold", color="#8A6508")
ax.set_xlabel("General and acute occupancy (%)", fontsize=12); ax.set_ylabel("Trusts", fontsize=12)
ax.tick_params(labelsize=11.5); ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(color="#E5DFCF", linewidth=0.8); ax.set_axisbelow(True)
text(0.065, 0.35, "22 trusts averaged fewer than 20 free beds a day.", 12.5, "bold", RUST)

# Chart 4: specialty
box(0.51, 0.335, 0.445, 0.215)
text(0.53, 0.538, "Where occupied beds sit", 17, "bold")
text(0.53, 0.515, "Largest specialties, occupied overnight beds a day", 12.5, "normal", MUTED)
ax = fig.add_axes([0.655, 0.355, 0.275, 0.145]); ax.set_facecolor(CARD); ax.set_zorder(10)
top = spec.head(6).iloc[::-1].copy()
top["label"] = top.specialty.str.replace(r"^\d+\s+", "", regex=True)
bars = ax.barh(top.label, top.occupied_beds_england, color=[GREEN, GREEN, RUST, "#8AA88F", "#8AA88F", "#8AA88F"], height=0.62)
ax.tick_params(labelsize=11.5); ax.spines[["top", "right"]].set_visible(False)
ax.xaxis.grid(color="#E5DFCF", linewidth=0.8); ax.set_axisbelow(True)
ax.set_xlabel("Occupied beds a day", fontsize=12)
for b, v, s in zip(bars, top.occupied_beds_england, top.share_of_occupied):
    ax.text(v + 450, b.get_y() + b.get_height() / 2, f"{v:,.0f} ({s*100:.1f}%)", va="center", fontsize=11.5, fontweight="bold", color=INK)
ax.set_xlim(0, 26500)

# Findings / limitations
box(0.045, 0.115, 0.575, 0.205, face="#EFF4EC", edge="#B9CDB4")
text(0.065, 0.308, "What this means", 17, "bold", GREEN)
text(0.065, 0.283,
     "• This is a summer quarter, yet general and acute occupancy was already 90.6%.\n"
     "• The national average hides the pressure: 57 of 131 acute trusts ran at 92% or\n"
     "   more, and the median trust (91.4%) sat above the England figure.\n"
     "• Mental illness beds were nearly as full at 89.6%, with 10 of 46 larger\n"
     "   providers at 95% or more.\n"
     "• General medicine and geriatric medicine together held 33,994 occupied\n"
     "   beds a day, 30.5% of all occupied overnight beds.\n"
     "• Recommendation: plan winter capacity trust by trust, not from the England\n"
     "   average, starting with Midlands trusts already above 95%.", 13.8)
box(0.64, 0.115, 0.315, 0.205, face="#FBF1E7", edge="#E3C9A8")
text(0.66, 0.308, "Limitations", 17, "bold", "#8A4B12")
text(0.66, 0.283,
     "• Quarterly averages hide daily\n"
     "   peaks and winter pressure.\n"
     "• Four acute trusts in Q1 are\n"
     "   absent from the Q2 file. Adding\n"
     "   them at Q1 levels gives 90.4%\n"
     "   occupancy, so the headline is\n"
     "   broadly robust, but bed totals\n"
     "   are not like for like.\n"
     "• Dudley and Birmingham Women's\n"
     "   and Children's returns were\n"
     "   estimated by NHS England.\n"
     "• One trust reported available\n"
     "   beds with zero occupied and is\n"
     "   excluded from trust rankings.", 13.2)

text(0.045, 0.098, "Method: provider, region and specialty rows reconciled to the England total. Occupancy = occupied divided by available beds.\nAcute trust analysis covers trusts with at least 100 general and acute beds. Q1 2026/27 used for comparison.", 12, "normal", MUTED)
fig.patches.append(plt.Rectangle((0, 0), 1, 0.062, transform=fig.transFigure, facecolor=INK, zorder=1))
text(0.045, 0.042, "Analysis by Emmanuel Chukwukereuba", 16, "bold", "#FFFFFF")
text(0.955, 0.042, "CLE", 18, "bold", "#E8D9A8", ha="right")
text(0.045, 0.018, "Dataset source: NHS England KH03 Bed Availability and Occupancy overnight dataset, Q2 2026/27 (July to September 2026)", 11.5, "normal", "#CFC8B4")

fig.savefig(BASE / "dashboard.png", facecolor=CREAM)
print("saved", BASE / "dashboard.png")
