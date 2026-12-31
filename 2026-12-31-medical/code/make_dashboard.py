"""Dashboard: NHS Talking Therapies, England, October 2026 (1600 x 2000)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

BASE = Path(__file__).resolve().parents[1]
CLEAN = BASE / "data" / "clean"
k = json.loads((CLEAN / "kpis.json").read_text())
series = pd.read_csv(CLEAN / "england_time_series_oct2025_oct2026.csv")
icb = pd.read_csv(CLEAN / "icb_oct_2026.csv")
funnel = pd.read_csv(CLEAN / "ended_referrals_funnel_oct_2026.csv")
eth = k["outcomes"]["ethnicity_reliable_recovery_pct"]

INK = "#1c2b33"
TEAL = "#0e6e6b"
CORAL = "#c75146"
AMBER = "#d99a2b"
GREY = "#5b6b72"
BG = "#f7f4ee"
CARD = "#ffffff"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(BG)


def panel(x, y, w, h):
    ax = fig.add_axes([x, y, w, h])
    ax.set_facecolor(CARD)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(True); spine.set_color("#ddd5c7"); spine.set_linewidth(1.2)
    return ax


def heading(ax, text, sub=None):
    ax.text(0.03, 0.93, text, transform=ax.transAxes, fontsize=17,
            fontweight="bold", color=INK, va="top")
    if sub:
        ax.text(0.03, 0.83, sub, transform=ax.transAxes, fontsize=12.5,
                color=GREY, va="top")


# Header -------------------------------------------------------------------
fig.text(0.045, 0.972, "NHS Talking Therapies: the wait after the first wait",
         fontsize=30, fontweight="bold", color=INK, va="top")
fig.text(0.045, 0.942,
         "England, October 2026. Access within six weeks passes the standard,\n"
         "but most referrals never finish a course, and the second appointment is where time is lost.",
         fontsize=15.5, color=GREY, va="top", linespacing=1.45)
fig.text(0.045, 0.902,
         "Dataset source: NHS England Digital, NHS Talking Therapies Monthly Activity Data File,\n"
         "October 2026 (published 10 December 2026), with Monthly Time Series October 2025 to October 2026.",
         fontsize=12.5, color=TEAL, va="top", linespacing=1.45)

# KPI cards ----------------------------------------------------------------
cards = [
    ("160,715", "referrals received\n71.1% self-referred, 8.8% via GP"),
    ("84.1%", "accessed within 6 weeks\nstandard 75%, but 88.6% a year ago"),
    ("47.3%", "reliably recovered\ntarget 51%, about 2,018 short"),
    ("36.6%", "of ended referrals finished\na course of treatment"),
]
for i, (big, small) in enumerate(cards):
    ax = panel(0.045 + i * 0.2325, 0.795, 0.2175, 0.082)
    ax.text(0.07, 0.88, big, transform=ax.transAxes, fontsize=27,
            fontweight="bold", color=TEAL if i % 2 == 0 else CORAL, va="top")
    ax.text(0.07, 0.38, small, transform=ax.transAxes, fontsize=11.5,
            color=GREY, va="top", linespacing=1.4)

# Funnel -------------------------------------------------------------------
ax = panel(0.045, 0.615, 0.545, 0.165)
heading(ax, "Where referrals end", "155,775 referrals ended in October 2026")
labels = ["Finished a course", "Ended after one treatment", "Ended, not seen"]
vals = [57014, 41665, 55266]
shares = [36.6, 26.7, 35.5]
colours = [TEAL, AMBER, CORAL]
for i, (lab, v, s, c) in enumerate(zip(labels, vals, shares, colours)):
    y = 0.56 - i * 0.20
    ax.add_patch(Rectangle((0.03, y - 0.045), 0.94 * s / 42, 0.09,
                           transform=ax.transAxes, color=c, clip_on=True))
    ax.text(0.03, y + 0.065, f"{lab}  ", transform=ax.transAxes, fontsize=13,
            color=INK, va="bottom")
    ax.text(0.97, y + 0.065, f"{v:,}  ({s:.1f}%)", transform=ax.transAxes,
            fontsize=13, fontweight="bold", color=INK, va="bottom", ha="right")
ax.set_xlim(0, 42)
ax.text(0.03, 0.045, "Only about one in three ended referrals completed treatment.",
        transform=ax.transAxes, fontsize=12.5, color=GREY, style="italic")

# Hidden wait ---------------------------------------------------------------
ax = panel(0.615, 0.615, 0.34, 0.165)
heading(ax, "The second wait", "First to second treatment, finished courses")
rows = [("Waited over 28 days", "65.1%"),
        ("Waited over 90 days", "24.3%  (13,767 people)"),
        ("Mean gap between treatments", "22.1 days"),
        ("Step-up to high intensity, mean", "82.7 days"),
        ("High-intensity first session, mean", "69.1 days"),
        ("Low-intensity first session, mean", "9.3 days")]
for i, (lab, v) in enumerate(rows):
    y = 0.70 - i * 0.115
    ax.text(0.04, y, lab, transform=ax.transAxes, fontsize=12.5, color=INK, va="center")
    ax.text(0.96, y, v, transform=ax.transAxes, fontsize=13, fontweight="bold",
            color=CORAL if i < 2 else TEAL, va="center", ha="right")

# Trend ---------------------------------------------------------------------
ax = panel(0.045, 0.435, 0.545, 0.165)
heading(ax, "Access is slipping, recovery is flat",
        "October 2025 to October 2026, England")
months = pd.to_datetime(series.REPORTING_PERIOD_START)
ax2 = fig.add_axes([0.095, 0.462, 0.46, 0.098])
ax2.set_facecolor(CARD)
ax2.plot(months, series.Percentage_AccessingServices6WeeksFinishedCourseTreatment,
         color=TEAL, lw=2.6, marker="o", ms=4)
ax2.plot(months, series.Percentage_ReliableRecovery, color=CORAL, lw=2.6,
         marker="o", ms=4)
ax2.axhline(75, color=TEAL, lw=1, ls="--", alpha=0.6)
ax2.axhline(51, color=CORAL, lw=1, ls="--", alpha=0.6)
ax2.set_ylim(40, 95)
ax2.tick_params(labelsize=10.5, colors=GREY)
for s in ["top", "right"]:
    ax2.spines[s].set_visible(False)
for s in ["left", "bottom"]:
    ax2.spines[s].set_color("#ccc4b4")
ax2.set_xticks([months.iloc[0], months.iloc[6], months.iloc[-1]])
ax2.set_xticklabels(["Oct 2025", "Apr 2026", "Oct 2026"])
ax2.annotate("Within 6 weeks: 88.6% to 84.1%", xy=(months.iloc[-1], 84.1),
             xytext=(-215, 12), textcoords="offset points", fontsize=12,
             color=TEAL, fontweight="bold")
ax2.annotate("Reliable recovery: 47.0% to 47.3% (target 51%)",
             xy=(months.iloc[-1], 47.3), xytext=(-300, -22),
             textcoords="offset points", fontsize=12, color=CORAL, fontweight="bold")

# ICB variation --------------------------------------------------------------
ax = panel(0.615, 0.435, 0.34, 0.165)
heading(ax, "Variation across 36 ICBs", "October 2026, ICB counts rounded to nearest 5")
lines = [
    "Reliable recovery: 41% in Lancashire",
    "and South Cumbria to 53% in Coventry",
    "and Warwickshire and Essex.",
    "Only 9 of 36 ICBs meet the 51% recovery",
    "target; 30 of 36 meet the 75% six-week",
    "standard (lowest 28%, Shropshire,",
    "Telford and Wrekin).",
    "Herefordshire and Worcestershire:",
    "90% within six weeks, 47% reliable",
    "recovery, 71% reliable improvement.",
]
ax.text(0.04, 0.76, "\n".join(lines), transform=ax.transAxes, fontsize=12.2,
        color=INK, va="top", linespacing=1.42)

# Ethnicity + appointments ----------------------------------------------------
ax = panel(0.045, 0.255, 0.545, 0.165)
heading(ax, "Recovery is not equal", "Reliable recovery by ethnic group, finished courses")
groups = list(eth.keys())
vals = list(eth.values())
for i, (g, v) in enumerate(zip(groups, vals)):
    y = 0.66 - i * 0.13
    ax.add_patch(Rectangle((0.03, y - 0.025), 0.94 * v / 58, 0.05,
                           transform=ax.transAxes,
                           color=TEAL if v >= 48 else CORAL, clip_on=True))
    ax.text(0.03, y + 0.045, g, transform=ax.transAxes, fontsize=12.5,
            color=INK, va="bottom")
    ax.text(0.97, y + 0.045, f"{v:.1f}%", transform=ax.transAxes, fontsize=12.5,
            fontweight="bold", color=INK, va="bottom", ha="right")
ax.set_xlim(0, 58)
ax.text(0.03, 0.035, "A 6.6 percentage point gap between White and Other groups.",
        transform=ax.transAxes, fontsize=12.5, color=GREY, style="italic")

ax = panel(0.615, 0.255, 0.34, 0.165)
heading(ax, "Appointments in October", "745,645 appointments recorded")
rows = [("Attended", "73.8%"),
        ("Cancelled by patient", "10.8%"),
        ("Did not attend", "8.2%  (60,945)"),
        ("Cancelled by provider", "5.9%"),
        ("Telephone or video", "74.9% of modes"),
        ("Face to face", "19.9% of modes"),
        ("Waiting for treatment", "137,277 people"),
        ("Waiting over 18 weeks", "7,072 people")]
for i, (lab, v) in enumerate(rows):
    y = 0.70 - i * 0.088
    ax.text(0.04, y, lab, transform=ax.transAxes, fontsize=12.3, color=INK, va="center")
    ax.text(0.96, y, v, transform=ax.transAxes, fontsize=12.5, fontweight="bold",
            color=TEAL, va="center", ha="right")

# Limitations and recommendation ---------------------------------------------
ax = panel(0.045, 0.075, 0.91, 0.165)
ax.text(0.02, 0.93, "Limitations", transform=ax.transAxes, fontsize=16,
        fontweight="bold", color=INK, va="top")
ax.text(0.02, 0.80,
        "Monthly activity counts are not one cohort: referrals received, accessed and ended in October are different groups of people.\n"
        "Waiting and outcome measures cover referrals finishing a course, so people still waiting or who dropped out are not in those rates.\n"
        "ICB counts are rounded to the nearest 5 and small values suppressed, so ICB sums differ from England totals by up to 15.\n"
        "Ethnicity rates are published percentages without group denominators in this file, so they cannot be reweighted here.\n"
        "Case mix, severity and deprivation are not in this dataset, so ICB differences are not adjusted for need.",
        transform=ax.transAxes, fontsize=12.8, color=GREY, va="top", linespacing=1.55)
ax.text(0.02, 0.30, "Recommendation", transform=ax.transAxes, fontsize=16,
        fontweight="bold", color=INK, va="top")
ax.text(0.02, 0.175,
        "Manage the second wait and step-up queue as formally as first access, and review why over a third of ended referrals were never seen.\n"
        "Closing the recovery gap needs about 2,018 more reliable recoveries a month at current volumes, before any growth in referrals.",
        transform=ax.transAxes, fontsize=12.8, color=INK, va="top", linespacing=1.55)

# Footer ----------------------------------------------------------------------
fig.text(0.045, 0.032, "Analysis by Emmanuel Chukwukereuba", fontsize=14,
         color=INK, fontweight="bold")
fig.text(0.955, 0.032, "CLE", fontsize=14, color=TEAL, fontweight="bold", ha="right")
fig.text(0.045, 0.014,
         "Source: NHS England Digital, NHS Talking Therapies Monthly Statistics, Performance October 2026.",
         fontsize=11, color=GREY)

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print("saved", BASE / "dashboard.png")
