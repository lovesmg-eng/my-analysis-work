"""Light editorial design (rotated from 24 Dec dark teal). 1600x2000 portrait."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
k = json.loads((BASE / "data/clean/kpis.json").read_text())
spec = pd.read_csv(BASE / "data/clean/specialty_incomplete.csv")
prov = pd.read_csv(BASE / "data/clean/provider_incomplete_min5000.csv")
bands = pd.read_csv(BASE / "data/clean/weekly_bands_england_incomplete.csv")

BG, NAVY, CORAL, TEAL, GOLD, GREY = "#FFF7EA", "#16324F", "#E4572E", "#17877B", "#E9B44C", "#5A6B7A"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": NAVY,
                     "axes.edgecolor": "#C9D4DC", "axes.labelcolor": NAVY,
                     "xtick.color": GREY, "ytick.color": NAVY})
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(BG)

fig.text(0.05, 0.965, "THE WAITING LIST IS A FLOW PROBLEM", fontsize=40, fontweight="bold", color=NAVY)
fig.text(0.05, 0.940, "My own analysis of the raw NHS England RTT full extract, October 2026", fontsize=19, color=GREY)
fig.text(0.05, 0.918, "Question: is the list big because of demand, throughput, or where patients wait longest?",
         fontsize=19, fontweight="bold", color=CORAL)

kpis = [(f"{k['incomplete_reported_england']/1e6:.2f}m", "incomplete pathways\nreported, England"),
        (f"{k['pct_le18']:.1f}%", "waiting up to\n18 weeks"),
        (f"{k['inflow_per_100_completed']:.0f} : 100", "new pathways per\n100 completed in Oct"),
        (f"{k['gt52']:,.0f}", "waiting over\n52 weeks")]
for i, (v, lab) in enumerate(kpis):
    x = 0.05 + i * 0.24
    fig.patches.append(plt.Rectangle((x, 0.845), 0.21, 0.055, transform=fig.transFigure,
                                     facecolor="white", edgecolor="#E3D9C6", linewidth=1.2, zorder=0))
    fig.text(x + 0.105, 0.878, v, ha="center", fontsize=27, fontweight="bold", color=NAVY)
    fig.text(x + 0.105, 0.852, lab, ha="center", va="bottom", fontsize=12.5, color=GREY)

def style(ax, title):
    ax.set_facecolor("white"); ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=10)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=11)

# 1 Specialty volume, colour = performance
ax = fig.add_axes([0.20, 0.585, 0.75, 0.225]); style(ax, "Five specialties hold 45.4% of the list. Colour shows % within 18 weeks")
top = spec.head(8).iloc[::-1]
cols = [CORAL if p < 62 else GOLD if p < 68 else TEAL for p in top["pct_le18"]]
labels = (top["Treatment Function Name"].str.replace(" Service", "")
          .replace({"Other - Medicals": "Other medical", "Other - Surgicals": "Other surgical"}))
ax.barh(labels, top["incomplete"] / 1000, color=cols, height=0.62)
for y, (v, p) in enumerate(zip(top["incomplete"] / 1000, top["pct_le18"])):
    ax.text(v + 12, y, f"{v:,.0f}k  ·  {p:.1f}%", va="center", fontsize=11.5, color=NAVY)
ax.set_xlim(0, 1010); ax.set_xlabel("Incomplete pathways (thousands), end of October 2026")

# 2 Flow balance
ax = fig.add_axes([0.08, 0.395, 0.40, 0.145]); style(ax, "October flow: in faster than out")
labels = ["New\npathways", "Completed\nnon-admitted", "Completed\nadmitted"]
vals = [k["new_periods"] / 1e6, k["nonadmitted"] / 1e6, k["admitted"] / 1e6]
ax.bar(labels, vals, color=[CORAL, TEAL, NAVY], width=0.58)
for x, v in enumerate(vals): ax.text(x, v + 0.05, f"{v:.2f}m", ha="center", fontsize=13, fontweight="bold")
ax.set_ylim(0, 2.2); ax.set_ylabel("Pathways (millions)")

# 3 Wait distribution cumulative
ax = fig.add_axes([0.58, 0.395, 0.37, 0.145]); style(ax, "Half wait 12.1 weeks. The tail is long")
ax.plot(bands["band_start_week"][:80], bands["cum_pct"][:80], color=NAVY, lw=2.6)
ax.fill_between(bands["band_start_week"][:80], bands["cum_pct"][:80], color=TEAL, alpha=0.18)
ax.axvline(18, color=CORAL, ls="--", lw=1.6); ax.axhline(92, color=GREY, ls=":", lw=1.4)
ax.annotate("18 weeks: 65.8%", (19, 58), fontsize=11.5, color=CORAL, fontweight="bold")
ax.annotate("92nd percentile: 37.9 wks", (34, 84), fontsize=11.5, color=NAVY)
ax.set_xlim(0, 79); ax.set_ylim(0, 102); ax.set_xlabel("Weeks waited"); ax.set_ylabel("Cumulative % of list")

# 4 Provider variation
ax = fig.add_axes([0.08, 0.235, 0.40, 0.115]); style(ax, "Provider spread is wide (143 providers, 5k+ list)")
ax.hist(prov["pct_le18"], bins=18, color=TEAL, edgecolor="white")
ax.axvline(k["provider_pct_le18_median"], color=CORAL, lw=2.4,
           label=f"Median {k['provider_pct_le18_median']:.1f}%")
ax.legend(frameon=False, fontsize=11, loc="upper left")
ax.set_xlabel("% within 18 weeks"); ax.set_ylabel("Providers")

fig.text(0.58, 0.345, "What I found", fontsize=19, fontweight="bold", color=NAVY)
findings = [
    "1. Net inflow +285k in one month:",
    "    1.89m new vs 1.60m completed.",
    "2. Trauma and orthopaedics is largest",
    "    (832k) and 17.8% of over 52 week waits.",
    "3. Oral surgery, ENT and gynaecology",
    "    have the weakest 18 week position",
    "    among large specialties.",
    "4. 16.8% already have a decision to admit,",
    "    so theatre capacity matters, not just",
    "    first appointments.",
]
fig.text(0.58, 0.330, "\n".join(findings), fontsize=13.5, va="top", color=NAVY, linespacing=1.45)

fig.text(0.05, 0.185, "Method in brief", fontsize=18, fontweight="bold", color=NAVY)
fig.text(0.05, 0.172,
         "Downloaded the NHS England Full CSV data file Oct26 (182,776 rows, 121 columns, 0 duplicates). I summed the 105 weekly\n"
         "wait bands myself, excluded 30,302 pathways commissioned outside England (NONC), used Total specialty rows only for\n"
         "national totals and specialty rows only for specialty cuts, so nothing is double counted. Median and 92nd percentile\n"
         "are interpolated from the grouped bands. Provider cut: at least 5,000 incomplete pathways. Code and clean data saved.",
         fontsize=13, va="top", color=GREY, linespacing=1.5)
fig.text(0.05, 0.075,
         "Limitations: pathways are not unique patients. Some trusts did not report, so England with missing trust estimates is\n"
         "7.40m, about 316k above the reported 7.08m analysed here. Provider mix and specialty case mix differ, so the spread\n"
         "is a prompt for review, not a league table. Net inflow is clock starts minus completions, not a pure stock change.",
         fontsize=12.5, va="top", color=GREY, linespacing=1.5)
fig.text(0.05, 0.034,
         "Source: NHS England, Consultant-led Referral to Treatment Waiting Times, October 2026, Full CSV data file Oct26.",
         fontsize=12, va="top", color=NAVY)
fig.text(0.05, 0.014, "Analysis by Emmanuel Chukwukereuba",
         fontsize=13, va="center", fontweight="bold", color=NAVY)
fig.text(0.95, 0.014, "CLE",
         fontsize=18, va="center", ha="right", fontweight="bold", color=CORAL)

fig.savefig(BASE / "dashboard.png", facecolor=BG)
print("saved", BASE / "dashboard.png")
