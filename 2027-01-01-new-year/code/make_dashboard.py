import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE / "data/clean/kpis.json").read_text())
sec = {s["sector"]: s for s in k["sectors"]}

W, H = 1600, 1810
BG = (247, 244, 238); INK = (32, 38, 34); MUT = (96, 102, 96)
GREEN = (18, 77, 54); GOLD = (196, 144, 44); TEAL = (28, 122, 110)
CARD = (255, 255, 255); LINE = (220, 214, 200); SOFT = (234, 240, 233)
RED = (168, 62, 48)

def font(sz, bold=False):
    n = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{n}", sz)

img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)

def wrap(text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, f, fill=INK, width=None, lh=None):
    lh = lh or int(f.size * 1.32)
    for ln in (wrap(s, f, width) if width else [s]):
        d.text((x, y), ln, font=f, fill=fill); y += lh
    return y

def card(x, y, w, h, fill=CARD):
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=fill, outline=LINE, width=2)

# Header
d.rectangle([0, 0, W, 14], fill=GOLD)
y = text(64, 42, "The January reset: what the New Year", font(48, True), GREEN)
y = text(64, y + 2, "does to shop spending, Great Britain", font(48, True), GREEN)
y = text(64, y + 10, "January 2026 against December 2025, and every January since 2001",
         font(30), MUT)
y = text(64, y + 12, "Dataset source: ONS Retail Sales Index Pounds Data, average weekly "
         "sales, not seasonally adjusted (November 2026 release, published "
         "18 December 2026). Excluding automotive fuel unless stated.",
         font(21), MUT, width=1472)

# KPI cards
kpis = [("-22.1%", "January 2026 weekly sales\nagainst December 2025"),
        ("-28.1%", "typical January drop\n(median, 2015 to 2026)"),
        ("£2,461m", "less spent per week\nin January than December"),
        ("+6.6%", "January 2026 against\nJanuary 2025 (volume +5.4%)")]
ky, cw, ch = y + 26, 356, 168
for i, (big, small) in enumerate(kpis):
    cx = 64 + i * (cw + 16)
    card(cx, ky, cw, ch, SOFT if i % 2 == 0 else CARD)
    d.rectangle([cx, ky, cx + cw, ky + 8], fill=GREEN if i % 2 == 0 else GOLD)
    text(cx + 24, ky + 24, big, font(52, True), GREEN)
    yy = ky + 94
    for ln in small.split("\n"):
        text(cx + 24, yy, ln, font(21), MUT); yy += 28

# Left chart: January drop history 2015-2026
import csv
hist = {int(r["january_year"]): float(r["jan_vs_prev_dec_pct"])
        for r in csv.DictReader(open(BASE / "data/clean/january_drop_history.csv"))}
ly = ky + ch + 30
card(64, ly, 760, 605)
text(96, ly + 24, "Every January falls. 2026 fell least", font(30, True))
text(96, ly + 64, "Weekly sales, January against previous December (%)", font(21), MUT)
years = list(range(2015, 2027))
bx0, bw, gap, base_y, top_y = 110, 40, 14, ly + 470, ly + 120
for i, yr in enumerate(years):
    v = hist[yr]; h = (abs(v) / 36) * (base_y - top_y)
    x = bx0 + i * (bw + gap)
    d.rounded_rectangle([x, base_y - h, x + bw, base_y], 6,
                        fill=GOLD if yr == 2026 else TEAL)
    text(x - 4, base_y + 10, str(yr)[2:], font(19), MUT)
    if yr in (2015, 2021, 2026):
        text(x - 14, base_y - h - 34, f"{v:.0f}%", font(20, True),
             GREEN if yr == 2026 else MUT)
d.line([96, base_y, 792, base_y], fill=LINE, width=2)
text(96, base_y + 42, "Smallest January drop since 2001. The previous smallest "
     "was January 2024, at -24.1%.", font(21), MUT, width=680)

# Right chart: sector drops vs typical
card(856, ly, 680, 605)
text(888, ly + 24, "Where January bites", font(30, True))
text(888, ly + 64, "January 2026 drop, against the typical January", font(21), MUT)
rows = [("Clothing", "clothing"), ("Non-food stores", "non_food_stores"),
        ("Alcohol and tobacco shops", "alcohol_tobacco_shops"),
        ("Chemists", "chemists"), ("Food stores", "food_stores"),
        ("Non-store (online led)", "non_store"),
        ("Household goods", "household_goods")]
ry = ly + 118
for label, key in rows:
    s = sec[key]
    text(888, ry, label, font(21))
    bx, bw2 = 888, 420
    d.rounded_rectangle([bx, ry + 30, bx + bw2, ry + 48], 6, fill=(238, 234, 224))
    d.rounded_rectangle([bx, ry + 30, bx + bw2 * abs(s["jan_2026_vs_dec_2025_pct"]) / 45,
                         ry + 48], 6, fill=GREEN)
    mx = bx + bw2 * abs(s["median_jan_drop_2015_2026_pct"]) / 45
    d.line([mx, ry + 26, mx, ry + 52], fill=RED, width=4)
    text(bx + bw2 + 16, ry + 24, f"{s['jan_2026_vs_dec_2025_pct']:.1f}%", font(21, True), GREEN)
    ry += 60
text(888, ry + 2, "Red mark: typical January. Household goods "
     "barely fell, down 0.6% against a typical 7.6%.",
     font(21), MUT, width=616)

# Findings
fy = ly + 635
card(64, fy, 1472, 345, SOFT)
text(96, fy + 24, "What the numbers say", font(30, True), GREEN)
findings = [
    "December 2025 was flat, up 0.0% on December 2024, while January 2026 "
    "rose 6.6% in value and 5.4% in volume. A soft Christmas and a strong "
    "January together produced the smallest January drop since 2001.",
    "Non-food stores supplied 62.8% of the £2,461m weekly fall, food stores "
    "25.7% and non-store retailing 11.5%. Non-store sales still rose 14.6% "
    "on January 2025, the fastest growth of any sector here.",
    "Alcohol and tobacco shops fell 23.7% from December, far less than their "
    "typical 42.2% January drop, but January sales were still 6.0% below a "
    "year earlier. Chemists rose 13.1% year on year.",
    "January is normally the quietest month: weekly sales run at 87.7% of an "
    "average month, against 126.4% in December (median, 2015 to 2025).",
]
yy = fy + 74
for f in findings:
    text(96, yy, "•", font(22, True), GOLD)
    yy = text(126, yy, f, font(22), INK, width=1370) + 8

# Limitations and footer
yy = text(64, fy + 367, "Limitations: not seasonally adjusted weekly averages, so the "
          "number of trading weeks and where Christmas falls move each January. "
          "Value figures include price changes; volume is shown where it matters. "
          "Great Britain only, and shops and online retail only, so pubs, "
          "restaurants, gyms and travel are outside this dataset.",
          font(21), MUT, width=1472)
d.line([64, H - 84, W - 64, H - 84], fill=LINE, width=2)
text(64, H - 64, "Analysis by Emmanuel Chukwukereuba", font(24, True), GREEN)
tw = d.textlength("CLE", font=font(28, True))
text(W - 64 - tw, H - 66, "CLE", font(28, True), GOLD)
img.save(BASE / "dashboard.png")
print("saved", BASE / "dashboard.png", "findings end", yy)
