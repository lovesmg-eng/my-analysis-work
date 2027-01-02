import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
k = json.loads((BASE/"data/clean/kpis.json").read_text())
W,H = 1600,2000
BG=(247,248,244); INK=(32,42,38); MUT=(92,102,96)
GREEN=(18,84,62); GOLD=(196,150,44); TEAL=(28,122,110); RUST=(176,84,44)
CARD=(255,255,255); LINE=(216,220,210); SOFT=(232,240,233)

def font(sz,bold=False):
    n="DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{n}",sz)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
def wrap(t,f,w):
    lines,cur=[],""
    for word in t.split():
        x=(cur+" "+word).strip()
        if d.textlength(x,font=f)<=w: cur=x
        else: lines.append(cur); cur=word
    if cur: lines.append(cur)
    return lines
def text(x,y,s,f,fill=INK,width=None,lh=None):
    lh=lh or int(f.size*1.32)
    for ln in (wrap(s,f,width) if width else [s]):
        d.text((x,y),ln,font=f,fill=fill); y+=lh
    return y
def card(x,y,w,h,fill=CARD):
    d.rounded_rectangle([x,y,x+w,y+h],18,fill=fill,outline=LINE,width=2)

d.rectangle([0,0,W,14],fill=GOLD)
y=text(64,42,"Adult social care workforce, England",font(48,True),GREEN)
y=text(64,y+8,"2025/26: vacancies down, but who is filling the gaps?",font(30),MUT)
y=text(64,y+10,"Dataset source: Skills for Care, Adult Social Care Workforce Data Set (ASC-WDS) "
                "regional and trended data downloads, 2025/26. Figures are rounded estimates.",
       font(21),MUT,width=1472)

kpis=[("6.2%","vacancy rate, 96,000 vacant\nposts (10.4% in 2021/22)"),
      ("1.59m","filled posts of 1.69m\ntotal posts in England"),
      ("22.1%","turnover: about 320,000\nleavers in the year"),
      ("84.4%","of all vacancies are in\ndirect care (81,000)")]
ky=y+26; cw,ch=356,168
for i,(big,small) in enumerate(kpis):
    cx=64+i*(cw+16); card(cx,ky,cw,ch,SOFT if i%2==0 else CARD)
    d.rectangle([cx,ky,cx+cw,ky+8],fill=GREEN if i%2==0 else GOLD)
    text(cx+24,ky+26,big,font(52,True),GREEN)
    yy=ky+96
    for ln in small.split("\n"): text(cx+24,yy,ln,font(21),MUT); yy+=28

ly=ky+ch+30
# Left: vacancy by service
card(64,ly,760,520)
text(96,ly+26,"The gap is in care at home",font(30,True),INK)
text(96,ly+68,"Vacancy rate by service, all roles, 2025/26",font(21),MUT)
rows=[("Non-residential care",9.0,"52,000 vacant",RUST),
      ("Care only homes",4.0,"12,000 vacant",TEAL),
      ("Care homes with nursing",3.9,"11,000 vacant",TEAL),
      ("England, all services",6.2,"96,000 vacant",GREEN)]
by=ly+128
for label,pct,note,col in rows:
    text(96,by,label,font(21),INK)
    bx,bw=96,470
    d.rounded_rectangle([bx,by+34,bx+bw,by+58],6,fill=(235,236,230))
    d.rounded_rectangle([bx,by+34,bx+int(bw*pct/11),by+58],6,fill=col)
    text(bx+bw+16,by+30,f"{pct:.1f}%",font(22,True),INK)
    text(652,by+32,note,font(19),MUT)
    by+=80
text(96,by+2,"Non-residential care holds 54.2% of every vacancy in England. "
              "For care workers in that service the vacancy rate is 10.9%.",
     font(22),INK,width=696)

# Right: roles
card(856,ly,680,520)
text(888,ly+26,"Pressure by role",font(30,True),INK)
text(888,ly+68,"Vacancy rate and turnover, 2025/26",font(21),MUT)
roles=[("Registered manager","10.2% vacant",RUST),
       ("Care worker","7.8% vacant, 28.2% turnover",RUST),
       ("Direct care overall","6.9% vacant, 24.0% turnover",GOLD),
       ("Managers overall","3.8% vacant, 9.1% turnover",TEAL)]
yy=ly+126
for a,b,col in roles:
    d.ellipse([888,yy+8,902,yy+22],fill=col)
    text(918,yy,a,font(23,True),INK)
    text(918,yy+34,b,font(21),MUT)
    yy+=82
text(888,yy+4,"About 187,000 care workers left in the year. That is the "
               "recruitment treadmill behind the lower vacancy rate.",
     font(22),INK,width=616)

my=ly+550
card(64,my,760,340)
text(96,my+24,"Pay and contracts",font(29,True),GREEN)
bullets=["Care workers: mean hourly pay £12.95, against £14.08 across all roles.",
         "29% of care workers are on zero-hours contracts, rising to 44% in non-residential care.",
         "27% of the workforce is non-EU nationality; for care workers it is 36%."]
yy=my+78
for b in bullets:
    d.ellipse([96,yy+9,110,yy+23],fill=GOLD)
    yy=text(126,yy,b,font(22),INK,width=660)+16

card(856,my,680,340)
text(888,my+24,"West Midlands and Worcestershire",font(29,True),GREEN)
bullets2=["West Midlands vacancy rate 5.4% (8,800 vacant), below England at 6.2% and London at 7.3%.",
          "Worcestershire: 4.4% vacant, about 650 posts, down from 10.8% in 2021/22.",
          "Turnover in the West Midlands is still 21.6%, close to the England picture."]
yy=my+78
for b in bullets2:
    d.ellipse([888,yy+9,902,yy+23],fill=TEAL)
    yy=text(918,yy,b,font(22),INK,width=586)+16

wy=my+370
card(64,wy,1472,300,SOFT)
text(96,wy+24,"What this means",font(29,True),GREEN)
text(96,wy+70,"The vacancy rate has fallen from 10.4% in 2021/22 to 6.2%, and filled posts are at "
               "1.59 million. But 320,000 leavers against 96,000 vacancies means the sector must recruit "
               "more than three people for every vacant post just to stand still. The remaining gap is "
               "concentrated in direct care, in care at home, and in registered manager posts.",
     font(22),INK,width=1408)
text(96,wy+196,"Recommendation: judge workforce health on turnover and time to fill in non-residential "
               "direct care, not on the headline vacancy rate alone.",
     font(22,True),INK,width=1408)

ly2=wy+322
text(64,ly2,"Limitations: ASC-WDS estimates are modelled from employer returns and rounded, so shares are "
            "approximate and regional vacancies sum to 96,400 against 96,000 for England. Turnover and pay "
            "by region cover local authority and independent sector posts. Vacancy is posts employers are "
            "actively recruiting to, not unmet need for care.",
     font(19),MUT,width=1472)
d.line([64,1906,1536,1906],fill=LINE,width=2)
text(64,1924,"Analysis by Emmanuel Chukwukereuba",font(22,True),INK)
tw=d.textlength("CLE",font=font(24,True))
text(1536-tw,1922,"CLE",font(24,True),GREEN)
img.save(BASE/"dashboard.png")
print("saved",BASE/"dashboard.png")
