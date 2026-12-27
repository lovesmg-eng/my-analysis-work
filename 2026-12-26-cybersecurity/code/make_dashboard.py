import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
k = json.loads((BASE / "data/clean/kpis.json").read_text())
monthly = pd.read_csv(BASE / "data/clean/monthly_2026_forensic.csv")
fam = pd.read_csv(BASE / "data/clean/cwe_family_shares.csv")

GREEN, GOLD, CREAM, INK, RED, TEAL, GREY = "#0B3D2E", "#C9A227", "#FAF6EC", "#1C2420", "#C0392B", "#17806D", "#5C665F"
fig = plt.figure(figsize=(16, 20), dpi=100)
fig.patch.set_facecolor(CREAM)

def box(x, y, w, h, fc="white", ec="#E3DCC8"):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
                                      fc=fc, ec=ec, lw=1.2, transform=fig.transFigure, zorder=1))

def text(x, y, s, size=15, color=INK, weight="normal", ha="left", va="top", style="normal"):
    fig.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, style=style, zorder=5)

# Header band
fig.patches.append(plt.Rectangle((0, 0.875), 1, 0.125, fc=GREEN, transform=fig.transFigure, zorder=1))
fig.patches.append(plt.Rectangle((0, 0.868), 1, 0.007, fc=GOLD, transform=fig.transFigure, zorder=2))
text(0.045, 0.978, "CYBERSECURITY  ·  26 DEC 2026", 15, GOLD, "bold")
text(0.045, 0.958, "Patch and move on is over:", 40, "white", "bold")
text(0.045, 0.918, "now you must prove what happened", 40, "#F2D98C", "bold")
text(0.045, 0.888, "CISA Known Exploited Vulnerabilities catalogue", 15, "#D8E6DE")
text(0.045, 0.864, "Question: is fixing the flaw still enough, and what kind of weakness is being exploited now?", 16, INK, "bold")

# KPI cards
cards = [
    ("162", "of 383 additions in 2026 flagged\nfor forensic triage (42.3%)", RED),
    ("67.9%", "of additions since 1 July 2026\n(161 of 237) need triage", RED),
    ("3 days", "deadline on every single\nforensic-triage CVE (162 of 162)", GREEN),
    ("18.5%", "identity and access flaws in 2026\nwas 6.4% in 2021–22", TEAL),
]
for i, (big, label, col) in enumerate(cards):
    x = 0.045 + i * 0.2325
    box(x, 0.755, 0.2175, 0.092)
    fig.patches.append(plt.Rectangle((x, 0.840), 0.2175, 0.007, fc=col, transform=fig.transFigure, zorder=3))
    text(x + 0.014, 0.830, big, 34, col, "bold")
    text(x + 0.014, 0.792, label, 12.5, GREY)

# Chart 1: monthly stacked
box(0.045, 0.505, 0.565, 0.235)
text(0.065, 0.728, "1  Forensic triage arrived in late June, then became the norm", 16.5, INK, "bold")
text(0.065, 0.708, "2026 additions by month. First “Yes” flag: 25 June 2026. None before it in the whole catalogue.", 12, GREY)
ax = fig.add_axes([0.085, 0.535, 0.50, 0.150], zorder=10); ax.set_facecolor("white")
labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec*"]
no = monthly.additions - monthly.forensic_yes
ax.bar(labels, no, color="#CBD8CF", label="No triage flag")
ax.bar(labels, monthly.forensic_yes, bottom=no, color=RED, label="Forensic triage: Yes")
for i, r in monthly.iterrows():
    ax.text(i, r.additions + 1.2, str(int(r.additions)), ha="center", fontsize=10, fontweight="bold", color=INK)
ax.set_ylim(0, 66); ax.set_ylabel("CVEs added", fontsize=11, color=GREY)
ax.tick_params(labelsize=10.5, colors=GREY)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
for s in ["left", "bottom"]: ax.spines[s].set_color("#CBD8CF")
ax.grid(axis="y", color="#EDE7D6", lw=0.8); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=10.5, loc="upper left", ncols=2)
text(0.065, 0.518, "*December to 23 Dec only (57 additions, 66.7% triage).", 11, GREY, style="italic")

# Right panel: what triage means in data
box(0.630, 0.505, 0.325, 0.235)
text(0.650, 0.728, "What the flag changes", 16.5, GREEN, "bold")
bullets = [
    "Every triage CVE carries the same",
    "3-day deadline. No exceptions in 162.",
    "",
    "Non-triage 2026 median: 14 days.",
    "",
    "81 vendors affected. Microsoft 12,",
    "Cisco 9, Mitel 9, Linux 7, Fortinet 7.",
    "",
    "Known ransomware use is lower in",
    "the triage group (5.6% vs 9.5%), so",
    "this is not only a ransomware rule.",
]
text(0.650, 0.700, "\n".join(bullets), 13.5, INK)

