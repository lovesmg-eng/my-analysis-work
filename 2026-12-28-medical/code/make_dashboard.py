"""Dashboard: NHS Cancer Waiting Times, England, October 2026."""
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
eng = {r["standard"]: r for r in k["england_october"]}
routes = pd.read_csv(CLEAN / "62d_by_route.csv")
cancer = pd.read_csv(CLEAN / "62d_by_cancer_type.csv")
trend = pd.read_csv(CLEAN / "england_monthly_apr_oct_2026.csv")
regions = pd.read_csv(CLEAN / "62d_by_region.csv")

NAVY = "#10243e"; BLUE = "#005eb8"; PURPLE = "#6c3483"; ORANGE = "#e67e22"
RED = "#c0392b"; GREY = "#5d6d7e"; LIGHT = "#eef3f8"; GOLD = "#c9a227"

fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor("white")

# Header band
fig.patches.append(Rectangle((0, 0.848), 1, 0.152, transform=fig.transFigure,
                             facecolor=NAVY, edgecolor="none", zorder=0))
fig.text(0.045, 0.968, "NHS CANCER WAITING TIMES", fontsize=21, weight="bold",
         color="#7fb3e0")
fig.text(0.045, 0.942, "Diagnosis is close to standard.\nTreatment within 62 days is not.",
         fontsize=34, weight="bold", color="white", va="top", linespacing=1.12)
fig.text(0.045, 0.856,
         "Dataset source: NHS England Cancer Waiting Times dataset  |  England, October 2026 (provisional), published 17 December 2026",
         fontsize=13.5, color="#cfe0f1")

# KPI cards
cards = [
    ("70.8%", "started treatment\nwithin 62 days", "standard: 85%", RED),
    ("8,830", "patients started\nafter 62 days", "of 30,209 treated", NAVY),
    ("2,328", "waited more\nthan 104 days", "26% of all breaches", PURPLE),
    ("11 of 121", "providers met\nthe 85% standard", "50+ patients treated", BLUE),
]
for i, (big, label, sub, colour) in enumerate(cards):
    x = 0.045 + i * 0.2325
    fig.patches.append(FancyBboxPatch(
        (x, 0.752), 0.2125, 0.082, transform=fig.transFigure,
        boxstyle="round,pad=0.004,rounding_size=0.008",
        facecolor=LIGHT, edgecolor="#d5dde6", zorder=1))
    fig.patches.append(Rectangle((x, 0.752), 0.008, 0.082,
                                 transform=fig.transFigure, facecolor=colour,
                                 edgecolor="none", zorder=2))
    fig.text(x + 0.02, 0.818, big, fontsize=30, weight="bold", color=NAVY)
    fig.text(x + 0.02, 0.790, label, fontsize=13.5, color=NAVY, va="top",
             linespacing=1.25)
    fig.text(x + 0.02, 0.756, sub, fontsize=12.5, weight="bold", color=colour)

# Pathway vs standard
fig.text(0.045, 0.730, "The pathway: where the standard is missed", fontsize=21,
         weight="bold", color=NAVY)
ax = fig.add_axes([0.30, 0.608, 0.62, 0.115])
labels = ["62-day referral\nto treatment", "28-day Faster\nDiagnosis",
          "31-day decision\nto treat"]
vals = [eng["62D"]["performance_pct"], eng["FDS"]["performance_pct"],
        eng["31D"]["performance_pct"]]
stds = [85, 80, 96]
colours = [RED, ORANGE, BLUE]
ax.barh(labels, vals, color=colours, height=0.55)
for i, (v, s) in enumerate(zip(vals, stds)):
    ax.plot([s, s], [i - 0.34, i + 0.34], color=NAVY, lw=3)
    ax.text(v - 1.5, i, f"{v:.1f}%", va="center", ha="right", fontsize=15,
            weight="bold", color="white")
    ax.text(s + 1.2, i, f"standard {s}%", va="center", fontsize=13.5,
            weight="bold", color=NAVY)
ax.set_xlim(0, 118)
ax.tick_params(labelsize=13.5)
for spine in ["top", "right", "left"]:
    ax.spines[spine].set_visible(False)
ax.grid(axis="x", color="#e3e9f0"); ax.set_axisbelow(True)

# Route chart (left) and cancer type chart (right)
fig.text(0.045, 0.578, "62-day by referral route (%)", fontsize=19,
         weight="bold", color=NAVY)
ax2 = fig.add_axes([0.205, 0.445, 0.27, 0.115])
order = ["Screening", "Urgent Suspected Cancer", "Consultant Upgrade"]
short = ["Screening", "Urgent suspected\ncancer", "Consultant\nupgrade"]
rv = [float(routes.loc[routes.Referral_Route_or_Stage == o,
                        "performance_pct"].iloc[0]) for o in order]
ax2.barh(short, rv, color=[PURPLE, RED, BLUE], height=0.55)
ax2.axvline(85, color=NAVY, ls="--", lw=1.6)
ax2.text(84, 2.45, "85% standard", fontsize=11, color=NAVY, ha="right")
for i, v in enumerate(rv):
    ax2.text(v + 1.2, i, f"{v:.1f}%", va="center", fontsize=13.5,
             weight="bold", color=NAVY)
