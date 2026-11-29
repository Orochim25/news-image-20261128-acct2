# build.py — news-image-20261128 account 2 (Orochim25), formula 3-6-24 (navy magazine).
# Fresh build. PIL used only at build time; main.py is stdlib-only.
import os, math
from PIL import Image, ImageDraw, ImageFont
from land import LAND

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png')

# ---------- palette (navy magazine) ----------
NAVY   = (22, 35, 61)      # header / numbers strip
NAVY2  = (30, 50, 80)
NAVY3  = (43, 68, 104)
CREAM  = (246, 241, 227)   # page background
PAPER  = (253, 250, 240)   # panel background
PANEL  = (255, 253, 246)
INK    = (26, 26, 26)
MUTED  = (90, 90, 90)
RED    = (179, 64, 42)     # brick red accent
GOLD   = (201, 162, 39)
TEAL   = (31, 120, 110)
SKY    = (120, 170, 205)
LANDC  = (214, 196, 150)   # land fill on map
LANDO  = (150, 128, 84)    # land outline
SEA    = (232, 238, 240)
RULE   = (180, 170, 145)

F_SERIF      = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
F_SERIF_B    = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
F_SANS       = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F_SANS_B     = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F_SANS_OB    = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'

_font_cache = {}
def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]

def fit_font(path, text, max_w, start, minimum=6):
    """Largest font size <= start whose width fits max_w."""
    size = start
    while size > minimum:
        f = font(path, size)
        if f.getlength(text) <= max_w:
            return f
        size -= 1
    return font(path, minimum)

def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if fnt.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_lines(text, fnt, max_w, max_lines):
    """Wrap text and truncate with ellipsis to max_lines."""
    lines = wrap(None, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    while out and fnt.getlength(out[-1] + ' ...') > max_w:
        out[-1] = out[-1].rsplit(' ', 1)[0] if ' ' in out[-1] else out[-1][:-1]
    out[-1] = out[-1] + ' ...'
    return out

def tag(draw, x, y, text, fg, bg, fnt):
    w = fnt.getlength(text) + 10
    h = fnt.getbbox('Ag')[3] - fnt.getbbox('Ag')[1] + 8
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 5, y + 4), text, font=fnt, fill=fg)
    return w

REGION_COLORS = {
    'N. AMERICA': (31, 120, 110), 'S. AMERICA': (201, 120, 39),
    'W. EUROPE': (43, 68, 104), 'E. EUROPE': (120, 70, 140),
    'MIDDLE EAST': (179, 64, 42), 'AFRICA': (90, 140, 60),
    'S. ASIA': (200, 80, 120), 'E. ASIA': (180, 40, 40),
    'SE ASIA': (40, 130, 180), 'OCEANIA': (60, 110, 160),
}
STATUS_COLORS = {'CONFIRMED': (31, 110, 60), 'REPORTED': (150, 100, 20), 'CLAIM': (140, 60, 60)}

