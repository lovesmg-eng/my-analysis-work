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
bands = pd.read_csv(CLEAN / "age_bands.csv")
yearly = pd.read_csv(CLEAN / "by_year_added.csv")

PLUM = "#3b1f4e"
PLUM2 = "#5b2a86"
RUST = "#c7512c"
AMBER = "#e8a33d"
SAGE = "#4f7a5e"
BG = "#f7f2e9"
CARD = "#ffffff"
INK = "#26202b"
MUTED = "#6b6274"
LINE = "#e2d9c8"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(BG)

def card(x, y, w, h, face=CARD, edge=LINE):
    fig.patches.append(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
        transform=fig.transFigure, facecolor=face, edgecolor=edge,
        linewidth=1.2, zorder=1))

def text(x, y, s, size=15, color=INK, weight="normal", ha="left", va="top"):
    fig.text(x, y, s, fontsize=size, color=color, fontweight=weight,
             ha=ha, va=va, zorder=5, linespacing=1.35)

# header
fig.patches.append(plt.Rectangle((0, 0.855), 1, 0.145, transform=fig.transFigure,
                                 facecolor=PLUM, edgecolor="none", zorder=0))
fig.patches.append(plt.Rectangle((0, 0.848), 1, 0.007, transform=fig.transFigure,
                                 facecolor=AMBER, edgecolor="none", zorder=0))
text(0.045, 0.985, "CYBERSECURITY  ·  28 DEC 2026", 17, AMBER, "bold")
text(0.045, 0.962, "Old flaws are still joining", 43, "white", "bold")
text(0.045, 0.922, "the known exploited list.", 43, "white", "bold")
text(0.045, 0.890, "Patching only new flaws leaves a door open.", 25, "#f3d9a4", "bold")

text(0.045, 0.840,
     "Question: how old are vulnerabilities when they enter the known exploited\n"
     "catalogue, and are old flaws still arriving in 2026?",
     16.5, INK, "bold")

# KPI cards
kpis = [
    ("383", "flaws added to the catalogue\nin 2026, to 23 December", PLUM2),
    ("29", "of those were at least 5 years old\n7.6% of 2026 additions", RUST),
    ("15", "were at least 10 years old\noldest was 18 years old", RUST),
    ("20.0%", "of the full 1,867 catalogue\nis at least 5 years old", SAGE),
]
for i, (value, label, colour) in enumerate(kpis):
    x = 0.045 + i * 0.2325
    card(x, 0.708, 0.2175, 0.095)
    fig.patches.append(plt.Rectangle((x, 0.795), 0.2175, 0.008,
                                     transform=fig.transFigure,
                                     facecolor=colour, edgecolor="none", zorder=2))
    text(x + 0.016, 0.783, value, 34, colour, "bold")
    text(x + 0.016, 0.745, label, 13.5, MUTED)

# chart 1: age bands
card(0.045, 0.415, 0.60, 0.282)
text(0.070, 0.688, "1  Most 2026 additions are new. A long tail is not.", 19, PLUM, "bold")
text(0.070, 0.662,
     "Age when listed, in years. Share of 383 additions in 2026, against share\n"
     "of the full 1,867 catalogue.",
     13, MUTED)
ax = fig.add_axes([0.115, 0.445, 0.495, 0.185])
ax.set_facecolor(CARD); ax.set_zorder(3)
labels = ["Same\nyear", "1 year", "2 years", "3 to 4\nyears", "5 to 9\nyears", "10+\nyears"]
xpos = range(len(labels)); w = 0.38
b1 = ax.bar([i - w / 2 for i in xpos], bands["added_2026_pct"], width=w,
            color=RUST, label="Added in 2026 (383)", zorder=3)
b2 = ax.bar([i + w / 2 for i in xpos], bands["all_pct"], width=w,
            color="#c9b8d9", label="Full catalogue (1,867)", zorder=3)
for bars in (b1, b2):
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.4,
                f"{bar.get_height():.1f}%", ha="center", va="bottom",
                fontsize=10.5, color=INK, fontweight="bold")
ax.set_xticks(list(xpos)); ax.set_xticklabels(labels, fontsize=11, color=INK)
ax.set_ylim(0, 84)
ax.set_ylabel("Share of each group (%)", fontsize=12, color=MUTED)
ax.grid(axis="y", color=LINE, linewidth=0.7, zorder=0)
ax.tick_params(labelsize=11, colors=MUTED)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(LINE)
ax.legend(loc="upper right", fontsize=11, frameon=False)

