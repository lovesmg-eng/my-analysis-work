"""Dashboard: HSE Costs to Britain 2024/25. Analysis by Emmanuel Chukwukereuba."""
import csv, json, pathlib, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = pathlib.Path(__file__).resolve().parents[1]
K = json.loads((BASE / "data/clean/kpis.json").read_text())
W, H = 1600, 2000
SLATE, AMBER, TEAL, RED, INK, GREY, BG, CARD = (
    (27, 42, 58), (217, 164, 65), (14, 116, 110), (176, 65, 62),
    (31, 41, 55), (100, 116, 139), (243, 244, 241), (255, 255, 255))
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def font(size, bold=False):
    return ImageFont.truetype(F % ("-Bold" if bold else ""), size)
def wrap(text, f, width):
    lines, cur = [], ""
    for word in text.split():
        if d.textlength(cur + " " + word, font=f) <= width:
            cur = (cur + " " + word).strip()
        else:
            lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines
def block(x, y, text, f, colour, width, leading=6):
    for line in wrap(text, f, width):
        d.text((x, y), line, font=f, fill=colour)
        y += f.size + leading
    return y
def card(x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=CARD, outline=(226, 232, 240), width=2)

# Header
d.rectangle([0, 0, W, 300], fill=SLATE)
d.rectangle([0, 300, W, 312], fill=AMBER)
d.text((64, 48), "HEALTH AND SAFETY  |  COSTS TO BRITAIN", font=font(27, True), fill=AMBER)
block(64, 96, "Who pays when work makes people ill or injured?", font(54, True), (255, 255, 255), 1400, 8)
block(64, 228, "Dataset source: Health and Safety Executive, Costs to Britain dataset "
               "(COST01, COST02, COST03, COSTIND, COSTREG), 2024/25 in 2025 prices, Great Britain.",
      font(26), (203, 213, 225), 1450, 5)

# KPI cards
kpis = [("£24.6bn", "Total cost to society, 2024/25\n(95% CI £22.9bn to £26.2bn)"),
        ("71.8%", "of the cost is ill health\n£17.6bn against £6.9bn for injury"),
        ("59.0%", "borne by individuals and families\n£14.5bn, over 3x employers")]
for i, (big, small) in enumerate(kpis):
    x = 64 + i * 496
    card(x, 348, 464, 190)
    d.rectangle([x, 348, x + 464, 360], fill=[AMBER, TEAL, RED][i])
    d.text((x + 32, 382), big, font=font(62, True), fill=SLATE)
    y = 462
    for line in small.split("\n"):
        d.text((x + 32, y), line, font=font(25), fill=GREY); y += 34

# Chart 1: cost bearer bars
card(64, 574, 1472, 372)
d.text((96, 602), "Who bears the cost, 2024/25 (£bn)", font=font(34, True), fill=INK)
bearers = [("Individuals and families", 14.48, "59.0%", RED),
           ("Government and taxpayer", 5.44, "22.2%", SLATE),
           ("Employers", 4.63, "18.8%", TEAL)]
y = 672
for label, val, share, colour in bearers:
    d.text((96, y), label, font=font(27), fill=INK)
    bw = int(val / 15.0 * 920)
    d.rounded_rectangle([96, y + 40, 96 + bw, y + 72], 8, fill=colour)
    d.text((112 + bw, y + 40), f"£{val:.2f}bn  ({share})", font=font(27, True), fill=INK)
    y += 92

# Chart 2: trend 2014/15 to 2024/25
card(64, 982, 1472, 520)
d.text((96, 1010), "The mix is shifting: ill health up, injury down (£bn, 2025 prices)",
       font=font(34, True), fill=INK)
rows = list(csv.DictReader(open(BASE / "data/clean/incident_type_trend.csv")))
years = ["2014/15", "2015/16", "2016/17", "2017/18", "2018/19", "2019/20",
         "2021/22", "2022/23", "2023/24", "2024/25"]
def series(kind):
    return [float(next(r for r in rows if r["year"] == y and r["incident_type"] == kind)
                  ["central_gbp_m"]) / 1000 for y in years]
ill, inj = series("Ill health - All"), series("Injury- Fatalility and Non-fatal")
x0, x1, y0, y1, vmax = 150, 1380, 1100, 1330, 20.0
for gv in (0, 5, 10, 15, 20):
    gy = y1 - gv / vmax * (y1 - y0)
    d.line([x0, gy, x1, gy], fill=(226, 232, 240), width=2)
    d.text((88, gy - 14), str(gv), font=font(24), fill=GREY)
for vals, colour, label in [(ill, TEAL, "Ill health"), (inj, RED, "Injury")]:
    pts = [(x0 + i * (x1 - x0) / (len(years) - 1), y1 - v / vmax * (y1 - y0))
           for i, v in enumerate(vals)]
    d.line(pts, fill=colour, width=6, joint="curve")
    for px, py in pts:
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=colour)
    d.text((pts[-1][0] - 150, pts[-1][1] - 52), f"{label} £{vals[-1]:.1f}bn",
           font=font(28, True), fill=colour)
for i, yr in enumerate(years):
    if i % 2 == 0 or i == len(years) - 1:
        px = x0 + i * (x1 - x0) / (len(years) - 1)
        d.text((px - 42, y1 + 14), yr, font=font(23), fill=GREY)
block(96, 1402, "Since 2019/20, ill health cost is up 23.5% and injury cost down 28.1%. "
                "Their 95% confidence intervals do not overlap, so both moves are clear. "
                "The total is up only 2.7% and its interval overlaps, so the story is the "
                "changing mix, not a proven rise in the total. No 2020/21 estimate was published.",
      font(26), INK, 1408, 5)

# Findings / limitations
card(64, 1522, 720, 342)
d.text((96, 1546), "What else stands out", font=font(32, True), fill=INK)
block(96, 1600, "Human costs, the monetised value of pain and lost quality of life, are "
                "£13.6bn: 55.6% of the whole bill. Human health and social work is the "
                "largest named industry at £3.84bn. The West Midlands accounts for "
                "£2.12bn. Industry was not known for £2.84bn (11.6%), limiting industry "
                "comparisons.",
      font(26), INK, 656, 6)
card(816, 1522, 720, 342)
d.text((848, 1546), "Limitations and recommendation", font=font(32, True), fill=INK)
block(848, 1600, "Estimates rest mainly on Labour Force Survey self-reports averaged over "
                 "three years, with fatal injuries from RIDDOR. Ill health from past "
                 "working conditions is largely excluded, and human costs are hard to "
                 "value. Recommendation: judge prevention on ill health and who bears "
                 "the cost, not injury counts alone.",
      font(26), INK, 656, 6)

# Footer
d.rectangle([0, 1884, W, H], fill=SLATE)
d.text((64, 1914), "Analysis by Emmanuel Chukwukereuba", font=font(30, True), fill=(255, 255, 255))
d.text((64, 1956), "Dataset source: HSE Costs to Britain dataset, hse.gov.uk, 2024/25 (2025 prices)",
       font=font(23), fill=(203, 213, 225))
tw = d.textlength("CLE", font=font(40, True))
d.text((W - 64 - tw, 1922), "CLE", font=font(40, True), fill=AMBER)
img.save(BASE / "dashboard.png")
print("saved", BASE / "dashboard.png", img.size)