# ---------- stories (41) ----------
# fields: num, headline, deck, region, status, source, dot (lon, lat) or None
STORIES = [
    (1, 'TAIWAN VOTES TO BRING BACK NUCLEAR POWER',
     'KMT wins 11 of 22 local races; referendum passes 7.43M to 4.56M, ending the nuclear-free policy.',
     'E. ASIA', 'CONFIRMED', 'CEC / Focus Taiwan', (121.56, 25.03)),
    (2, 'COURT LETS FALKLANDS OIL DRILLING GO AHEAD',
     "ITLOS rejects Argentina's halt bid 18-3; the Sea Lion field holds 1.7 billion barrels.",
     'S. AMERICA', 'CONFIRMED', 'UN News', (-57.85, -51.69)),
    (3, 'COALITION SWEEPS VICTORIA, ENDING 12 YEARS',
     'Jess Wilson, 36, to become first woman premier; ABC projects 48 of 88 seats.',
     'OCEANIA', 'CONFIRMED', 'ABC', (144.96, -37.81)),
    (4, 'M5.0 QUAKE SHAKES LOS ANGELES',
     'Strongest in LA since 2014; M4.5 aftershock.',
     'N. AMERICA', 'CONFIRMED', 'AP / USGS', (-118.24, 34.05)),
    (5, 'BLAST BESIDE SCHOOL KILLS 7 STUDENTS IN KUNAR',
     'Explosion at a mining depot in Asadabad injures up to 99.',
     'S. ASIA', 'CONFIRMED', 'Reuters', (70.90, 34.85)),
    (6, 'AIRSTRIKE HITS WEDDING, KILLING 21 IN MYANMAR',
     'At least 21 dead, including 5 children, in Moe Bye.',
     'SE ASIA', 'REPORTED', 'AFP', (97.0, 19.5)),
    (7, 'SAUDI INTERCEPTS HOUTHI MISSILES',
     'Missiles to Riyadh and Jazan shot down.',
     'MIDDLE EAST', 'CONFIRMED', 'Reuters', (46.68, 24.71)),
    (8, 'NETANYAHU OFFERS RIVAL FIRST TURN AS PM',
     'Netanyahu would let Eisenkot serve first as PM.',
     'MIDDLE EAST', 'REPORTED', 'Reuters', (34.78, 32.08)),
    (9, 'FRANCE MARCHES DRAW 44,500 AS TURNOUT FALLS',
     'Protests over violence against women and living costs.',
     'W. EUROPE', 'CONFIRMED', 'Reuters', (2.35, 48.86)),
    (10, 'BLACK FRIDAY HITS $13.1BN ONLINE',
     'US online sales up 11.1%, topping Adobe\u2019s forecast.',
     'N. AMERICA', 'CONFIRMED', 'Reuters / Adobe', (-74.01, 40.71)),
    (11, 'MACY\u2019S 100TH PARADE A DAY LATE',
     'First postponement ever; 100 balloons, 1,000 clowns.',
     'N. AMERICA', 'CONFIRMED', 'AP', (-74.01, 40.71)),
    (12, 'SPAIN REACH DAVIS CUP FINAL 2-0',
     'Jodar beats Norrie, Alcaraz beats Fery in Bologna.',
     'W. EUROPE', 'CONFIRMED', 'ATP Tour', None),
    (13, 'RUSSELL TAKES QATAR GP POLE',
     '1:21.695 at Lusail; Mercedes lock out front row.',
     'MIDDLE EAST', 'CONFIRMED', 'Reuters / FIA', None),
]
BRIEFS = [
    (14, 'Blue Jays sign reliever Morej\u00f3n for record $115M'),
    (15, 'Ex-diplomats demand Argentina apologise to Brazil'),
    (16, 'El Ni\u00f1o floods swamp Piura; 34 dead in Ecuador \u2020'),
    (17, 'UK benefits dept confirms cyber attack'),
    (18, 'EU delays plug-in hybrid emissions rating to 2030'),
    (19, 'Brentford thrash Man Utd 4-0 at Old Trafford'),
    (20, 'Leeds beat Coventry 3-0 to climb to sixth'),
    (21, 'Ipswich draw 2-2 with Aston Villa'),
    (22, 'Wales finish ninth, beating Japan 40-10'),
    (23, 'New Zealand beat England 26-8'),
    (24, 'Neo-Nazi march held in Stockholm'),
    (25, 'Spain enters day of reflection before snap election'),
    (26, 'Eight countries urge PA elections by early 2027'),
    (27, 'Athletic Bilbao and LaLiga condemn racist abuse of Williams'),
    (28, 'Lagos senator Idiat Adebule dies at 56'),
    (29, 'Uganda launches Africa\u2019s first mRNA Ebola vaccine trial \u2020'),
    (30, 'MSF says two staff killed in Gaza clinic strike \u2020'),
    (31, 'Yemen hunger warning as govt forces hit Houthi positions \u2020'),
    (32, 'Russia and Ukraine trade heavy drone and energy strikes'),
    (33, 'New Zealand take control of second Test vs India'),
    (34, 'Iran urges Iraq to reject US interference'),
    (35, 'Zelensky calls Trump\u2019s \u201cfriend\u201d remark about Putin \u201cstrange\u201d \u2020'),
    (36, 'School airstrike in Myanmar kills at least 30 \u2020'),
    (37, 'Honduras bus crash kills 9, injures 28'),
    (38, 'Iran used Starlink in attacks on US forces, WaPo reports'),
    (39, 'Albania student protests turn violent'),
    (40, 'Greece retrieves 2 dead migrants, rescues 41 near Crete'),
    (41, 'Utah caps perfect 12-0 season, beats West Virginia 52-28'),
]
# map dots: (story num, lon, lat) — one dot per location; NY covers Macy's (#11),
# Stockholm #24, Lagos #28, Kyiv #32, Christchurch #33.
DOTS = [
    (1, 121.56, 25.03), (2, -57.85, -51.69), (3, 144.96, -37.81),
    (4, -118.24, 34.05), (5, 70.90, 34.85), (6, 97.0, 19.5),
    (7, 46.68, 24.71), (8, 34.78, 32.08), (9, 2.35, 48.86),
    (11, -74.01, 40.71), (24, 18.07, 59.33), (28, 3.38, 6.52),
    (32, 30.52, 50.45), (33, 172.64, -43.53),
]
REGION_INDEX = [
    ('N. America', 6), ('S. America', 3), ('W. Europe', 13), ('E. Europe', 3),
    ('Middle East', 8), ('Africa', 2), ('S. Asia', 1), ('E. Asia', 1),
    ('SE Asia', 2), ('Oceania', 2),
]
UTC_EVENTS = [
    (5.5, '05:30 Kunar blast kills 7'),
    (8.0, '08:00 Taiwan votes; Victoria falls'),
    (8.5, '08:30 Myanmar wedding strike'),
    (13.0, '13:00 France marches 44,500'),
    (14.0, '14:00 Macy\u2019s parade; Black Fri'),
    (16.0, '16:00 Saudi strikes back'),
    (17.5, '17:30 LA quake M5.0'),
]

