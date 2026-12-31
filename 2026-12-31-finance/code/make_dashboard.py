"""Dashboard: UK retail sales, November 2026. Reads data/clean outputs."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
k = json.loads((ROOT / "data/clean/kpis.json").read_text())
data = pd.read_csv(ROOT / "data/clean/retail_monthly_series.csv", parse_dates=["date"])

INK, CORAL, TEAL, AMBER, GREY, BG = "#1d2733", "#d94f30", "#14707a", "#e8a33d", "#5c6873", "#f2f0eb"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                     "axes.edgecolor": "#c9c2b8", "axes.labelcolor": GREY,
                     "xtick.color": GREY, "ytick.color": GREY})

fig = plt.figure(figsize=(18, 13.5), dpi=100)
fig.patch.set_facecolor(BG)

# Header
fig.patches.append(plt.Rectangle((0, 0.895), 1, 0.105, transform=fig.transFigure,
                                 facecolor=INK, zorder=0))
fig.text(0.035, 0.968, "FINANCE  ·  GREAT BRITAIN RETAIL SALES", color=AMBER, fontsize=15,
         fontweight="bold", va="center")
fig.text(0.965, 0.968, "November 2026", color="white", fontsize=15, ha="right", va="center")
fig.text(0.035, 0.928, "Spending is up 5.6% in a year. Quantities bought are flat.",
         color="white", fontsize=27, fontweight="bold", va="center")
fig.text(0.035, 0.878,
         "Dataset source: ONS Retail Sales Index time series (DRSI), Great Britain, released 18 December 2026. "
         "Seasonally adjusted, index 2024 = 100 unless stated.",
         fontsize=11.5, color=GREY, va="center")

cards = [
    ("VOLUME EXCLUDING FUEL, 3 MONTHS", f"{k['vol_ex_fuel']['three_month_pct']:+.1f}%",
     "Sep to Nov 2026 against Jun to Aug;\nall retailing incl. fuel +0.1%"),
    ("SPENDING EXCLUDING FUEL, 1 YEAR", f"+{k['val_ex_fuel']['yoy_pct']:.1f}%",
     f"volume +{k['vol_ex_fuel']['yoy_pct']:.1f}%, implied prices "
     f"+{k['defl_ex_fuel']['yoy_pct']:.1f}%"),
    ("FOOD STORE VOLUME, 1 YEAR", f"{k['vol_food']['yoy_pct']:.1f}%",
     f"{k['vol_food']['vs_nov_2019_pct']:.1f}% against Nov 2019;\nfood prices "
     f"+{k['defl_food']['vs_nov_2019_pct']:.1f}% since then"),
    ("SALES MADE ONLINE", f"{k['online_share_sa']['nov_2026']:.1f}%",
     f"of sales excl. fuel, +{k['online_share_pp']['yoy']:.1f} points in a year;\n"
     f"£{k['online_weekly_sa']['nov_2026']/1000:.2f}bn a week"),
]
for i, (label, value, note) in enumerate(cards):
    x = 0.035 + i * 0.238
    fig.patches.append(FancyBboxPatch((x, 0.755), 0.218, 0.105,
                       boxstyle="round,pad=0.004,rounding_size=0.008",
                       transform=fig.transFigure, facecolor="white",
                       edgecolor="#ddd6ca", zorder=1))
    fig.patches.append(plt.Rectangle((x, 0.852), 0.218, 0.008,
                       transform=fig.transFigure, facecolor=CORAL if i % 2 == 0 else TEAL, zorder=2))
    fig.text(x + 0.014, 0.838, label, fontsize=10.5, color=GREY, fontweight="bold", va="center")
    fig.text(x + 0.014, 0.806, value, fontsize=30, fontweight="bold",
             color=CORAL if i == 0 else INK, va="center")
    fig.text(x + 0.014, 0.770, note, fontsize=10.5, va="center", linespacing=1.35)

# Left chart: value against volume, excluding fuel
ax = fig.add_axes([0.055, 0.415, 0.425, 0.275])
d = data[data.date >= "2023-01-01"]
ax.plot(d.date, d.val_ex_fuel, color=CORAL, lw=2.6, label="Spending (value)")
ax.plot(d.date, d.vol_ex_fuel, color=TEAL, lw=2.6, label="Quantity bought (volume)")
ax.fill_between(d.date, d.vol_ex_fuel, d.val_ex_fuel, color=AMBER, alpha=0.25)
last = d.iloc[-1]
ax.annotate(f"{last.val_ex_fuel:.1f}", (last.date, last.val_ex_fuel),
            xytext=(6, 4), textcoords="offset points", color=CORAL, fontweight="bold", fontsize=12)
ax.annotate(f"{last.vol_ex_fuel:.1f}", (last.date, last.vol_ex_fuel),
            xytext=(6, -14), textcoords="offset points", color=TEAL, fontweight="bold", fontsize=12)
ax.set_title("Excluding fuel: spending pulls away from quantity bought\nJan 2023 to Nov 2026, shaded gap is price",
             fontsize=14, fontweight="bold", loc="left", pad=12)
ax.legend(frameon=False, fontsize=11, loc="upper left")
ax.grid(axis="y", color="#ddd6ca", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.set_xlim(pd.Timestamp("2023-01-01"), pd.Timestamp("2026-12-15"))
ax.tick_params(labelsize=10.5)

# Right chart: sector volume, year on year
sectors = [("Non-store retailing", "vol_nonstore"), ("Other non-food stores", "vol_other_nonfood"),
           ("Non-food stores", "vol_nonfood"), ("Household goods", "vol_household"),
           ("Automotive fuel", "vol_fuel"), ("Department stores*", "vol_department"),
           ("Food stores", "vol_food"), ("Clothing and footwear", "vol_clothing")]
vals = [k[s]["yoy_pct"] for _, s in sectors]
ax2 = fig.add_axes([0.615, 0.415, 0.345, 0.275])
bars = ax2.barh([n for n, _ in sectors][::-1], vals[::-1],
                color=[TEAL if v >= 3 else AMBER if v > 0.05 else CORAL for v in vals[::-1]],
                height=0.62)
for bar, v in zip(bars, vals[::-1]):
    ax2.text(v + 0.25 if v >= 0 else v - 0.25, bar.get_y() + bar.get_height() / 2,
             f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right",
             fontsize=11, fontweight="bold")
ax2.axvline(0, color=INK, lw=1)
ax2.set_xlim(-1.6, 12.4)
ax2.set_title("Volume change by sector, year to Nov 2026", fontsize=14,
              fontweight="bold", loc="left", pad=12)
ax2.grid(axis="x", color="#ddd6ca", lw=0.8)
ax2.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax2.spines[s].set_visible(False)
ax2.tick_params(labelsize=11)

# Bottom left: implied price change
prices = [("Automotive fuel", "defl_fuel"), ("Non-store retailing", "defl_nonstore"),
          ("Food stores", "defl_food"), ("All excl. fuel", "defl_ex_fuel"),
          ("Non-food stores", "defl_nonfood")]
pvals = [k[s]["yoy_pct"] for _, s in prices]
ax3 = fig.add_axes([0.145, 0.145, 0.335, 0.205])
bars = ax3.barh([n for n, _ in prices][::-1], pvals[::-1],
                color=[CORAL if v > 10 else TEAL for v in pvals[::-1]], height=0.6)
for bar, v in zip(bars, pvals[::-1]):
    ax3.text(v + 0.6, bar.get_y() + bar.get_height() / 2, f"+{v:.1f}%",
             va="center", fontsize=11, fontweight="bold")
ax3.set_xlim(0, 31)
ax3.set_title("Implied price change, year to Nov 2026", fontsize=14,
              fontweight="bold", loc="left", pad=10)
ax3.grid(axis="x", color="#ddd6ca", lw=0.8)
ax3.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax3.spines[s].set_visible(False)
ax3.tick_params(labelsize=11)

# Bottom right: reading
fig.patches.append(FancyBboxPatch((0.525, 0.125), 0.44, 0.235,
                   boxstyle="round,pad=0.004,rounding_size=0.008",
                   transform=fig.transFigure, facecolor="white", edgecolor="#ddd6ca"))
fig.text(0.545, 0.338, "What this means", fontsize=15, fontweight="bold", color=TEAL)
bullets = [
    f"Growth is narrow. Non-store volume rose {k['vol_nonstore']['yoy_pct']:.1f}% in a year and "
    f"{k['vol_nonstore']['vs_nov_2019_pct']:.1f}% since Nov 2019, while food, clothing and department stores were flat.",
    f"Fuel flatters the headline. All-retailing volume rose {k['vol_all']['three_month_pct']:.1f}% over three months, "
    f"but excluding fuel it fell {abs(k['vol_ex_fuel']['three_month_pct']):.1f}%, after fuel prices jumped "
    f"{k['defl_fuel']['yoy_pct']:.1f}% in a year.",
    f"Online keeps taking share: {k['online_share_sa']['nov_2026']:.1f}% of sales excluding fuel, "
    f"{k['online_share_pp']['vs_2019']:.1f} points above Nov 2019. Food is still only "
    f"{k['online_share_food']['nov_2026']:.1f}% online.",
    "Recommendation: judge consumer demand on volume excluding fuel and by sector, not on spending. "
    "Higher tills do not mean fuller baskets.",
]
y = 0.312
for b in bullets:
    # manual wrap at about 88 characters
    words, lines, line = b.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > 88:
            lines.append(line); line = w
        else:
            line = f"{line} {w}".strip()
    lines.append(line)
    fig.text(0.545, y, "•", fontsize=12, color=CORAL, fontweight="bold", va="top")
    fig.text(0.562, y, "\n".join(lines), fontsize=11.5, va="top", linespacing=1.4)
    y -= 0.019 * len(lines) + 0.008

fig.text(0.035, 0.082,
         "Method: percentage changes calculated from the index levels in the dataset; three-month change compares the Sep to Nov 2026 average with Jun to Aug 2026. "
         "*Non-specialised stores.",
         fontsize=10.5, color=GREY)
fig.text(0.035, 0.058,
         "Limitations: Great Britain only, not the UK. First estimate, revised in later releases. Index levels are rounded to one decimal, so small changes are approximate. "
         "November covers 1 to 28 November and includes Black Friday.",
         fontsize=10.5, color=GREY)
fig.text(0.035, 0.025, "Analysis by Emmanuel Chukwukereuba", fontsize=13,
         fontweight="bold", color=INK)
fig.text(0.965, 0.025, "CLE", fontsize=14, fontweight="bold", color=CORAL, ha="right")

fig.savefig(ROOT / "dashboard.png", facecolor=BG)
print("saved", ROOT / "dashboard.png")
