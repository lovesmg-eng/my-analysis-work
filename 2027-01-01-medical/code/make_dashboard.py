import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE / "data/clean/kpis.json").read_text())

W, H = 1600, 2000
BG = (250, 247, 242); INK = (38, 32, 48); MUT = (96, 88, 108)
PLUM = (92, 38, 84); AMBER = (214, 138, 44); TEAL = (24, 110, 108)
CARD = (255, 255, 255); LINE = (222, 214, 205); SOFT = (242, 233, 238)

def font(sz, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", sz)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def wrap(text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, f, fill=INK, width=None, lh=None):
    lh = lh or int(f.size * 1.32)
    lines = wrap(s, f, width) if width else [s]
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill); y += lh
    return y

def card(x, y, w, h, fill=CARD):
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=fill, outline=LINE, width=2)

# Header
d.rectangle([0, 0, W, 14], fill=AMBER)
y = text(64, 44, "People with a learning disability and autistic people", font(46, True), PLUM)
y = text(64, y + 2, "in mental health hospitals, England", font(46, True), PLUM)
y = text(64, y + 10, "November 2026: a small monthly flow, a very long stay", font(30), MUT)
y = text(64, y + 12, "Dataset source: NHS England, Assuring Transformation data tables and CSV, "
                     "November 2026 (published 17 December 2026). Counts are rounded to the nearest 5.",
         font(21), MUT, width=1472)

# KPI cards
kpis = [
    ("2,170", "people in hospital at\n30 November 2026"),
    ("1,672 days", "average total stay so far\n(about 4.6 years)"),
    ("16.8%", "had a planned transfer\nor discharge date (365)"),
    ("260", "clinically ready for discharge\nbut still in hospital (12.0%)"),
]
x, ky, cw, ch = 64, y + 26, 356, 168
for i, (big, small) in enumerate(kpis):
    cx = x + i * (cw + 16)
    card(cx, ky, cw, ch, SOFT if i % 2 == 0 else CARD)
    d.rectangle([cx, ky, cx + cw, ky + 8], fill=PLUM if i % 2 == 0 else AMBER)
    text(cx + 24, ky + 26, big, font(52, True), PLUM)
    yy = ky + 96
    for ln in small.split("\n"):
        text(cx + 24, yy, ln, font(21), MUT); yy += 28

# Left chart: length of stay
ly = ky + ch + 30
card(64, ly, 760, 560)
text(96, ly + 26, "Total length of stay so far", font(30, True), INK)
text(96, ly + 68, "Continuous period of care, all 2,170 inpatients", font(21), MUT)
bands = [("Up to 3 months", 310, TEAL), ("3 to 6 months", 255, TEAL),
         ("6 months to 1 year", 260, TEAL), ("1 to 2 years", 310, AMBER),
         ("2 to 5 years", 415, PLUM), ("5 to 10 years", 295, PLUM),
         ("More than 10 years", 320, PLUM)]
by = ly + 122
for label, n, col in bands:
    text(96, by, label, font(21), INK)
    bx, bw = 330, 330
    d.rounded_rectangle([bx, by + 2, bx + bw, by + 26], 6, fill=(238, 232, 226))
    d.rounded_rectangle([bx, by + 2, bx + int(bw * n / 450), by + 26], 6, fill=col)
    text(bx + bw + 14, by, f"{n:,}", font(21, True), INK)
    by += 48
text(96, by + 8, "61.8% have been in hospital over a year and 47.5% over two years. "
                 "320 people (14.7%) have been in for more than ten years.",
     font(22), INK, width=696)

# Right chart: distance
card(856, ly, 680, 560)
text(888, ly + 26, "Further from home, longer stay", font(30, True), INK)
text(888, ly + 68, "Share in hospital over two years, by distance", font(21), MUT)
dist = [("Up to 10km", 565, 35.4), ("10 to 20km", 285, 29.8),
        ("20 to 50km", 415, 41.0), ("50 to 100km", 300, 53.3),
        ("100km or more", 245, 65.3)]