# side panel 1
card(0.665, 0.415, 0.29, 0.282)
text(0.690, 0.688, "The oldest arrivals", 19, PLUM, "bold")
text(0.690, 0.652,
     "Three flaws added in 2026 were\n"
     "18 years old by CVE year:\n\n"
     "CVE-2008-0015, Microsoft Windows\n"
     "CVE-2008-4250, Microsoft Windows\n"
     "CVE-2008-4128, Cisco IOS\n\n"
     "Microsoft accounts for 9 of the\n"
     "29 old additions. The rest span\n"
     "17 other vendors, from Adobe\n"
     "and GitLab to Hikvision, ProFTPD\n"
     "and ISC BIND.\n\n"
     "Legacy estates are where this\n"
     "risk sits.",
     14.5, INK)

# chart 2: share 5+ by year added
card(0.045, 0.150, 0.60, 0.250)
text(0.070, 0.388, "2  The catalogue backfill explains the old share. 2026 does not.", 18, PLUM, "bold")
text(0.070, 0.362,
     "Share of each year's additions that were at least 5 years old when listed.",
     13, MUTED)
ax2 = fig.add_axes([0.105, 0.180, 0.505, 0.150])
ax2.set_facecolor(CARD); ax2.set_zorder(3)
colours = [AMBER if y == 2022 else RUST if y == 2026 else PLUM2
           for y in yearly["added_year"]]
bars = ax2.bar(yearly["added_year"].astype(int).astype(str),
               yearly["age_5plus_pct"], color=colours, width=0.58, zorder=3)
for bar, (_, r) in zip(bars, yearly.iterrows()):
    ax2.text(bar.get_x() + bar.get_width() / 2, r["age_5plus_pct"] + 1.2,
             f"{r['age_5plus_pct']:.1f}%\n{int(r['age_5plus'])} of {int(r['n'])}",
             ha="center", va="bottom", fontsize=11, color=INK, fontweight="bold")
ax2.set_ylim(0, 58)
ax2.set_ylabel("At least 5 years old (%)", fontsize=12, color=MUTED)
ax2.set_xlabel("Year added to the catalogue", fontsize=12, color=MUTED)
ax2.grid(axis="y", color=LINE, linewidth=0.7, zorder=0)
ax2.tick_params(labelsize=12, colors=MUTED)
for side in ["top", "right", "left"]:
    ax2.spines[side].set_visible(False)
ax2.spines["bottom"].set_color(LINE)

# side panel 2
card(0.665, 0.150, 0.29, 0.250)
text(0.690, 0.388, "Key findings", 19, PLUM, "bold")
text(0.690, 0.355,
     "• 72.1% of 2026 additions were\n"
     "   listed in their CVE year. The\n"
     "   problem is the tail, not the bulk.\n\n"
     "• Since 2023, 95 of 1,001 additions\n"
     "   (9.5%) were at least 5 years old.\n"
     "   This is steady, not a one off.\n\n"
     "• 2022 looks extreme because the\n"
     "   young catalogue was backfilled\n"
     "   with older known flaws.\n\n"
     "Scan legacy systems against the\n"
     "full catalogue, not only this\n"
     "year's releases.",
     14, INK)

# method / limitations / footer
text(0.045, 0.135, "Method  ·  KPIs  ·  Limitations  ·  Recommendation", 17, PLUM, "bold")
text(0.045, 0.112,
     "Dataset source: CISA Known Exploited Vulnerabilities catalogue, version 2026.12.23, released 23 December 2026. "
     "1,867 records, additions from 2021 to 2026.\n"
     "KPIs: age = year added to the catalogue minus the year in the CVE ID. Old share = flaws aged 5 years or more / "
     "flaws added in the period.\n"
     "Limitations: the CVE year is the assignment year, so age is approximate. The listing date is when CISA recorded known "
     "exploitation, not when it began.\n"
     "Recommendation: check legacy and end of life systems against the full catalogue, and retire what cannot be patched.",
     11.5, INK)

fig.patches.append(plt.Rectangle((0.045, 0.050), 0.91, 0.0035, transform=fig.transFigure,
                                 facecolor=AMBER, edgecolor="none", zorder=2))
text(0.045, 0.042, "Analysis by Emmanuel Chukwukereuba", 16, PLUM, "bold")
text(0.955, 0.042, "CLE", 18, RUST, "bold", ha="right")

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print(BASE / "dashboard.png")
