#!/usr/bin/env python3
"""Render dashboard.png from data/clean/kpis.json and the clean CSVs."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"
k = json.loads((CLEAN / "kpis.json").read_text())
trade = pd.read_csv(CLEAN / "threshold_tradeoff.csv")
bands = pd.read_csv(CLEAN / "score_bands.csv")

NAVY = "#14213d"
INDIGO = "#243b6b"
CORAL = "#e4572e"
TEAL = "#0e7c7b"
AMBER = "#f2b705"
BG = "#eef1f6"
CARD = "#ffffff"
INK = "#1b2430"
MUTED = "#5b6774"
LINE = "#d5dce6"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(BG)

def card(x, y, w, h, face=CARD, edge=LINE):
    fig.patches.append(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
        transform=fig.transFigure, facecolor=face, edgecolor=edge, linewidth=1.2, zorder=1))

def text(x, y, s, size=15, color=INK, weight="normal", ha="left", va="top", style="normal"):
    fig.text(x, y, s, fontsize=size, color=color, fontweight=weight,
             ha=ha, va=va, style=style, zorder=5, linespacing=1.35)

# ---------- header ----------
fig.patches.append(plt.Rectangle((0, 0.855), 1, 0.145, transform=fig.transFigure,
                                 facecolor=NAVY, edgecolor="none", zorder=0))
fig.patches.append(plt.Rectangle((0, 0.848), 1, 0.007, transform=fig.transFigure,
                                 facecolor=AMBER, edgecolor="none", zorder=0))
text(0.045, 0.985, "CYBERSECURITY  ·  27 DEC 2026", 17, AMBER, "bold")
text(0.045, 0.962, "A probability score can shrink", 43, "white", "bold")
text(0.045, 0.922, "your patch queue. It cannot", 43, "white", "bold")
text(0.045, 0.890, "replace known exploitation.", 43, "#ffd166", "bold")

text(0.045, 0.840,
     "Question: if a team patches only above an EPSS threshold, how much work\n"
     "remains, and how many known exploited flaws are missed?",
     16.5, INK, "bold")

# ---------- KPI cards ----------
kpis = [
    ("434,534", "CVEs scored by EPSS\non 26 December 2026", INDIGO),
    ("17,993", "CVEs at 10% or more\n4.1% of the full queue", TEAL),
    ("446", "known exploited flaws below 10%\n23.9% of the CISA catalogue", CORAL),
    ("57.3%", "median EPSS for known exploited\nflaws, against 0.6% overall", INDIGO),
]
for i, (value, label, colour) in enumerate(kpis):
    x = 0.045 + i * 0.2325
    card(x, 0.708, 0.2175, 0.095)
    fig.patches.append(plt.Rectangle((x, 0.795), 0.2175, 0.008, transform=fig.transFigure,
                                     facecolor=colour, edgecolor="none", zorder=2))
    text(x + 0.016, 0.783, value, 34, colour, "bold")
    text(x + 0.016, 0.745, label, 13.5, MUTED)

# ---------- chart 1: threshold trade-off ----------
card(0.045, 0.415, 0.60, 0.282)
text(0.070, 0.688, "1  Every threshold trades work against misses", 19, NAVY, "bold")
text(0.070, 0.662,
     "Patch only at or above each EPSS score. Bars: share of 1,867 known exploited\n"
     "flaws captured. Labels: CVEs left in the queue.",
     13, MUTED)
ax = fig.add_axes([0.105, 0.445, 0.505, 0.185])
ax.set_facecolor(CARD)
ax.set_zorder(3)
labels = ["1%", "5%", "10%", "20%", "50%", "90%"]
colours = [TEAL, TEAL, CORAL, INDIGO, INDIGO, "#8a94a6"]
bars = ax.bar(labels, trade["kev_coverage_pct"], color=colours, width=0.62, zorder=3)
for bar, (_, r) in zip(bars, trade.iterrows()):
    ax.text(bar.get_x() + bar.get_width() / 2, r["kev_coverage_pct"] + 2.2,
            f"{r['kev_coverage_pct']:.1f}%\n{int(r['queue_cves']):,} CVEs",
            ha="center", va="bottom", fontsize=11.5, color=INK, fontweight="bold")
ax.set_ylim(0, 118)
ax.set_ylabel("Known exploited flaws captured (%)", fontsize=12, color=MUTED)
ax.set_xlabel("EPSS threshold (estimated chance of exploitation in the next 30 days)",
              fontsize=12, color=MUTED)
ax.grid(axis="y", color=LINE, linewidth=0.7, zorder=0)
ax.tick_params(labelsize=12, colors=MUTED)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(LINE)

# ---------- side panel 1 ----------
card(0.665, 0.415, 0.29, 0.282)
text(0.690, 0.688, "What the 10% line means", 19, NAVY, "bold")
text(0.690, 0.652,
     "The queue falls by 95.9%, from\n"
     "434,534 CVEs to 17,993.\n\n"
     "But 446 known exploited flaws\n"
     "sit below the line.\n\n"
     "Even a 1% line misses 51 known\n"
     "exploited flaws, while keeping\n"
     "153,682 CVEs in the queue.\n\n"
     "A 50% line keeps just 4,518 CVEs\n"
     "and misses 883 known exploited\n"
     "flaws, almost half the catalogue.",
     14.5, INK)

# ---------- chart 2: score bands ----------
card(0.045, 0.150, 0.60, 0.250)
text(0.070, 0.388, "2  Known exploited flaws live at the high end, not only there", 19, NAVY, "bold")
text(0.070, 0.362,
     "Share of all scored CVEs and share of known exploited flaws in each EPSS band.",
     13, MUTED)
ax2 = fig.add_axes([0.175, 0.175, 0.425, 0.160])
ax2.set_facecolor(CARD)
ax2.set_zorder(3)
y = range(len(bands))
h = 0.36
ax2.barh([i + h / 2 for i in y], bands["all_share_pct"], height=h, color="#b9c6d8", label="All 434,534 CVEs")
ax2.barh([i - h / 2 for i in y], bands["kev_share_pct"], height=h, color=CORAL, label="1,867 known exploited")
for i, r in bands.iterrows():
    ax2.text(r["all_share_pct"] + 1.2, i + h / 2, f"{r['all_share_pct']:.1f}%",
             va="center", fontsize=11, color=MUTED)
    ax2.text(r["kev_share_pct"] + 1.2, i - h / 2, f"{r['kev_share_pct']:.1f}%",
             va="center", fontsize=11, color=CORAL, fontweight="bold")
ax2.set_yticks(list(y))
ax2.set_yticklabels(bands["band"], fontsize=12, color=INK)
ax2.invert_yaxis()
ax2.set_xlim(0, 76)
ax2.set_xlabel("Share of each group (%)", fontsize=12, color=MUTED)
ax2.grid(axis="x", color=LINE, linewidth=0.7)
ax2.tick_params(labelsize=11, colors=MUTED)
for side in ["top", "right", "left"]:
    ax2.spines[side].set_visible(False)
ax2.spines["bottom"].set_color(LINE)
# legend drawn as figure text below the subtitle to avoid bar labels
fig.patches.append(plt.Rectangle((0.470, 0.318), 0.022, 0.008, transform=fig.transFigure, facecolor="#b9c6d8", edgecolor="none", zorder=6))
text(0.496, 0.324, "All 434,534 CVEs", 11.5, MUTED)
fig.patches.append(plt.Rectangle((0.470, 0.300), 0.022, 0.008, transform=fig.transFigure, facecolor=CORAL, edgecolor="none", zorder=6))
text(0.496, 0.306, "1,867 known exploited", 11.5, CORAL, "bold")

# ---------- side panel 2 ----------
card(0.665, 0.150, 0.29, 0.250)
text(0.690, 0.388, "Key findings", 19, NAVY, "bold")
text(0.690, 0.355,
     "• 52.7% of known exploited flaws\n"
     "   score 50% or more. Only 1.0%\n"
     "   of all CVEs do.\n\n"
     "• 2026 additions are harder to\n"
     "   catch: median EPSS 43.3%, and\n"
     "   only 68.1% reach 10%.\n\n"
     "• Known ransomware flaws score\n"
     "   higher: 87.7% reach 10%.\n\n"
     "Use the score to order the queue.\n"
     "Use known exploitation as an\n"
     "override, never as an afterthought.",
     14, INK)

# ---------- method / limitations ----------
text(0.045, 0.135, "Method  \u00b7  KPIs  \u00b7  Limitations  \u00b7  Recommendation", 17, NAVY, "bold")
text(0.045, 0.112,
     "Dataset source: FIRST EPSS daily scores, model v2026.06.15, scored 26 December 2026; "
     "CISA Known Exploited Vulnerabilities catalogue, version 2026.12.23.\n"
     "KPIs: queue share = CVEs at or above the threshold / 434,534 scored CVEs. "
     "Coverage = known exploited flaws at or above the threshold / 1,867.\n"
     "Limitations: EPSS estimates exploitation in the next 30 days; the CISA catalogue records exploitation already known, "
     "so this is a coverage check, not a forecast test.\n"
     "Scores were taken after many catalogue additions. Recommendation: patch known exploited flaws first regardless of score,\n"
     "then order the rest by EPSS, exposure and asset criticality.",
     11.5, INK)

fig.patches.append(plt.Rectangle((0.045, 0.050), 0.91, 0.0035, transform=fig.transFigure,
                                 facecolor=AMBER, edgecolor="none", zorder=2))
text(0.045, 0.042, "Analysis by Emmanuel Chukwukereuba", 16, NAVY, "bold")
text(0.955, 0.042, "CLE", 18, TEAL, "bold", ha="right")

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print(BASE / "dashboard.png")