ax2.set_xlim(0, 104); ax2.tick_params(labelsize=12.5)
for spine in ["top", "right", "left"]:
    ax2.spines[spine].set_visible(False)
ax2.grid(axis="x", color="#e3e9f0"); ax2.set_axisbelow(True)

fig.text(0.545, 0.578, "Lowest 62-day rates by cancer type (%)", fontsize=19,
         weight="bold", color=NAVY)
ax3 = fig.add_axes([0.685, 0.425, 0.235, 0.135])
worst = cancer.head(6).iloc[::-1]
names = [n.replace("Upper Gastrointestinal - ", "Upper GI ")
         .replace("Urological - ", "Urological ") for n in worst.Cancer_Type]
ax3.barh(names, worst.performance_pct, color=ORANGE, height=0.58)
ax3.axvline(85, color=NAVY, ls="--", lw=1.6)
for i, v in enumerate(worst.performance_pct):
    ax3.text(v + 1.2, i, f"{v:.1f}%", va="center", fontsize=12.5,
             weight="bold", color=NAVY)
ax3.set_xlim(0, 102); ax3.tick_params(labelsize=12)
for spine in ["top", "right", "left"]:
    ax3.spines[spine].set_visible(False)
ax3.grid(axis="x", color="#e3e9f0"); ax3.set_axisbelow(True)

# Trend (left) and regions (right)
fig.text(0.045, 0.398, "April to October 2026: slow progress", fontsize=19,
         weight="bold", color=NAVY)
ax4 = fig.add_axes([0.055, 0.278, 0.43, 0.10])
months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
for std, colour, lab in [("31D", BLUE, "31-day"), ("FDS", ORANGE, "28-day"),
                         ("62D", RED, "62-day")]:
    g = trend[trend.standard == std]
    ax4.plot(months, g.performance_pct, marker="o", lw=2.6, color=colour,
             label=f"{lab}: {g.performance_pct.iloc[-1]:.1f}%")
ax4.set_ylim(66, 96); ax4.set_ylabel("% within standard", fontsize=11.5)
ax4.tick_params(labelsize=12)
ax4.legend(frameon=False, fontsize=12, loc="lower right", ncol=3,
           bbox_to_anchor=(1.02, -0.34))
for spine in ["top", "right"]:
    ax4.spines[spine].set_visible(False)
ax4.grid(axis="y", color="#e3e9f0"); ax4.set_axisbelow(True)

fig.text(0.545, 0.398, "62-day by region (%)", fontsize=19, weight="bold",
         color=NAVY)
y = 0.372
for _, r in regions.sort_values("performance_pct", ascending=False).iterrows():
    name = r.Parent_Org.replace("And", "and").replace("Of", "of")
    colour = RED if r.performance_pct < 68 else NAVY
    fig.text(0.545, y, name, fontsize=13.5, color=NAVY)
    fig.text(0.955, y, f"{r.performance_pct:.1f}%", fontsize=13.5,
             weight="bold", color=colour, ha="right")
    y -= 0.0215

# Findings and footer
fig.text(0.045, 0.228, "What stands out", fontsize=21, weight="bold", color=NAVY)
fig.text(0.045, 0.208,
         "The combined 62-day figure flatters the main route: urgent suspected cancer referrals are at 65.1%, while consultant\n"
         "upgrades at 81.0% pull the average up. Four cancer types, breast, lung, prostate and lower gastrointestinal, hold 57%\n"
         "of all 62-day breaches. Closing the gap in October alone needed 4,299 more patients treated within 62 days; the\n"
         "Midlands, at 66.9%, is second lowest in England.",
         fontsize=15, color="#22364f", va="top", linespacing=1.45)
fig.text(0.045, 0.112,
         "Limitations: October 2026 is provisional and may be revised; shared pathways are split between providers, so some counts are\n"
         "fractional; provider and cancer-type comparisons are not adjusted for case mix.",
         fontsize=13, color=GREY, va="top", linespacing=1.4)
fig.text(0.045, 0.072,
         "Recommendation: track the urgent suspected cancer route separately from the combined figure, and focus recovery capacity\n"
         "on breast, lung, prostate and lower gastrointestinal pathways first.",
         fontsize=13.5, color=NAVY, va="top", linespacing=1.4)
fig.patches.append(Rectangle((0.045, 0.032), 0.91, 0.0028,
                             transform=fig.transFigure, facecolor=GOLD,
                             edgecolor="none"))
fig.text(0.045, 0.012, "Analysis by Emmanuel Chukwukereuba", fontsize=15,
         weight="bold", color=NAVY)
fig.text(0.955, 0.012, "CLE", fontsize=17, weight="bold", color=BLUE, ha="right")

fig.savefig(BASE / "dashboard.png", facecolor="white")
print("saved", BASE / "dashboard.png")