by = ly + 132
for label, n, pct in dist:
    text(888, by, label, font(21), INK)
    bx, bw = 1080, 300
    d.rounded_rectangle([bx, by + 2, bx + bw, by + 26], 6, fill=(238, 232, 226))
    d.rounded_rectangle([bx, by + 2, bx + int(bw * pct / 100), by + 26], 6,
                        fill=AMBER if pct < 50 else PLUM)
    text(bx + bw + 14, by, f"{pct:.1f}%", font(21, True), INK)
    by += 56
text(888, by + 10, "545 people were over 50km from home, 30.1% of those with a recorded "
                   "distance. Among people 100km or more away, almost two in three "
                   "had been in hospital over two years.",
     font(22), INK, width=616)

# Middle panels
my = ly + 590
card(64, my, 760, 362)
text(96, my + 24, "Ready to leave, still waiting", font(29, True), PLUM)
bullets = [
    "Median delay after being clinically ready: 286 days. One in four waited over 550 days.",
    "95 of the 260 ready patients had already waited over a year.",
    "Housing was the primary delay reason for 80 people, 30.8% of those ready.",
    "1,740 people (80.2%) had no planned date at all; 95 planned dates were already overdue.",
]
yy = my + 76
for b in bullets:
    d.ellipse([100, yy + 9, 112, yy + 21], fill=AMBER)
    yy = text(128, yy, b, font(22), INK, width=660) + 10

card(856, my, 680, 362)
text(888, my + 24, "Reviews, coordinators and advocacy", font(29, True), PLUM)
bullets2 = [
    "480 people (22.1%) had never had a Care (Education) and Treatment Review.",
    "740 (34.1%) had no review scheduled; 285 scheduled reviews had passed.",
    "550 (25.3%) had no named care coordinator recorded.",
    "665 (30.6%) had neither an IMHA nor an IMCA advocate.",
]
yy = my + 76
for b in bullets2:
    d.ellipse([892, yy + 9, 904, yy + 21], fill=TEAL)
    yy = text(920, yy, b, font(22), INK, width=584) + 10

# Findings strip
fy = my + 392
card(64, fy, 1472, 288, SOFT)
text(96, fy + 22, "What this means", font(28, True), PLUM)
yy = text(96, fy + 64,
          "November saw 145 admissions and 175 discharges or transfers, so the stock is not "
          "growing fast. The pressure is duration. People with a learning disability only stay "
          "longest: 64.2% over two years and 27.5% over ten years, against 37.3% and 7.9% for "
          "autistic people only, who made up 115 of the 145 admissions. The Midlands held the "
          "largest share, 440 people (20.3%); Herefordshire and Worcestershire had 20. "
          "205 inpatients (9.4%) were under 18, and 89.9% were subject to the Mental Health Act.",
          font(22), INK, width=1408)
text(96, yy + 8, "Recommendation: treat discharge capacity, especially housing, and distance "
                 "from home as the main flow measures, with a planned date and a current review "
                 "for every person.",
     font(22, True), INK, width=1408)

# Limitations + footer
lyy = fy + 306
text(64, lyy, "Limitations: counts are rounded to the nearest 5 and small values suppressed, so shares are "
              "approximate. Distance was recorded for 1,810 of 2,170 people. Length of stay is time so "
              "far for people still in hospital, not completed stays. Case mix and need are not in this "
              "dataset, so group differences are not adjusted.",
     font(19), MUT, width=1472)
d.line([64, H - 78, W - 64, H - 78], fill=LINE, width=2)
text(64, H - 60, "Analysis by Emmanuel Chukwukereuba", font(22, True), INK)
tw = d.textlength("CLE", font=font(26, True))
text(W - 64 - tw, H - 62, "CLE", font(26, True), PLUM)

img.save(BASE / "dashboard.png")
print("saved", BASE / "dashboard.png")