# Chart 2: family shift
box(0.045, 0.255, 0.565, 0.235)
text(0.065, 0.478, "2  Exploited weakness is moving from memory to identity", 16.5, INK, "bold")
text(0.065, 0.458, "Share of additions in each period. A CVE can sit in more than one family, so shares do not sum to 100%.", 12, GREY)
order = ["Memory safety", "Injection and code", "Identity and access", "Deserialisation", "Path traversal", "SSRF", "Unrestricted upload"]
piv = fam[fam.family.isin(order)].pivot(index="family", columns="period", values="share_pct").loc[order]
ax2 = fig.add_axes([0.225, 0.278, 0.345, 0.160], zorder=10); ax2.set_facecolor("white")
y = range(len(order))
ax2.barh([i + 0.2 for i in y], piv["2021-22"], height=0.38, color="#9DB4A6", label="2021–22 (n=866)")
ax2.barh([i - 0.2 for i in y], piv["2026"], height=0.38, color=GREEN, label="2026 (n=383)")
for i, f in enumerate(order):
    ax2.text(piv.loc[f, "2021-22"] + 0.5, i + 0.2, f"{piv.loc[f,'2021-22']:.1f}%", va="center", fontsize=10, color=GREY)
    ax2.text(piv.loc[f, "2026"] + 0.5, i - 0.2, f"{piv.loc[f,'2026']:.1f}%", va="center", fontsize=10.5, fontweight="bold", color=GREEN)
ax2.set_yticks(list(y)); ax2.set_yticklabels(order, fontsize=11, color=INK)
ax2.invert_yaxis(); ax2.set_xlim(0, 34); ax2.set_xlabel("Share of additions (%)", fontsize=11, color=GREY)
ax2.tick_params(labelsize=10.5, colors=GREY)
for s in ["top", "right"]: ax2.spines[s].set_visible(False)
for s in ["left", "bottom"]: ax2.spines[s].set_color("#CBD8CF")
ax2.grid(axis="x", color="#EDE7D6", lw=0.8); ax2.set_axisbelow(True)
ax2.legend(frameon=False, fontsize=10.5, loc="lower right")

# Right panel findings
box(0.630, 0.255, 0.325, 0.235)
text(0.650, 0.478, "Key findings", 16.5, GREEN, "bold")
findings = [
    "• Memory safety: 28.1% → 13.1%.",
    "• Identity and access: 6.4% → 18.5%,",
    "  nearly three times the share.",
    "• Injection and code: 13.6% → 20.1%.",
    "• SSRF: 0.9% → 3.9% (15 CVEs).",
    "• No CWE recorded fell to 2.3%",
    "  (was 12.8%), so tagging improved.",
    "",
    "Attackers need a login or a way in,",
    "not only a memory bug.",
]
text(0.650, 0.450, "\n".join(findings), 13.5, INK)

# Method / limitations / recommendation
box(0.045, 0.075, 0.910, 0.165)
text(0.065, 0.228, "Method  ·  KPIs  ·  Limitations  ·  Recommendation", 16.5, GREEN, "bold")
method = (
    "Dataset source: CISA Known Exploited Vulnerabilities catalogue, version 2026.12.23, released 23 December 2026.\n"
    "Period analysed: additions from 3 November 2021 to 23 December 2026 (1,867 records).\n"
    "KPIs: forensic share = records flagged for forensic triage divided by additions in the period. Remediation window = due date minus\n"
    "date added. Family share = records with at least one CWE in that family divided by additions in the period.\n"
    "Limitations: the catalogue covers known exploited vulnerabilities only. The triage flag and 3-day deadline reflect United States\n"
    "federal policy. Earlier records include backfilled flaws and weaker CWE tagging, so family shifts show direction, not exact risk.\n"
    "Recommendation: pair emergency patching with evidence capture, preserve logs, check for compromise, and review identity controls."
)
text(0.065, 0.203, method, 12.8, INK)

text(0.045, 0.058, "Dataset source: CISA Known Exploited Vulnerabilities catalogue 2026.12.23, additions 3 Nov 2021 to 23 Dec 2026.", 12, GREY)
text(0.045, 0.032, "Analysis by Emmanuel Chukwukereuba", 16, INK, "bold")
text(0.955, 0.032, "CLE", 18, GREEN, "bold", ha="right")
fig.savefig(BASE / "dashboard.png", facecolor=CREAM)
print("saved", BASE / "dashboard.png")
