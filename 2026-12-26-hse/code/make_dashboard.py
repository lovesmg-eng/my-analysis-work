import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
k = json.loads((ROOT / "data/clean/kpis.json").read_text())

NAVY, AMBER, TEAL, SLATE, INK, MUT = "#0F2A43", "#E8A317", "#1B7F79", "#7FA3BC", "#1A2733", "#5A6B78"
plt.rcParams["font.family"] = "DejaVu Sans"

fig = plt.figure(figsize=(16, 10), dpi=150)
fig.patch.set_facecolor("white")

# Header
fig.patches.append(Rectangle((0, 0.81), 1, 0.19, transform=fig.transFigure,
                             facecolor=NAVY, edgecolor="none", zorder=0))
fig.text(0.045, 0.962, "HEALTH AND SAFETY  •  DANGEROUS OCCURRENCES", color=AMBER,
         fontsize=12.5, fontweight="bold")
fig.text(0.045, 0.938, "The warnings rose\nwhile injuries fell", color="white",
         fontsize=29, fontweight="bold", va="top", linespacing=1.05)
fig.text(0.545, 0.945,
         "Dataset source: HSE RIDDO and RIDHIST datasets, hse.gov.uk\n"
         "Published 19 November 2026  •  Period: 2021/22 to 2025/26p  •  Great Britain\n\n"
         "Dangerous occurrences are specified near miss events reported\n"
         "under RIDDOR, whether or not anyone was hurt.",
         color="#C9D8E4", fontsize=12, va="top", linespacing=1.45)

# KPI cards
cards = [
    ("3,245", "dangerous occurrences\nin 2025/26p, up 9.6%\nHighest in five years", AMBER),
    ("51.9%", "were release or escape\nevents: harmful substances,\nbiological agents, flammables", TEAL),
    ("61.6%", "of the 284 increase came\nfrom those three release\nor escape categories", TEAL),
    ("-2.7%", "reported non fatal employee\ninjuries, 59,931 to 58,298\nFatal injuries: 128 to 126", AMBER),
]
for i, (big, small, col) in enumerate(cards):
    x = 0.045 + i * 0.2325
    fig.patches.append(FancyBboxPatch((x, 0.685), 0.2125, 0.112,
                                      boxstyle="round,pad=0.004,rounding_size=0.012",
                                      transform=fig.transFigure, facecolor="#F2F6F9",
                                      edgecolor="#D7E2EA", zorder=1))
    fig.patches.append(Rectangle((x, 0.685), 0.006, 0.112, transform=fig.transFigure,
                                 facecolor=col, edgecolor="none", zorder=2))
    fig.text(x + 0.016, 0.772, big, fontsize=27, fontweight="bold", color=NAVY, va="top")
    fig.text(x + 0.016, 0.733, small, fontsize=10, color=MUT, va="top", linespacing=1.35)

# Left chart: trend
ax = fig.add_axes([0.06, 0.395, 0.405, 0.225])
years = list(k["totals_by_year"].keys())
vals = list(k["totals_by_year"].values())
bars = ax.bar(years, vals, color=[SLATE] * 4 + [AMBER], width=0.62, zorder=3)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 55, f"{v:,}", ha="center",
            fontsize=11, fontweight="bold", color=INK)
ax.set_ylim(0, 3650)
ax.set_title("Dangerous occurrences reported each year", loc="left",
             fontsize=14, fontweight="bold", color=INK, pad=12)
ax.tick_params(labelsize=10.5, colors=MUT, length=0)
ax.set_yticks([0, 1000, 2000, 3000])
ax.grid(axis="y", color="#E3EAF0", zorder=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.text(0.0, -0.22, "2025/26p is 12.2% above the previous three year average of 2,892 a year.",
        transform=ax.transAxes, fontsize=10.5, color=MUT)

# Right chart: top categories
ax2 = fig.add_axes([0.615, 0.395, 0.325, 0.225])
labels = ["Harmful substances\nrelease or escape", "Biological agents\nrelease or escape",
          "Lifting equipment\ncollapse or failure", "Flammable substances\nuncontrolled release",
          "Electrical fire or\nexplosion", "Contact with overhead\nelectric lines"]
top6 = k["top_paragraphs"][:6]
vals2 = [t["latest"] for t in top6][::-1]
shares = [t["share_pct"] for t in top6][::-1]
bars2 = ax2.barh(labels[::-1], vals2, color=[SLATE, SLATE, AMBER, TEAL, TEAL, TEAL][::-1][::-1],
                 height=0.58, zorder=3)
# colour the three release categories teal, lifting amber, electrical slate
for b, c in zip(bars2, [SLATE, SLATE, TEAL, AMBER, TEAL, TEAL]):
    b.set_color(c)
for b, v, s in zip(bars2, vals2, shares):
    ax2.text(v + 18, b.get_y() + b.get_height() / 2, f"{v:,}  ({s}%)",
             va="center", fontsize=11, fontweight="bold", color=INK)
ax2.set_xlim(0, 1020)
ax2.set_title("Largest categories, 2025/26p (share of all 3,245)", loc="left",
              fontsize=14, fontweight="bold", color=INK, pad=12)
ax2.tick_params(labelsize=10, colors=MUT, length=0)
ax2.set_xticks([0, 250, 500, 750])
ax2.grid(axis="x", color="#E3EAF0", zorder=0)
for s in ax2.spines.values():
    s.set_visible(False)

# Bottom panels
fig.patches.append(Rectangle((0.045, 0.075), 0.465, 0.235, transform=fig.transFigure,
                             facecolor="#FFF8E8", edgecolor="#F0DFB2", zorder=0))
fig.text(0.065, 0.288, "What the analysis says", fontsize=14, fontweight="bold", color=INK)
fig.text(0.065, 0.262,
         "•  Flammable substance releases drove the rise: 235 to 321, up 36.6%,\n"
         "    the largest single increase of any category.\n"
         "•  Electrical events rose 17.8% to 436 (overhead line contact plus\n"
         "    electrical fire or explosion).\n"
         "•  Lifting equipment remains the third largest category at 405,\n"
         "    even though it eased slightly from 411.\n"
         "•  Leading and lagging indicators are moving in opposite directions.\n"
         "    That gap deserves investigation, not celebration.",
         fontsize=11, color=INK, va="top", linespacing=1.5)

fig.patches.append(Rectangle((0.53, 0.075), 0.425, 0.235, transform=fig.transFigure,
                             facecolor="#F2F6F9", edgecolor="#D7E2EA", zorder=0))
fig.text(0.55, 0.288, "KPIs, method and limits", fontsize=14, fontweight="bold", color=INK)
fig.text(0.55, 0.262,
         "KPIs: annual count, share of total, year on year change and each\n"
         "category contribution to the total increase.\n"
         "Method: All, Part and Paragraph rows kept separate. Paragraph\n"
         "counts reconcile exactly to the annual total in every year.\n"
         "Limits: 2025/26 is provisional. Transport and offshore occurrences\n"
         "sit outside this dataset, nuclear enforced workplaces were removed\n"
         "from 2024/25, and reporting behaviour can move counts without\n"
         "any change in underlying risk.",
         fontsize=11, color=INK, va="top", linespacing=1.5)

fig.text(0.045, 0.032, "Analysis by Emmanuel Chukwukereuba", fontsize=12,
         fontweight="bold", color=INK)
fig.text(0.955, 0.032, "CLE", fontsize=13, fontweight="bold", color=AMBER, ha="right")

fig.savefig(ROOT / "dashboard.png", facecolor="white")
print("saved", ROOT / "dashboard.png")
