import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parent.parent
k = json.load(open(BASE/'data/clean/kpis.json'))
bt = pd.read_csv(BASE/'data/clean/by_test.csv')
rg = pd.read_csv(BASE/'data/clean/by_region.csv')
ts = pd.read_csv(BASE/'data/clean/england_monthly_2023_2026.csv', index_col=0, parse_dates=True)

BG, INK, TEAL, CORAL, GOLD, MUT = '#F7F3EA', '#173A3A', '#0E7C7B', '#E4572E', '#C9A227', '#5A6B6B'
fig = plt.figure(figsize=(16, 20), dpi=100); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off'); ax.set_xlim(0, 1600); ax.set_ylim(0, 2000)

ax.text(70, 1925, 'NHS DIAGNOSTIC WAITS', fontsize=25, color=TEAL, weight='bold')
ax.text(70, 1855, 'One in five patients has waited\n6 weeks or more for a test', fontsize=46, color=INK, weight='bold', va='top', linespacing=1.15)
ax.text(70, 1695, 'Dataset source: NHS England Monthly Diagnostics (DM01) dataset  |  England, October 2026, published 10 December 2026',
        fontsize=17.5, color=MUT, va='top')
ax.plot([70, 1530], [1655, 1655], color=GOLD, lw=4)

cards = [('1,870,606', 'patients waiting\nat end of October', '+4.6% on Oct 2025'),
         ('20.4%', 'waiting 6+ weeks\n381,746 patients', 'standard: under 1%'),
         ('135,182', 'waiting 13+ weeks\n7.2% of the list', '35% of 6+ week waits'),
         ('2.8 weeks', 'median wait so far\n90th percentile 10.5 wks', '38% under 2 weeks')]
for i, (big, label, sub) in enumerate(cards):
    x = 70 + i*372
    ax.add_patch(FancyBboxPatch((x, 1400), 340, 215, boxstyle='round,pad=0,rounding_size=18',
                                fc='white', ec='#E2DCCB', lw=2))
    ax.add_patch(FancyBboxPatch((x, 1593), 340, 22, boxstyle='round,pad=0,rounding_size=10',
                                fc=CORAL if i == 1 else TEAL, ec='none'))
    big_size = 33 if len(big) >= 9 else 38
    ax.text(x+24, 1555, big, fontsize=big_size, color=INK, weight='bold', va='top')
    ax.text(x+24, 1498, label, fontsize=17.5, color=INK, va='top', linespacing=1.35)
    ax.text(x+24, 1418, sub, fontsize=16.5, color=CORAL if i == 1 else MUT, va='bottom', weight='bold')

# Chart 1: pct6 by test
ax.text(70, 1345, 'Share waiting 6+ weeks, by test (%)', fontsize=25, color=INK, weight='bold', va='top')
short = {'Urodynamics - Pressures & Flows':'Urodynamics','Neurophysiology - Peripheral Neurophysiology':'Neurophysiology',
 'Cardiology - Electrophysiology':'Electrophysiology','Audiology - Audiology Assessments':'Audiology',
 'Respiratory physiology - Sleep Studies':'Sleep studies','Flexi Sigmoidoscopy':'Flexi sigmoidoscopy',
 'Colonoscopy':'Colonoscopy','Cystoscopy':'Cystoscopy','Cardiology - Echocardiography':'Echocardiography',
 'Gastroscopy':'Gastroscopy','DEXA Scan':'DEXA','Non-obstetric Ultrasound':'Ultrasound','Barium Enema':'Barium enema',
 'Magnetic Resonance Imaging':'MRI','Computed Tomography':'CT'}
d = bt.sort_values('pct6')
a1 = fig.add_axes([0.235, 0.335, 0.685, 0.30]); a1.set_facecolor(BG)
cols = [CORAL if v >= 30 else GOLD if v >= 20 else TEAL for v in d.pct6]
a1.barh([short[t] for t in d['Diagnostic Test Name']], d.pct6, color=cols, height=0.68)
a1.axvline(1, color=INK, lw=2, ls='--'); a1.text(1.4, len(d)-0.4, '1% standard', fontsize=14, color=INK)
for i, v in enumerate(d.pct6):
    a1.text(v+0.7, i, f'{v:.1f}%', va='center', fontsize=15, color=INK)
a1.set_xlim(0, 52); a1.tick_params(labelsize=16, colors=INK, length=0)
for s in a1.spines.values(): s.set_visible(False)
a1.set_xticks([0, 10, 20, 30, 40, 50]); a1.grid(axis='x', color='#DDD6C4', lw=1); a1.set_axisbelow(True)

# Chart 2: trend pct6 2023-2026
ax.text(70, 615, 'Improving, from a very high base', fontsize=25, color=INK, weight='bold', va='top')
a2 = fig.add_axes([0.065, 0.155, 0.545, 0.125]); a2.set_facecolor(BG)
a2.plot(ts.index, ts.pct6, color=TEAL, lw=3)
a2.fill_between(ts.index, ts.pct6, 1, color=TEAL, alpha=0.15)
a2.axhline(1, color=CORAL, lw=2, ls='--'); a2.text(ts.index[1], 2.2, '1% standard', fontsize=14, color=CORAL)
a2.annotate('Oct 2026: 20.4%', (ts.index[-1], ts.pct6.iloc[-1]), xytext=(-170, 28),
            textcoords='offset points', fontsize=16, color=INK, weight='bold',
            arrowprops=dict(arrowstyle='->', color=INK))
a2.set_ylim(0, 36); a2.tick_params(labelsize=15, colors=INK, length=0)
for s in a2.spines.values(): s.set_visible(False)
a2.grid(axis='y', color='#DDD6C4', lw=1); a2.set_axisbelow(True)
a2.set_ylabel('% waiting 6+ weeks', fontsize=15, color=MUT)

# Region mini table right of trend
ax.text(1030, 615, 'By region (% 6+ weeks)', fontsize=25, color=INK, weight='bold', va='top')
y = 552
for _, r in rg.iterrows():
    name = r['Regional Team Name'].replace(' Commissioning Region', '')
    ax.text(1030, y, name, fontsize=18, color=INK, va='top')
    ax.text(1530, y, f"{r.pct6:.1f}%", fontsize=18, color=CORAL if r.pct6 >= 25 else INK,
            weight='bold', va='top', ha='right')
    y -= 42

ax.text(70, 262, 'What stands out', fontsize=25, color=INK, weight='bold', va='top')
findings = ('All 15 tests sit well above the 1% standard; even CT, the best, is 8.7%. Ultrasound, MRI and audiology\n'
            'hold 59% of all 6+ week waits. Activity rose 8.9% per weekday year on year, and the 6+ week share\n'
            'fell 0.9 points, yet the list still grew by 82,145. The Midlands, at 25.2%, is second worst in England.')
ax.text(70, 218, findings, fontsize=19, color=INK, va='top', linespacing=1.45)
ax.text(70, 114, 'Limitations: month-end snapshot of waits so far, not completed waits; a patient can appear on more than one test list.\n'
                 'Recommendation: protect ultrasound, MRI and audiology capacity first, where the long-wait volume concentrates.',
        fontsize=17, color=MUT, va='top', linespacing=1.45)
ax.plot([70, 1530], [52, 52], color=GOLD, lw=3)
ax.text(70, 30, 'Analysis by Emmanuel Chukwukereuba', fontsize=19, color=INK, weight='bold', va='center')
ax.text(1530, 30, 'CLE', fontsize=22, color=TEAL, weight='bold', va='center', ha='right')
fig.savefig(BASE/'dashboard.png', facecolor=BG)
print('saved', BASE/'dashboard.png')
