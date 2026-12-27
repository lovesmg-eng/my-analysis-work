#!/usr/bin/env python3
"""Dashboard from clean SQL outputs. Design rotation: square 1:1, warm cream
background, deep green and gold (Emmanuel brand colours). Previous version
was a dark navy 4:5 portrait; this layout, palette and chart set differ."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
kpis = json.loads((CLEAN / "kpis.json").read_text())
trend = pd.read_csv(CLEAN / "sql_trend_totals.csv")
fk = pd.read_csv(CLEAN / "sql_fatal_kind_pooled_5yr.csv").head(5)
nk = pd.read_csv(CLEAN / "sql_nonfatal_kind_pooled_3yr.csv").head(5)
viol = pd.read_csv(CLEAN / "sql_violence_trend.csv")

CREAM, GREEN, GOLD, INK, MUTED, RED = "#FBF6EA", "#14532D", "#C49A1B", "#1F2937", "#5B6472", "#B42318"
plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(16, 16), dpi=100)  # 1600 x 1600 square
fig.patch.set_facecolor(CREAM)

# Header
ax = fig.add_axes([0, 0.905, 1, 0.095]); ax.axis("off")
ax.add_patch(plt.Rectangle((0, 0), 1, 1, color=GREEN, transform=ax.transAxes))
ax.text(0.035, 0.68, "Where reported workplace harm concentrates", color="white",
        fontsize=30, weight="bold", va="center")
ax.text(0.035, 0.28, "HSE RIDDOR dataset analysis  •  Great Britain  •  2014/15 to 2025/26 provisional  •  Emmanuel Chukwukereuba",
        color="#E9D9A6", fontsize=15, va="center")

# KPI cards
cards = [
    ("126", "fatal injuries to workers\n2025/26p  (142 in 2014/15)"),
    ("58,298", "reported non-fatal injuries\nto employees, 2025/26p"),
    ("61.8%", "of fatal injuries, 2021/22–2025/26,\nfrom just 3 accident kinds"),
    ("29.0%", "of non-fatal reports were\nspecified injuries (23.8% in 2014/15)"),
]
for i, (v, label) in enumerate(cards):
    x = 0.035 + i * 0.238
    a = fig.add_axes([x, 0.815, 0.222, 0.072]); a.axis("off")
    a.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.02",
                               fc="white", ec=GOLD, lw=1.6))
    a.text(0.5, 0.68, v, ha="center", va="center", fontsize=27, weight="bold", color=GREEN)
    a.text(0.5, 0.27, label, ha="center", va="center", fontsize=11.5, color=MUTED)

def panel(rect, title, subtitle):
    a = fig.add_axes(rect); a.set_facecolor("white")
    for s in a.spines.values():
        s.set_color("#D8CFB8")
    a.tick_params(labelsize=12, colors=MUTED)
    a.set_title(title, fontsize=17, weight="bold", loc="left", color=INK, pad=26)
    a.text(0, 1.03, subtitle, transform=a.transAxes, fontsize=12, color=MUTED, va="bottom")
    return a

years = trend.year.tolist()
x = range(len(years))
# 1 Indexed trend
ax = panel([0.065, 0.545, 0.40, 0.205],
           "1  Non-fatal reports fell faster than fatal injuries",
           "Indexed, 2014/15 = 100. Fatal: workers. Non-fatal: employees reported.")
ax.plot(x, trend.fatal_workers / trend.fatal_workers.iloc[0] * 100,
        color=RED, lw=3, marker="o", ms=5, label="Fatal injuries")
ax.plot(x, trend.nonfatal_employees / trend.nonfatal_employees.iloc[0] * 100,
        color=GREEN, lw=3, marker="o", ms=5, label="Non-fatal reports")
ax.annotate("Covid dip\n2020/21", xy=(6, 67.5), xytext=(6.4, 78), fontsize=11, color=MUTED,
            arrowprops=dict(arrowstyle="->", color=MUTED))
ax.text(11, 91, "88.7", fontsize=13, weight="bold", color=RED, ha="right")
ax.text(11, 71, "76.8", fontsize=13, weight="bold", color=GREEN, ha="right")
ax.set_xticks([0, 3, 6, 9, 11]); ax.set_xticklabels([years[i] for i in [0, 3, 6, 9, 11]])
ax.set_ylim(60, 112); ax.grid(axis="y", alpha=.18); ax.legend(frameon=False, fontsize=11, loc="upper left")

short_f = ["Moving machinery", "Trapped / collapsing", "Struck by object",
           "Struck by vehicle", "Falls from a height"]
# 2 Fatal kinds pooled
ax = panel([0.585, 0.545, 0.375, 0.205],
           "2  Fatal risk is concentrated in 3 kinds",
           "Share of 651 fatal injuries pooled over 2021/22–2025/26.")
vals = fk.share_pct.tolist()[::-1]
bars = ax.barh(short_f, vals, color=[GOLD, GOLD, GREEN, GREEN, RED], height=0.58)
for b, v, n in zip(bars, vals, fk.fatal_5yr.tolist()[::-1]):
    ax.text(v + 0.7, b.get_y() + b.get_height() / 2, f"{v:.1f}%  ({n})",
            va="center", fontsize=12.5, weight="bold", color=INK)
ax.set_xlim(0, 38); ax.grid(axis="x", alpha=.18)
ax.set_xlabel("Share of fatal injuries (%)", fontsize=12, color=MUTED)

short_n = ["Violence", "Struck by object", "Other kind",
           "Handling / lifting", "Slips / trips"]
# 3 Non-fatal kinds pooled
ax = panel([0.145, 0.275, 0.32, 0.205],
           "3  Non-fatal volume has a different profile",
           "Share of 180,639 reports pooled over 2023/24–2025/26. Top 5 = 79.5%.")
vals = nk.share_pct.tolist()[::-1]
bars = ax.barh(short_n, vals, color=[RED, GOLD, MUTED, GOLD, GREEN], height=0.58)
for b, v in zip(bars, vals):
    ax.text(v + 0.7, b.get_y() + b.get_height() / 2, f"{v:.1f}%",
            va="center", fontsize=12.5, weight="bold", color=INK)
ax.set_xlim(0, 37); ax.grid(axis="x", alpha=.18)
ax.set_xlabel("Share of reported non-fatal injuries (%)", fontsize=12, color=MUTED)

# 4 Violence trend
ax = panel([0.585, 0.275, 0.375, 0.205],
           "4  Violence reports rose against the overall fall",
           "Acts of violence, reported non-fatal injuries to employees.")
ax.plot(x, viol.violence_all_industries, color=RED, lw=3, marker="o", ms=5,
        label="All industries")
ax.plot(x, viol.violence_health_social_work, color=GREEN, lw=3, marker="o", ms=5,
        label="Health and social work")
ax.text(11, 6450, "6,271", fontsize=13, weight="bold", color=RED, ha="right")
ax.text(11, 3750, "3,642", fontsize=13, weight="bold", color=GREEN, ha="right")
ax.set_xticks([0, 3, 6, 9, 11]); ax.set_xticklabels([years[i] for i in [0, 3, 6, 9, 11]])
ax.set_ylim(2200, 6900); ax.grid(axis="y", alpha=.18)
ax.legend(frameon=False, fontsize=11, loc="upper left")

# Insight strip: count versus rate
ax = fig.add_axes([0.035, 0.145, 0.93, 0.085]); ax.axis("off")
ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.012", fc="#FFF3D6", ec=GOLD, lw=1.6))
ax.text(0.018, 0.82, "Count is not risk:  Construction had the most fatal injuries pooled over 2021/22–2025/26 (186, 28.6%),",
        fontsize=14.5, weight="bold", color=INK, va="center")
ax.text(0.018, 0.52, "but agriculture, forestry and fishing had the highest mean annual fatal rate, 8.08 per 100,000 workers,",
        fontsize=14.5, color=INK, va="center")
ax.text(0.018, 0.22, "against 1.78 in construction.  Health and social work: 20.1% of all non-fatal reports; violence was 31.1% of its total.",
        fontsize=14.5, color=INK, va="center")

# Methodology and limitations footer
ax = fig.add_axes([0.035, 0.018, 0.93, 0.11]); ax.axis("off")
lines = [
    ("Method: ", "I downloaded RIDKIND, RIDIND and RIDHIST Excel files direct from hse.gov.uk (published 19 Nov 2026), cleaned them in Python,"),
    ("", "removed duplicate J–N and R–U industry aggregates, reconciled every breakdown to its published total, then calculated all shares in SQL."),
    ("Limitations: ", "RIDDOR non-fatal injuries are substantially under-reported (HSE estimates around half are reported) and reporting varies by sector,"),
    ("", "so sector comparisons need care. 2025/26 is provisional. Fatal counts are small and volatile year to year, hence 5-year pooling. Covid affected 2020/21–2021/22."),
    ("Source: ", "Health and Safety Executive, RIDDOR statistics tables, hse.gov.uk/statistics/tables/index.htm  •  Analysis by Emmanuel Chukwukereuba."),
]
for i, (bold, rest) in enumerate(lines):
    y = 0.92 - i * 0.20
    if bold:
        ax.text(0, y, bold, fontsize=12, weight="bold", color=GREEN, va="center")
        ax.text(0.11, y, rest, fontsize=12, color=MUTED, va="center")
    else:
        ax.text(0.11, y, rest, fontsize=12, color=MUTED, va="center")

out = ROOT / "dashboard.png"
fig.savefig(out, facecolor=CREAM)
print("saved", out)