# ---------- illustrations (flat-vector, drawn on own layer, auto-clipped) ----------
def layer(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def ill_taiwan(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # ballot box
    bx, by, bw, bh = w*0.08, h*0.42, w*0.42, h*0.42
    d.rounded_rectangle([bx, by, bx+bw, by+bh], radius=6, fill=RED, outline=(120,30,20), width=2)
    d.rectangle([bx-6, by-8, bx+bw+6, by+6], fill=(90,20,14))
    d.rectangle([bx+bw*0.38, by-26, bx+bw*0.62, by-8], fill=(240,240,240), outline=(90,20,14), width=2)
    d.line([bx+bw*0.25, by-14, bx+bw*0.45, by+2, bx+bw*0.8, by-22], fill=(31,110,60), width=4)
    # atom: three clean rotated ellipses (parametric polygon, no image rotation)
    cx, cy = w*0.74, h*0.40
    rx, ry = min(w, h)*0.26, min(w, h)*0.11
    for angdeg in (0, 60, 120):
        a = math.radians(angdeg)
        pts = []
        for k in range(48):
            t = 2*math.pi*k/48
            ex, ey = rx*math.cos(t), ry*math.sin(t)
            pts.append((cx + ex*math.cos(a) - ey*math.sin(a),
                        cy + ex*math.sin(a) + ey*math.cos(a)))
        d.line(pts + [pts[0]], fill=GOLD, width=3, joint='curve')
    d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=GOLD)
    return im

def ill_falklands(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # courthouse
    cx = w*0.5
    d.polygon([(cx-w*0.34, h*0.34), (cx, h*0.12), (cx+w*0.34, h*0.34)], fill=RED)
    for i in range(4):
        x0 = cx - w*0.30 + i*w*0.20
        d.rectangle([x0, h*0.36, x0+w*0.07, h*0.62], fill=NAVY)
    d.rectangle([cx-w*0.38, h*0.62, cx+w*0.38, h*0.70], fill=NAVY)
    d.rectangle([cx-w*0.42, h*0.70, cx+w*0.42, h*0.76], fill=NAVY2)
    # oil drop (teardrop: circle + triangle tip)
    ox, oy, r = w*0.86, h*0.34, w*0.075
    d.polygon([(ox, oy-r*1.7), (ox+r*0.85, oy-r*0.1), (ox-r*0.85, oy-r*0.1)], fill=(20,20,20))
    d.ellipse([ox-r, oy-r*0.35, ox+r, oy+r*0.85], fill=(20,20,20))
    d.ellipse([ox-r*0.45, oy+r*0.05, ox-r*0.05, oy+r*0.45], fill=(255,255,255))
    # waves
    for yy in (h*0.84, h*0.92):
        for x in range(0, w, 18):
            d.arc([x, yy-6, x+18, yy+6], 180, 360, fill=TEAL, width=3)
    return im

def ill_victoria(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # parliament dome + ballot + star
    cx = w*0.5
    d.pieslice([cx-w*0.30, h*0.10, cx+w*0.30, h*0.62], 180, 360, fill=NAVY)
    d.rectangle([cx-w*0.36, h*0.52, cx+w*0.36, h*0.60], fill=NAVY2)
    for i in range(5):
        x0 = cx - w*0.32 + i*w*0.14
        d.rectangle([x0, h*0.60, x0+w*0.06, h*0.82], fill=NAVY)
    d.rectangle([cx-w*0.40, h*0.82, cx+w*0.40, h*0.88], fill=NAVY2)
    # ballot slip
    d.rectangle([w*0.72, h*0.14, w*0.94, h*0.44], fill=(255,255,255), outline=RED, width=2)
    d.line([w*0.76, h*0.30, w*0.81, h*0.38, w*0.90, h*0.20], fill=(31,110,60), width=3)
    # star
    sx, sy, r = w*0.14, h*0.24, w*0.07
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i*36)
        rr = r if i % 2 == 0 else r*0.45
        pts.append((sx + rr*math.cos(ang), sy + rr*math.sin(ang)))
    d.polygon(pts, fill=GOLD)
    return im

def ill_quake(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # tilted buildings + seismograph zigzag
    d.polygon([(w*0.08, h*0.88), (w*0.10, h*0.30), (w*0.26, h*0.36), (w*0.24, h*0.88)], fill=NAVY)
    d.polygon([(w*0.30, h*0.88), (w*0.34, h*0.44), (w*0.48, h*0.50), (w*0.44, h*0.88)], fill=NAVY2)
    d.polygon([(w*0.52, h*0.88), (w*0.56, h*0.20), (w*0.70, h*0.26), (w*0.66, h*0.88)], fill=RED)
    for bx, by in [(w*0.13, h*0.42), (w*0.15, h*0.58), (w*0.37, h*0.56), (w*0.58, h*0.36), (w*0.60, h*0.54)]:
        d.rectangle([bx, by, bx+7, by+7], fill=GOLD)
    # zigzag
    pts = [(w*0.06, h*0.14)]
    xs = [w*0.14, w*0.22, w*0.30, w*0.38, w*0.46, w*0.54, w*0.62, w*0.70, w*0.78, w*0.86, w*0.94]
    ys = [h*0.10, h*0.20, h*0.06, h*0.24, h*0.10, h*0.18, h*0.08, h*0.22, h*0.12, h*0.18, h*0.12]
    pts += list(zip(xs, ys))
    d.line(pts, fill=RED, width=3, joint='curve')
    return im

def ill_kunar(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # schoolhouse + blast burst
    d.rectangle([w*0.08, h*0.42, w*0.52, h*0.86], fill=(200, 170, 120), outline=(120, 90, 50), width=2)
    d.polygon([(w*0.04, h*0.44), (w*0.30, h*0.20), (w*0.56, h*0.44)], fill=RED)
    d.rectangle([w*0.26, h*0.62, w*0.34, h*0.86], fill=(90, 60, 30))
    for wx in (w*0.14, w*0.40):
        d.rectangle([wx, h*0.50, wx+w*0.08, h*0.58], fill=(180, 220, 240), outline=(90,60,30), width=1)
    # burst
    cx, cy, r = w*0.76, h*0.34, w*0.16
    pts = []
    for i in range(16):
        ang = math.radians(i*22.5)
        rr = r if i % 2 == 0 else r*0.55
        pts.append((cx + rr*math.cos(ang), cy + rr*math.sin(ang)))
    d.polygon(pts, fill=GOLD, outline=(200, 120, 20))
    d.ellipse([cx-r*0.4, cy-r*0.4, cx+r*0.4, cy+r*0.4], fill=RED)
    return im

def ill_wedding(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # arch + two rings + burst
    d.arc([w*0.10, h*0.18, w*0.62, h*0.90], 180, 360, fill=NAVY, width=6)
    d.arc([w*0.16, h*0.26, w*0.56, h*0.90], 180, 360, fill=GOLD, width=4)
    d.ellipse([w*0.14, h*0.52, w*0.34, h*0.72], outline=GOLD, width=5)
    d.ellipse([w*0.30, h*0.52, w*0.50, h*0.72], outline=GOLD, width=5)
    cx, cy, r = w*0.82, h*0.26, w*0.11
    pts = []
    for i in range(12):
        ang = math.radians(i*30)
        rr = r if i % 2 == 0 else r*0.55
        pts.append((cx + rr*math.cos(ang), cy + rr*math.sin(ang)))
    d.polygon(pts, fill=RED)
    return im

def ill_saudi(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # shield with check + incoming missile
    cx, cy = w*0.34, h*0.48
    d.polygon([(cx-w*0.22, cy-h*0.30), (cx+w*0.22, cy-h*0.30), (cx+w*0.22, cy+h*0.08),
               (cx, cy+h*0.36), (cx-w*0.22, cy+h*0.08)], fill=TEAL, outline=NAVY, width=2)
    d.line([(cx-w*0.12, cy), (cx-w*0.03, cy+h*0.12), (cx+w*0.14, cy-h*0.16)], fill=(255,255,255), width=5)
    # missile
    mx, my = w*0.82, h*0.22
    d.polygon([(mx-26, my-6), (mx+8, my), (mx-26, my+6)], fill=(60,60,60))
    d.rectangle([mx-52, my-5, mx-26, my+5], fill=(120,120,120))
    d.line([(mx-52, my), (mx-72, my-12)], fill=GOLD, width=3)
    d.line([(mx-52, my), (mx-72, my+12)], fill=GOLD, width=3)
    # burst where intercepted
    bx, by, r = w*0.62, h*0.42, w*0.07
    pts = []
    for i in range(10):
        ang = math.radians(i*36)
        rr = r if i % 2 == 0 else r*0.5
        pts.append((bx + rr*math.cos(ang), by + rr*math.sin(ang)))
    d.polygon(pts, fill=GOLD)
    return im

def ill_netanyahu(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # two figures + podium + handshake
    for fx, col in ((w*0.24, NAVY), (w*0.62, RED)):
        d.ellipse([fx-13, h*0.18, fx+13, h*0.18+26], fill=(232, 190, 150))
        d.polygon([(fx-20, h*0.86), (fx-16, h*0.42), (fx+16, h*0.42), (fx+20, h*0.86)], fill=col)
        d.rectangle([fx-4, h*0.42, fx+4, h*0.60], fill=(255,255,255))
    # handshake
    d.ellipse([w*0.40, h*0.52, w*0.50, h*0.62], fill=(232, 190, 150))
    # podium
    d.rectangle([w*0.30, h*0.66, w*0.60, h*0.72], fill=NAVY2)
    d.rectangle([w*0.34, h*0.72, w*0.56, h*0.88], fill=NAVY)
    # flags
    d.rectangle([w*0.06, h*0.10, w*0.18, h*0.20], fill=(255,255,255), outline=NAVY, width=2)
    d.line([(w*0.06, h*0.15), (w*0.18, h*0.15)], fill=NAVY, width=2)
    d.line([(w*0.06, h*0.10), (w*0.18, h*0.20)], fill=NAVY, width=1)
    return im

def ill_france(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # marchers + banner
    d.rectangle([w*0.08, h*0.14, w*0.92, h*0.34], fill=RED)
    d.text((w*0.12, h*0.18), 'MARCHE', font=font(F_SANS_B, max(10, int(h*0.12))), fill=(255,255,255))
    for i, col in enumerate((NAVY, NAVY2, TEAL, RED, GOLD)):
        x = w*(0.14 + i*0.16)
        d.ellipse([x-9, h*0.44, x+9, h*0.44+18], fill=(232, 190, 150))
        d.polygon([(x-14, h*0.86), (x-11, h*0.60), (x+11, h*0.60), (x+14, h*0.86)], fill=col)
        d.line([(x+11, h*0.62), (x+24, h*0.50)], fill=(232, 190, 150), width=4)
    # placard
    d.rectangle([w*0.70, h*0.30, w*0.88, h*0.44], fill=(255,255,255), outline=NAVY, width=2)
    d.line([(w*0.79, h*0.44), (w*0.79, h*0.58)], fill=NAVY, width=2)
    return im

def ill_blackfriday(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # shopping bag with $
    d.polygon([(w*0.14, h*0.30), (w*0.78, h*0.30), (w*0.70, h*0.90), (w*0.22, h*0.90)], fill=GOLD, outline=(150,110,10), width=2)
    d.arc([w*0.32, h*0.12, w*0.60, h*0.44], 180, 360, fill=(90,60,10), width=4)
    d.text((w*0.36, h*0.46), '$', font=font(F_SANS_B, max(16, int(h*0.30))), fill=(255,255,255))
    # small price tag
    d.polygon([(w*0.74, h*0.14), (w*0.94, h*0.14), (w*0.94, h*0.30), (w*0.74, h*0.30)], fill=RED)
    d.text((w*0.77, h*0.17), 'SALE', font=font(F_SANS_B, max(8, int(h*0.10))), fill=(255,255,255))
    return im

def ill_macys(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # big balloon + star + confetti
    d.ellipse([w*0.10, h*0.08, w*0.62, h*0.62], fill=RED, outline=(140,40,25), width=2)
    d.ellipse([w*0.20, h*0.16, w*0.32, h*0.30], fill=(255,255,255))
    d.line([(w*0.36, h*0.62), (w*0.30, h*0.88)], fill=(90,60,10), width=2)
    d.line([(w*0.36, h*0.62), (w*0.44, h*0.88)], fill=(90,60,10), width=2)
    sx, sy, r = w*0.80, h*0.24, w*0.12
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i*36)
        rr = r if i % 2 == 0 else r*0.45
        pts.append((sx + rr*math.cos(ang), sy + rr*math.sin(ang)))
    d.polygon(pts, fill=GOLD)
    for (cx, cy, col) in [(w*0.12, h*0.72, TEAL), (w*0.88, h*0.62, NAVY), (w*0.70, h*0.82, RED), (w*0.94, h*0.86, GOLD)]:
        d.ellipse([cx-4, cy-4, cx+4, cy+4], fill=col)
    return im

def ill_davis(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # tennis court + ball + trophy
    d.rectangle([w*0.06, h*0.22, w*0.62, h*0.88], fill=TEAL, outline=(255,255,255), width=2)
    d.line([(w*0.34, h*0.22), (w*0.34, h*0.88)], fill=(255,255,255), width=2)
    d.line([(w*0.06, h*0.55), (w*0.62, h*0.55)], fill=(255,255,255), width=2)
    d.ellipse([w*0.70, h*0.14, w*0.92, h*0.36], fill=(180, 220, 60), outline=(120,160,30), width=2)
    d.arc([w*0.74, h*0.18, w*0.84, h*0.32], 200, 340, fill=(255,255,255), width=2)
    # trophy
    tx, ty = w*0.80, h*0.58
    d.polygon([(tx-14, ty-14), (tx+14, ty-14), (tx+8, ty+8), (tx-8, ty+8)], fill=GOLD)
    d.rectangle([tx-4, ty+8, tx+4, ty+18], fill=GOLD)
    d.rectangle([tx-12, ty+18, tx+12, ty+22], fill=GOLD)
    d.arc([tx-24, ty-12, tx-12, ty+4], 90, 270, fill=GOLD, width=3)
    d.arc([tx+12, ty-12, tx+24, ty+4], 270, 90, fill=GOLD, width=3)
    return im

def ill_qatar(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # race car + checkered flag
    d.rectangle([w*0.06, h*0.50, w*0.66, h*0.68], fill=RED, outline=(120,30,20), width=2)
    d.polygon([(w*0.24, h*0.50), (w*0.32, h*0.34), (w*0.50, h*0.34), (w*0.56, h*0.50)], fill=NAVY)
    d.rectangle([w*0.34, h*0.38, w*0.46, h*0.48], fill=(180, 220, 240))
    for wx in (w*0.18, w*0.54):
        d.ellipse([wx-11, h*0.62, wx+11, h*0.84], fill=(20,20,20))
        d.ellipse([wx-4, h*0.69, wx+4, h*0.77], fill=(160,160,160))
    d.line([(w*0.68, h*0.50), (w*0.68, h*0.70)], fill=(90,60,10), width=3)
    # checkered flag
    fx, fy, s = w*0.70, h*0.16, max(6, int(w*0.055))
    for r in range(3):
        for c in range(4):
            col = (20,20,20) if (r+c) % 2 == 0 else (255,255,255)
            d.rectangle([fx+c*s, fy+r*s, fx+(c+1)*s, fy+(r+1)*s], fill=col, outline=(100,100,100), width=1)
    return im

ILLUSTRATIONS = {
    1: ill_taiwan, 2: ill_falklands, 3: ill_victoria, 4: ill_quake, 5: ill_kunar,
    6: ill_wedding, 7: ill_saudi, 8: ill_netanyahu, 9: ill_france, 10: ill_blackfriday,
    11: ill_macys, 12: ill_davis, 13: ill_qatar,
}

# ---------- map ----------
def point_in_poly(pt, poly):
    x, y = pt; inside = False; n = len(poly); j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

def draw_map(img, x0, y0, w, h):
    """Equirectangular world map, lat 85..-60, drawn on its own layer (auto-clipped)."""
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 0, w - 1, h - 1], fill=SEA, outline=RULE, width=1)
    def proj(lon, lat):
        px = (lon + 180.0) / 360.0 * w
        py = (85.0 - lat) / 145.0 * h
        return (px, py)
    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        d.line([(px, 0), (px, h)], fill=(200, 210, 212), width=1)
    for lat in range(-60, 86, 30):
        _, py = proj(0, lat)
        d.line([(0, py), (w, py)], fill=(200, 210, 212), width=1)
    for poly in LAND:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LANDC, outline=LANDO)
    for num, lon, lat in DOTS:
        px, py = proj(lon, lat)
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=2)
        fnt = font(F_SANS_B, 10)
        tw = fnt.getlength(str(num))
        d.text((px - tw / 2, py - 6), str(num), font=fnt, fill=(255, 255, 255))
    img.paste(lay, (x0, y0), lay)

# ---------- layout ----------
MX = 28
GAP = 6

def draw():
    img = Image.new('RGB', (W, H), CREAM)
    d = ImageDraw.Draw(img)
    y = 0
    # ---- header (navy, full bleed) ----
    HH = 96
    d.rectangle([0, y, W, y + HH], fill=NAVY)
    f_kicker = fit_font(F_SANS_B, 'THE WORLD IN ONE DAY', W - 2 * MX, 16)
    tw = f_kicker.getlength('THE WORLD IN ONE DAY')
    d.text(((W - tw) / 2, y + 12), 'THE WORLD IN ONE DAY', font=f_kicker, fill=GOLD)
    f_date = fit_font(F_SERIF_B, 'SATURDAY, 28 NOVEMBER 2026', W - 2 * MX, 42)
    tw = f_date.getlength('SATURDAY, 28 NOVEMBER 2026')
    d.text(((W - tw) / 2, y + 34), 'SATURDAY, 28 NOVEMBER 2026', font=f_date, fill=(250, 247, 236))
    d.line([(MX, y + HH - 8), (W - MX, y + HH - 8)], fill=GOLD, width=2)
    y += HH + GAP
    # ---- UTC strip ----
    UH = 46
    d.rectangle([MX, y, W - MX, y + UH], fill=PANEL, outline=RULE, width=1)
    f_lbl = font(F_SANS_B, 11)
    d.text((MX + 10, y + 6), 'THE DAY IN UTC', font=f_lbl, fill=NAVY)
    ax0, ax1 = MX + 150, W - MX - 12
    ay = y + 16
    d.line([(ax0, ay), (ax1, ay)], fill=NAVY, width=2)
    for hr in (0, 6, 12, 18, 24):
        px = ax0 + (ax1 - ax0) * hr / 24.0
        d.line([(px, ay - 3), (px, ay + 3)], fill=NAVY, width=2)
        f_hr = font(F_SANS, 8)
        lab = f'{hr:02d}'
        d.text((px - f_hr.getlength(lab) / 2, ay + 5), lab, font=f_hr, fill=MUTED)
    dot_cols = [RED, GOLD, TEAL, NAVY, (200, 80, 120), (90, 140, 60), (120, 70, 140)]
    for (hr, _lab), col in zip(UTC_EVENTS, dot_cols):
        px = ax0 + (ax1 - ax0) * hr / 24.0
        d.ellipse([px - 4, ay - 4, px + 4, ay + 4], fill=col, outline=(255, 255, 255), width=1)
    f_ev = font(F_SANS, 9)
    ev_text = '  \u2022  '.join(f'{lab}' for _h, lab in UTC_EVENTS)
    # shrink until it fits
    sz = 9
    while sz > 6:
        f_ev = font(F_SANS, sz)
        if f_ev.getlength(ev_text) <= (W - 2 * MX - 20):
            break
        sz -= 1
    d.text((MX + 10, y + UH - 16), ev_text, font=f_ev, fill=INK)
    y += UH + GAP
    # ---- numbers strip (navy) ----
    NH = 56
    d.rectangle([MX, y, W - MX, y + NH], fill=NAVY)
    nums = [('41', 'STORIES'), ('10', 'REGIONS'), ('1.7B', 'BARRELS'),
            ('5.0', 'QUAKE'), ('$13.1B', 'BLACK FRI'), ('7.43M', 'YES VOTES')]
    seg = (W - 2 * MX) / len(nums)
    for i, (big, small) in enumerate(nums):
        cx = MX + seg * i + seg / 2
        f_big = fit_font(F_SERIF_B, big, seg - 16, 24)
        tw = f_big.getlength(big)
        d.text((cx - tw / 2, y + 6), big, font=f_big, fill=(255, 255, 255))
        f_sm = font(F_SANS_B, 9)
        tw = f_sm.getlength(small)
        d.text((cx - tw / 2, y + 34), small, font=f_sm, fill=GOLD)
        if i:
            d.line([(MX + seg * i, y + 10), (MX + seg * i, y + NH - 10)], fill=NAVY3, width=1)
    y += NH + GAP
    # ---- 3 mega heroes ----
    HEROH = 218
    hw = (W - 2 * MX - 2 * 10) // 3
    for i, st in enumerate(STORIES[:3]):
        num, head, deck, region, status, src, _dot = st
        x = MX + i * (hw + 10)
        d.rectangle([x, y, x + hw, y + HEROH], fill=PANEL, outline=RULE, width=1)
        # illustration
        ill_h = 104
        ill = ILLUSTRATIONS[num](hw - 16, ill_h)
        img.paste(ill, (x + 8, y + 8), ill)
        # number badge
        r = 13
        bx, by = x + 14, y + 14
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED, outline=(255, 255, 255), width=2)
        f_nb = font(F_SANS_B, 14)
        tw = f_nb.getlength(str(num))
        d.text((bx - tw / 2, by - 8), str(num), font=f_nb, fill=(255, 255, 255))
        if num == 1:
            f_rb = font(F_SANS_B, 10)
            rb = 'TOP STORY'
            rw = f_rb.getlength(rb) + 12
            d.rectangle([x + hw - rw - 8, y + 8, x + hw - 8, y + 26], fill=RED)
            d.text((x + hw - rw - 2, y + 11), rb, font=f_rb, fill=(255, 255, 255))
        ty = y + 8 + ill_h + 6
        f_h = fit_font(F_SERIF_B, head, hw - 16, 16)
        # wrap headline to 3 lines
        lines = fit_lines(head, f_h, hw - 16, 3)
        ly = ty
        for ln in lines:
            d.text((x + 8, ly), ln, font=f_h, fill=INK)
            ly += f_h.getbbox('Ag')[3] + 3
        f_dk = font(F_SANS, 11)
        dl = fit_lines(deck, f_dk, hw - 16, 2)
        for ln in dl:
            d.text((x + 8, ly), ln, font=f_dk, fill=MUTED)
            ly += 14
        # tags row at bottom
        f_tg = font(F_SANS_B, 9)
        byy = y + HEROH - 22
        w1 = tag(d, x + 8, byy, region, (255, 255, 255), REGION_COLORS[region], f_tg)
        tag(d, x + 8 + w1 + 4, byy, status, (255, 255, 255), STATUS_COLORS[status], f_tg)
        f_sr = font(F_SANS, 9)
        sw = f_sr.getlength(src)
        d.text((x + hw - 8 - sw, byy + 2), src, font=f_sr, fill=MUTED)
    y += HEROH + GAP
    # ---- 6 icon panels (one row) ----
    ICONH = 164
    iw = (W - 2 * MX - 5 * 8) // 6
    for i, st in enumerate(STORIES[3:9]):
        num, head, deck, region, status, src, _dot = st
        x = MX + i * (iw + 8)
        d.rectangle([x, y, x + iw, y + ICONH], fill=PANEL, outline=RULE, width=1)
        ill_h = 62
        ill = ILLUSTRATIONS[num](iw - 12, ill_h)
        img.paste(ill, (x + 6, y + 6), ill)
        r = 10
        bx, by = x + 12, y + 12
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED, outline=(255, 255, 255), width=2)
        f_nb = font(F_SANS_B, 11)
        tw = f_nb.getlength(str(num))
        d.text((bx - tw / 2, by - 6), str(num), font=f_nb, fill=(255, 255, 255))
        ty = y + 6 + ill_h + 4
        f_h = fit_font(F_SANS_B, head, iw - 12, 12)
        lines = fit_lines(head, f_h, iw - 12, 3)
        ly = ty
        for ln in lines:
            d.text((x + 6, ly), ln, font=f_h, fill=INK)
            ly += 14
        f_dk = font(F_SANS, 9)
        dl = fit_lines(deck, f_dk, iw - 12, 2)
        for ln in dl:
            d.text((x + 6, ly), ln, font=f_dk, fill=MUTED)
            ly += 12
        f_tg = font(F_SANS_B, 8)
        byy = y + ICONH - 18
        tag(d, x + 6, byy, region, (255, 255, 255), REGION_COLORS[region], f_tg)
    y += ICONH + GAP
    # ---- 4 extra scenes (one row, horizontal: illustration left, text right) ----
    SCEH = 116
    sw_ = (W - 2 * MX - 3 * 8) // 4
    for i, st in enumerate(STORIES[9:13]):
        num, head, deck, region, status, src, _dot = st
        x = MX + i * (sw_ + 8)
        d.rectangle([x, y, x + sw_, y + SCEH], fill=PANEL, outline=RULE, width=1)
        ill_w = 84
        ill = ILLUSTRATIONS[num](ill_w - 8, SCEH - 30)
        img.paste(ill, (x + 4, y + 22), ill)
        r = 10
        bx, by = x + 12, y + 12
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED, outline=(255, 255, 255), width=2)
        f_nb = font(F_SANS_B, 11)
        tw = f_nb.getlength(str(num))
        d.text((bx - tw / 2, by - 6), str(num), font=f_nb, fill=(255, 255, 255))
        tx = x + ill_w + 4
        tw_ = sw_ - ill_w - 12
        f_h = fit_font(F_SANS_B, head, tw_, 12)
        lines = fit_lines(head, f_h, tw_, 3)
        ly = y + 10
        for ln in lines:
            d.text((tx, ly), ln, font=f_h, fill=INK)
            ly += 14
        f_dk = font(F_SANS, 10)
        dl = fit_lines(deck, f_dk, tw_, 3)
        for ln in dl:
            d.text((tx, ly), ln, font=f_dk, fill=MUTED)
            ly += 13
        f_tg = font(F_SANS_B, 8)
        tag(d, tx, y + SCEH - 18, region, (255, 255, 255), REGION_COLORS[region], f_tg)
    y += SCEH + GAP
    # ---- map + briefs ----
    MAPH = 230
    map_w = 330
    d.rectangle([MX, y, MX + map_w, y + MAPH], fill=PANEL, outline=RULE, width=1)
    f_mt = font(F_SANS_B, 12)
    d.text((MX + 10, y + 6), 'WHERE IT HAPPENED', font=f_mt, fill=NAVY)
    map_x, map_y, map_w2, map_h2 = MX + 8, y + 26, map_w - 16, 138
    draw_map(img, map_x, map_y, map_w2, map_h2)
    # region index (2 cols x 5 rows)
    f_ri = font(F_SANS, 9)
    iy = y + 26 + map_h2 + 8
    for ci in range(2):
        for ri in range(5):
            idx = ci * 5 + ri
            if idx >= len(REGION_INDEX):
                break
            name, cnt = REGION_INDEX[idx]
            xx = MX + 10 + ci * 160
            yy = iy + ri * 12
            col = REGION_COLORS.get(name.upper().replace('N. AMERICA', 'N. AMERICA'), NAVY)
            # colour key by region name
            key = {'N. America': 'N. AMERICA', 'S. America': 'S. AMERICA', 'W. Europe': 'W. EUROPE',
                   'E. Europe': 'E. EUROPE', 'Middle East': 'MIDDLE EAST', 'Africa': 'AFRICA',
                   'S. Asia': 'S. ASIA', 'E. Asia': 'E. ASIA', 'SE Asia': 'SE ASIA', 'Oceania': 'OCEANIA'}[name]
            d.rectangle([xx, yy + 1, xx + 8, yy + 9], fill=REGION_COLORS[key])
            d.text((xx + 12, yy), f'{name} {cnt}', font=f_ri, fill=INK)
    # briefs panel
    bx0 = MX + map_w + 8
    bw_ = W - MX - bx0
    d.rectangle([bx0, y, bx0 + bw_, y + MAPH], fill=PANEL, outline=RULE, width=1)
    d.text((bx0 + 10, y + 6), 'ALSO ON 28 NOVEMBER', font=f_mt, fill=NAVY)
    f_bf = font(F_SANS, 10)
    col_w = (bw_ - 20) // 2
    per_col = 14
    for ci in range(2):
        for ri in range(per_col):
            idx = ci * per_col + ri
            if idx >= len(BRIEFS):
                break
            num, text = BRIEFS[idx]
            xx = bx0 + 10 + ci * (col_w + 4)
            yy = y + 26 + ri * 14
            line = f'{num}. {text}'
            # shrink font if too wide
            f_use = f_bf
            if f_use.getlength(line) > col_w:
                f_use = font(F_SANS, 9)
            if f_use.getlength(line) > col_w:
                while f_use.getlength(line + ' ...') > col_w and len(line) > 10:
                    line = line[:-1]
                line = line + ' ...'
            d.text((xx, yy), line, font=f_use, fill=INK)
    y += MAPH + GAP
    # ---- date check bar ----
    DCH = 26
    d.rectangle([MX, y, W - MX, y + DCH], fill=(232, 224, 200), outline=RULE, width=1)
    dc = ('DATE CHECK \u2014 Left out: Germany\u2019s 2027 budget (voted 27 Nov), Kenya Mackenzie verdict '
          '(27 Nov), Argentina central-bank ban (26 Nov). Every story here happened or was first '
          'reported on 28 Nov 2026.')
    f_dc = fit_font(F_SANS, dc, W - 2 * MX - 16, 10)
    d.text((MX + 8, y + 7), dc, font=f_dc, fill=INK)
    y += DCH + GAP
    # ---- footer ----
    FH = H - y
    d.rectangle([MX, y, W - MX, y + FH], fill=NAVY)
    f_ft = font(F_SANS, 9)
    ft = ('Every story happened or was first reported on Saturday 28 November 2026.  Sources: Reuters, AP, '
          'BBC, Al Jazeera, AFP, UN News, ABC, Focus Taiwan, ATP Tour, Adobe Analytics.')
    while f_ft.getlength(ft) > W - 2 * MX - 16:
        f_ft = font(F_SANS, f_ft.size - 1)
    tw = f_ft.getlength(ft)
    d.text(((W - tw) / 2, y + (FH - 10) / 2), ft, font=f_ft, fill=(230, 228, 220))
    # double rule above footer already the navy block edge; thin gold line
    d.line([(MX, y), (W - MX, y)], fill=GOLD, width=1)
    img.save(OUT, 'PNG', optimize=True)
    print('saved', OUT, img.size)

if __name__ == '__main__':
    draw()
