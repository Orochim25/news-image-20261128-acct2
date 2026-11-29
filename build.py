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
    'W. EUROPE': (43, 68, 104), 'S. EUROPE': (110, 160, 70),
    'E. EUROPE': (120, 70, 140), 'MIDDLE EAST': (179, 64, 42),
    'GULF': (200, 160, 30), 'AFRICA': (90, 140, 60),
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
    (5, 'BLAST BESIDE SCHOOL KILLS 10 STUDENTS IN KUNAR',
     'Explosion at a mining depot in Asadabad injures 110.',
     'S. ASIA', 'CONFIRMED', 'Reuters / AP', (70.90, 34.85)),
    (6, 'AIRSTRIKE HITS WEDDING, KILLING 21 IN MYANMAR',
     'At least 21 dead, including 5 children, in Moe Bye.',
     'SE ASIA', 'REPORTED', 'AFP', (97.0, 19.5)),
    (7, 'SAUDI INTERCEPTS HOUTHI MISSILES',
     'Missiles to Riyadh and Jazan shot down.',
     'GULF', 'CONFIRMED', 'Reuters', (46.68, 24.71)),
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
]
BRIEFS = [
    # (num, text, source) — source shown in muted grey after the text.
    (12, 'Spain reach Davis Cup final 2-0, beating Great Britain', 'ATP'),
    (13, 'Russell takes Qatar GP pole, 1:21.695 at Lusail', 'Reuters'),
    (14, 'Blue Jays sign reliever Morej\u00f3n for record $115M', 'ESPN'),
    (15, 'Ex-diplomats demand Argentina apologise to Brazil', 'particle.news'),
    (16, 'El Ni\u00f1o floods swamp Piura; 34 dead in Ecuador \u2020', 'Al Jazeera'),
    (17, 'UK benefits dept confirms cyber attack', 'BBC'),
    (18, 'EU delays plug-in hybrid emissions rating to 2030', 'Reuters'),
    (19, 'Brentford thrash Man Utd 4-0 at Old Trafford', 'BBC'),
    (20, 'Leeds beat Coventry 3-0 to climb to sixth', 'BBC'),
    (21, 'Ipswich draw 2-2 with Aston Villa', 'BBC'),
    (22, 'Wales finish ninth, beating Japan 40-10', 'BBC'),
    (23, 'New Zealand beat England 26-8', 'BBC'),
    (24, 'Neo-Nazi march held in Stockholm', 'Al Jazeera'),
    (25, 'Spain enters day of reflection before snap election', 'Reuters'),
    (26, 'Eight countries urge PA elections by early 2027', 'Reuters'),
    (27, 'Athletic Bilbao and LaLiga condemn racist abuse of Williams', 'Reuters'),
    (28, 'Lagos senator Idiat Adebule dies at 56', 'BusinessDay'),
    (29, 'Uganda launches Africa\u2019s first mRNA Ebola vaccine trial \u2020', 'Reuters'),
    (30, 'MSF says two staff killed in Gaza clinic strike \u2020', 'MSF'),
    (31, 'Yemen hunger warning as govt forces hit Houthi positions \u2020', 'Al Jazeera'),
    (32, 'Russia claims 1,246 drones downed overnight (claim)', 'Reuters'),
    (33, 'New Zealand take control of second Test vs India', 'AFP'),
    (34, 'Iran urges Iraq to reject US interference', 'Reuters'),
    (35, 'Zelensky calls Trump\u2019s \u201cfriend\u201d remark about Putin \u201cstrange\u201d \u2020', 'BBC'),
    (36, 'School airstrike in Myanmar kills at least 30 \u2020', 'Reuters'),
    (37, 'Honduras bus crash kills 9, injures 28', 'Reuters'),
    (38, 'Iran used Starlink in attacks on US forces, WaPo reports', 'WaPo'),
    (39, 'Albania student protests turn violent', 'Reuters'),
    (40, 'Greece retrieves 2 dead migrants, rescues 41 near Crete', 'Reuters'),
    (41, 'Utah caps perfect 12-0 season, beats West Virginia 52-28', 'AP'),
    (42, 'Myanmar jets hit Rakhine town, 9 killed', 'AFP'),
]
# map dots: (story num, lon, lat) — one dot per location; NY covers Macy's (#11),
# Stockholm #24, Lagos #28, Kyiv #32, Christchurch #33.
DOTS = [
    (1, 121.56, 25.03), (2, -57.85, -51.69), (3, 144.96, -37.81),
    (4, -118.24, 34.05), (5, 70.90, 34.85), (42, 93.20, 20.60), (6, 97.0, 19.5),
    (7, 46.68, 24.71), (8, 34.78, 32.08), (9, 2.35, 48.86),
    (11, -74.01, 40.71), (24, 18.07, 59.33), (28, 3.38, 6.52),
    (32, 30.52, 50.45), (33, 172.64, -43.53),
]
REGION_INDEX = [
    ('N. America', 6), ('S. America', 3), ('W. Europe', 8), ('S. Europe', 5),
    ('E. Europe', 2), ('Middle East', 6), ('Gulf', 2), ('Africa', 2),
    ('S. Asia', 1), ('E. Asia', 1), ('SE Asia', 3), ('Oceania', 3),
]
UTC_EVENTS = [
    (5.5, '05:30 Kunar blast kills 10'),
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
    # sky + ground
    d.rectangle([0, 0, w, h * 0.62], fill=(178, 214, 235))
    d.rectangle([0, h * 0.62, w, h], fill=(196, 222, 170))
    # sun + clouds
    d.ellipse([w * 0.82, h * 0.06, w * 0.94, h * 0.06 + w * 0.12], fill=(255, 214, 90), outline=(230, 180, 40), width=2)
    for (cx, cy, r) in [(w * 0.12, h * 0.14, 10), (w * 0.20, h * 0.11, 13), (w * 0.58, h * 0.08, 9)]:
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(255, 255, 255))
    # two NPP cooling towers (trapezoids) + steam
    for tx in (w * 0.08, w * 0.30):
        tw_, th_ = w * 0.16, h * 0.42
        ty = h * 0.62 - th_
        d.polygon([(tx, ty + th_), (tx + tw_ * 0.18, ty), (tx + tw_ * 0.82, ty),
                   (tx + tw_, ty + th_)], fill=(232, 232, 228), outline=(150, 150, 145), width=2)
        d.rectangle([tx + tw_ * 0.14, ty - 2, tx + tw_ * 0.86, ty + 3], fill=(200, 200, 195))
        for (sx, sy, sr) in [(tx + tw_ * 0.5, ty - 12, 7), (tx + tw_ * 0.42, ty - 20, 5), (tx + tw_ * 0.58, ty - 22, 6)]:
            d.ellipse([sx - sr, sy - sr * 0.7, sx + sr, sy + sr * 0.7], fill=(255, 255, 255))
    # ballot box + YES slip
    bx, by, bw, bh = w * 0.52, h * 0.44, w * 0.24, h * 0.34
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=5, fill=RED, outline=(120, 30, 20), width=2)
    d.rectangle([bx - 5, by - 7, bx + bw + 5, by + 5], fill=(90, 20, 14))
    d.rectangle([bx + bw * 0.30, by - 30, bx + bw * 0.78, by - 6], fill=(255, 255, 255), outline=(90, 20, 14), width=2)
    d.line([bx + bw * 0.36, by - 18, bx + bw * 0.50, by - 8, bx + bw * 0.72, by - 26], fill=(31, 110, 60), width=4)
    f_yes = font(F_SANS_B, max(9, int(h * 0.11)))
    d.text((bx + bw * 0.18, by + bh * 0.30), 'YES', font=f_yes, fill=(255, 255, 255))
    # Taiwan island silhouette
    d.polygon([(w * 0.78, h * 0.86), (w * 0.84, h * 0.70), (w * 0.90, h * 0.72),
               (w * 0.93, h * 0.84), (w * 0.88, h * 0.94), (w * 0.80, h * 0.94)], fill=(60, 140, 80), outline=(30, 100, 50))
    return im

def ill_falklands(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + sea
    d.rectangle([0, 0, w, h * 0.55], fill=(178, 214, 235))
    d.rectangle([0, h * 0.55, w, h], fill=(64, 130, 170))
    # sun + cloud
    d.ellipse([w * 0.06, h * 0.05, w * 0.16, h * 0.05 + w * 0.10], fill=(255, 226, 130))
    d.ellipse([w * 0.60, h * 0.08, w * 0.78, h * 0.16], fill=(255, 255, 255))
    # courthouse (top-left)
    cx = w * 0.16
    d.polygon([(cx - w * 0.11, h * 0.30), (cx, h * 0.18), (cx + w * 0.11, h * 0.30)], fill=RED)
    for i in range(3):
        x0 = cx - w * 0.09 + i * w * 0.07
        d.rectangle([x0, h * 0.31, x0 + w * 0.025, h * 0.46], fill=(255, 255, 255), outline=NAVY)
    d.rectangle([cx - w * 0.12, h * 0.46, cx + w * 0.12, h * 0.50], fill=NAVY)
    # offshore oil rig (centre-right)
    rx0, rx1 = w * 0.44, w * 0.72
    d.rectangle([rx0, h * 0.34, rx1, h * 0.40], fill=(50, 50, 55))  # deck
    for lx in (rx0 + 4, rx1 - 8):
        d.line([(lx, h * 0.40), (lx - 8, h * 0.62)], fill=(50, 50, 55), width=3)
        d.line([(lx, h * 0.40), (lx + 8, h * 0.62)], fill=(50, 50, 55), width=3)
    d.polygon([(w * 0.56, h * 0.10), (w * 0.60, h * 0.10), (w * 0.62, h * 0.34), (w * 0.54, h * 0.34)], fill=(200, 60, 40))  # derrick
    d.line([(w * 0.58, h * 0.14), (w * 0.80, h * 0.10)], fill=(50, 50, 55), width=3)  # crane arm
    d.line([(w * 0.80, h * 0.10), (w * 0.80, h * 0.22)], fill=(50, 50, 55), width=2)
    d.rectangle([w * 0.78, h * 0.22, w * 0.82, h * 0.26], fill=GOLD)
    # oil drop + barrels
    ox, oy, r = w * 0.88, h * 0.42, w * 0.05
    d.polygon([(ox, oy - r * 1.7), (ox + r * 0.85, oy - r * 0.1), (ox - r * 0.85, oy - r * 0.1)], fill=(20, 20, 20))
    d.ellipse([ox - r, oy - r * 0.35, ox + r, oy + r * 0.85], fill=(20, 20, 20))
    d.ellipse([ox - r * 0.45, oy + r * 0.05, ox - r * 0.05, oy + r * 0.45], fill=(255, 255, 255))
    for bx in (w * 0.06, w * 0.16):
        d.rectangle([bx, h * 0.74, bx + w * 0.07, h * 0.90], fill=RED, outline=(120, 30, 20), width=1)
        d.ellipse([bx, h * 0.72, bx + w * 0.07, h * 0.76], fill=(220, 90, 60))
    # waves
    for yy in (h * 0.68, h * 0.82, h * 0.94):
        for x in range(0, w, 22):
            d.arc([x, yy - 6, x + 22, yy + 6], 180, 360, fill=(255, 255, 255), width=2)
    # big number label on a white pill (keeps waves off the text)
    f_big = font(F_SERIF_B, max(12, int(h * 0.17)))
    f_sm = font(F_SANS_B, max(8, int(h * 0.09)))
    pill_w = f_big.getlength('1.7B') + f_sm.getlength(' BARRELS') + 16
    pill_h = f_big.getbbox('1.7B')[3] + 10
    px0, py0 = w * 0.30, h * 0.76
    d.rounded_rectangle([px0, py0, px0 + pill_w, py0 + pill_h], radius=5, fill=(255, 255, 255), outline=NAVY, width=1)
    d.text((px0 + 6, py0 + 4), '1.7B', font=f_big, fill=NAVY)
    d.text((px0 + 6 + f_big.getlength('1.7B') + 4, py0 + 4 + f_big.getbbox('1.7B')[3] - f_sm.getbbox('BARRELS')[3]), 'BARRELS', font=f_sm, fill=RED)
    return im

def ill_victoria(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + ground
    d.rectangle([0, 0, w, h * 0.70], fill=(178, 214, 235))
    d.rectangle([0, h * 0.70, w, h], fill=(120, 160, 110))
    # flagpole + flag
    d.line([(w * 0.10, h * 0.08), (w * 0.10, h * 0.52)], fill=(60, 60, 60), width=3)
    d.polygon([(w * 0.10, h * 0.08), (w * 0.24, h * 0.12), (w * 0.10, h * 0.18)], fill=(30, 60, 140))
    d.ellipse([w * 0.14, h * 0.11, w * 0.17, h * 0.14], fill=(255, 255, 255))
    # parliament: dome + 5 columns + steps
    cx = w * 0.48
    d.pieslice([cx - w * 0.22, h * 0.06, cx + w * 0.22, h * 0.50], 180, 360, fill=NAVY)
    d.rectangle([cx - w * 0.26, h * 0.44, cx + w * 0.26, h * 0.50], fill=NAVY2)
    for i in range(5):
        x0 = cx - w * 0.23 + i * w * 0.10
        d.rectangle([x0, h * 0.50, x0 + w * 0.04, h * 0.72], fill=(245, 245, 240), outline=NAVY)
    d.rectangle([cx - w * 0.28, h * 0.72, cx + w * 0.28, h * 0.76], fill=NAVY2)
    d.rectangle([cx - w * 0.30, h * 0.76, cx + w * 0.30, h * 0.80], fill=NAVY)
    # ballot slip + check
    d.rectangle([w * 0.76, h * 0.10, w * 0.94, h * 0.36], fill=(255, 255, 255), outline=RED, width=2)
    d.line([w * 0.79, h * 0.24, w * 0.83, h * 0.30, w * 0.91, h * 0.16], fill=(31, 110, 60), width=3)
    # gold star
    sx, sy, r = w * 0.88, h * 0.52, w * 0.05
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
    d.polygon(pts, fill=GOLD)
    # red ribbon banner
    f_rb = font(F_SANS_B, max(9, int(h * 0.11)))
    rb = 'FIRST WOMAN PREMIER'
    rw = f_rb.getlength(rb) + 12
    d.rectangle([w - rw - 6, h * 0.82, w - 6, h * 0.82 + f_rb.getbbox('Ag')[3] + 8], fill=RED)
    d.text((w - rw, h * 0.84), rb, font=f_rb, fill=(255, 255, 255))
    # big number label
    f_big = font(F_SERIF_B, max(13, int(h * 0.20)))
    d.text((w * 0.06, h * 0.80), '48/88', font=f_big, fill=NAVY)
    # confetti dots
    for (cx2, cy2, col) in [(w * 0.30, h * 0.14, RED), (w * 0.68, h * 0.06, GOLD), (w * 0.94, h * 0.62, TEAL), (w * 0.04, h * 0.62, GOLD)]:
        d.ellipse([cx2 - 3, cy2 - 3, cx2 + 3, cy2 + 3], fill=col)
    return im

def ill_quake(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + sun + ground
    d.rectangle([0, 0, w, h * 0.72], fill=(190, 220, 235))
    d.ellipse([w * 0.86, h * 0.05, w * 0.96, h * 0.05 + w * 0.10], fill=(255, 220, 100))
    d.rectangle([0, h * 0.72, w, h], fill=(150, 140, 120))
    # seismograph zigzag across top
    pts = [(w * 0.04, h * 0.20)]
    for i, xx in enumerate([0.12, 0.20, 0.28, 0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.84]):
        pts.append((w * xx, h * (0.08 if i % 2 == 0 else 0.30)))
    d.line(pts, fill=RED, width=3, joint='curve')
    # three buildings: two upright, one tilted + cracked
    d.polygon([(w * 0.06, h * 0.72), (w * 0.08, h * 0.34), (w * 0.22, h * 0.34), (w * 0.20, h * 0.72)], fill=NAVY)
    d.polygon([(w * 0.26, h * 0.72), (w * 0.30, h * 0.42), (w * 0.42, h * 0.48), (w * 0.38, h * 0.72)], fill=NAVY2)
    d.polygon([(w * 0.48, h * 0.72), (w * 0.52, h * 0.26), (w * 0.64, h * 0.32), (w * 0.60, h * 0.72)], fill=RED)
    d.line([(w * 0.56, h * 0.32), (w * 0.54, h * 0.44), (w * 0.58, h * 0.52), (w * 0.55, h * 0.64)], fill=(255, 255, 255), width=2)
    # lit windows
    for (wx, wy) in [(w * 0.11, h * 0.42), (w * 0.14, h * 0.56), (w * 0.32, h * 0.52), (w * 0.36, h * 0.62), (w * 0.54, h * 0.40), (w * 0.56, h * 0.56)]:
        d.rectangle([wx, wy, wx + 6, wy + 6], fill=GOLD)
    # ground crack
    d.line([(w * 0.02, h * 0.74), (w * 0.16, h * 0.80), (w * 0.30, h * 0.74), (w * 0.46, h * 0.82), (w * 0.62, h * 0.76), (w * 0.78, h * 0.84)], fill=(40, 30, 20), width=2)
    # big M5.0 label (red on the light background, bottom-right)
    f_big = font(F_SERIF_B, max(14, int(h * 0.30)))
    d.text((w * 0.70, h * 0.58), 'M5.0', font=f_big, fill=RED)
    return im

def ill_kunar(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # mountains + ground
    d.rectangle([0, 0, w, h * 0.66], fill=(190, 220, 235))
    d.polygon([(0, h * 0.66), (w * 0.14, h * 0.30), (w * 0.28, h * 0.66)], fill=(140, 150, 160))
    d.polygon([(w * 0.20, h * 0.66), (w * 0.36, h * 0.38), (w * 0.52, h * 0.66)], fill=(120, 132, 144))
    d.rectangle([0, h * 0.66, w, h], fill=(170, 150, 110))
    # schoolhouse: roof, walls, door, windows, flag
    d.polygon([(w * 0.04, h * 0.52), (w * 0.24, h * 0.32), (w * 0.44, h * 0.52)], fill=RED)
    d.rectangle([w * 0.07, h * 0.52, w * 0.41, h * 0.88], fill=(222, 196, 140), outline=(120, 90, 50), width=2)
    d.rectangle([w * 0.21, h * 0.68, w * 0.27, h * 0.88], fill=(90, 60, 30))
    for wx in (w * 0.11, w * 0.32):
        d.rectangle([wx, h * 0.58, wx + w * 0.06, h * 0.68], fill=(180, 220, 240), outline=(90, 60, 30), width=1)
    d.line([(w * 0.46, h * 0.32), (w * 0.46, h * 0.14)], fill=(60, 60, 60), width=2)
    d.polygon([(w * 0.46, h * 0.14), (w * 0.56, h * 0.17), (w * 0.46, h * 0.21)], fill=(31, 110, 60))
    # blast starburst
    cx, cy, r = w * 0.74, h * 0.24, w * 0.10
    pts = []
    for i in range(16):
        ang = math.radians(i * 22.5)
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=GOLD, outline=(200, 120, 20))
    d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=RED)
    # debris dots + smoke
    for (dx, dy) in [(w * 0.60, h * 0.10), (w * 0.66, h * 0.05), (w * 0.86, h * 0.10), (w * 0.58, h * 0.42), (w * 0.88, h * 0.44)]:
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(90, 80, 70))
    d.ellipse([w * 0.62, h * 0.02, w * 0.70, h * 0.08], fill=(220, 220, 220))
    # casualty numbers, stacked vertically (never run together), inside the layer
    f_n = font(F_SANS_B, max(10, int(h * 0.16)))
    d.text((w * 0.58, h * 0.56), '10 dead', font=f_n, fill=RED)
    d.text((w * 0.58, h * 0.56 + f_n.getbbox('10 dead')[3] + 2), '110 hurt', font=f_n, fill=RED)
    return im

def ill_wedding(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + ground
    d.rectangle([0, 0, w, h * 0.70], fill=(200, 225, 235))
    d.rectangle([0, h * 0.70, w, h], fill=(140, 170, 120))
    # wedding hall: arched roof, walls, door, windows
    d.polygon([(w * 0.06, h * 0.70), (w * 0.06, h * 0.34), (w * 0.24, h * 0.16), (w * 0.42, h * 0.34), (w * 0.42, h * 0.70)], fill=(250, 244, 228), outline=(150, 120, 80), width=2)
    d.arc([w * 0.10, h * 0.22, w * 0.38, h * 0.70], 180, 360, fill=RED, width=3)
    d.rectangle([w * 0.20, h * 0.52, w * 0.28, h * 0.70], fill=(120, 80, 40))
    for wx in (w * 0.10, w * 0.32):
        d.rectangle([wx, h * 0.44, wx + w * 0.05, h * 0.54], fill=(180, 220, 240), outline=(120, 80, 40), width=1)
    # string lights along the arch
    for i, xx in enumerate([0.12, 0.18, 0.24, 0.30, 0.36]):
        d.ellipse([w * xx - 2, h * 0.26 - 2, w * xx + 2, h * 0.26 + 2], fill=GOLD if i % 2 == 0 else RED)
    # two interlocked gold rings
    d.ellipse([w * 0.50, h * 0.44, w * 0.66, h * 0.66], outline=GOLD, width=5)
    d.ellipse([w * 0.60, h * 0.44, w * 0.76, h * 0.66], outline=GOLD, width=5)
    # flowers at the base
    for (fx, fy, col) in [(w * 0.50, h * 0.74, (220, 90, 130)), (w * 0.56, h * 0.78, (240, 120, 140)), (w * 0.64, h * 0.74, (255, 200, 60)), (w * 0.72, h * 0.78, (220, 90, 130))]:
        d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=col)
    # explosion burst top-right
    cx, cy, r = w * 0.88, h * 0.22, w * 0.09
    pts = []
    for i in range(12):
        ang = math.radians(i * 30)
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=RED)
    d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=GOLD)
    # casualty numbers
    f_big = font(F_SERIF_B, max(14, int(h * 0.30)))
    d.text((w * 0.78, h * 0.56), '21', font=f_big, fill=NAVY)
    f_sm = font(F_SANS_B, max(9, int(h * 0.14)))
    d.text((w * 0.78, h * 0.56 + f_big.getbbox('21')[3] + 1), '5 kids', font=f_sm, fill=RED)
    return im

def ill_saudi(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # night sky + ground
    d.rectangle([0, 0, w, h], fill=(18, 28, 52))
    d.rectangle([0, h * 0.78, w, h], fill=(40, 36, 30))
    # stars + crescent moon
    for (sx, sy) in [(w * 0.08, h * 0.10), (w * 0.20, h * 0.06), (w * 0.38, h * 0.12), (w * 0.62, h * 0.06), (w * 0.78, h * 0.12), (w * 0.94, h * 0.08)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    d.ellipse([w * 0.46, h * 0.04, w * 0.54, h * 0.04 + w * 0.08], fill=(255, 226, 130))
    d.ellipse([w * 0.48, h * 0.05, w * 0.56, h * 0.05 + w * 0.08], fill=(18, 28, 52))
    # Riyadh skyline: Kingdom Centre (arch top), Al Faisaliah (ball top), blocks
    d.rectangle([w * 0.06, h * 0.42, w * 0.18, h * 0.78], fill=(70, 80, 110))
    d.polygon([(w * 0.06, h * 0.42), (w * 0.12, h * 0.30), (w * 0.18, h * 0.42)], fill=(70, 80, 110))
    d.rectangle([w * 0.10, h * 0.32, w * 0.14, h * 0.40], fill=(18, 28, 52))
    d.rectangle([w * 0.22, h * 0.50, w * 0.30, h * 0.78], fill=(90, 100, 130))
    d.ellipse([w * 0.24, h * 0.44, w * 0.28, h * 0.50], fill=(200, 200, 210))
    d.rectangle([w * 0.34, h * 0.58, w * 0.44, h * 0.78], fill=(60, 70, 100))
    # lit windows
    for (wx, wy) in [(w * 0.09, h * 0.50), (w * 0.13, h * 0.60), (w * 0.25, h * 0.56), (w * 0.27, h * 0.66), (w * 0.37, h * 0.64), (w * 0.40, h * 0.70)]:
        d.rectangle([wx, wy, wx + 4, wy + 4], fill=GOLD)
    # two incoming missiles (red, diving)
    for (mx, my, ang) in [(w * 0.72, h * 0.22, -30), (w * 0.88, h * 0.30, -45)]:
        d.polygon([(mx - 14, my - 4), (mx + 4, my), (mx - 14, my + 4)], fill=(200, 60, 40))
        d.rectangle([mx - 26, my - 3, mx - 14, my + 3], fill=(150, 40, 30))
    # Patriot interceptor going up + smoke trail
    ix, iy = w * 0.58, h * 0.52
    d.polygon([(ix, iy - 14), (ix + 6, iy + 4), (ix - 6, iy + 4)], fill=(255, 255, 255))
    d.rectangle([ix - 3, iy + 4, ix + 3, iy + 12], fill=(200, 200, 200))
    for i, (tx, ty) in enumerate([(w * 0.56, h * 0.68), (w * 0.54, h * 0.76), (w * 0.52, h * 0.84)]):
        d.ellipse([tx - 3, ty - 3, tx + 3, ty + 3], fill=(180, 180, 180))
    # interception burst
    bx, by, r = w * 0.70, h * 0.38, w * 0.06
    pts = []
    for i in range(10):
        a2 = math.radians(i * 36)
        rr = r if i % 2 == 0 else r * 0.5
        pts.append((bx + rr * math.cos(a2), by + rr * math.sin(a2)))
    d.polygon(pts, fill=GOLD)
    # small shield
    sx, sy = w * 0.92, h * 0.72
    d.polygon([(sx - 10, sy - 12), (sx + 10, sy - 12), (sx + 10, sy + 2), (sx, sy + 14), (sx - 10, sy + 2)], fill=TEAL, outline=(255, 255, 255), width=1)
    d.line([(sx - 5, sy - 2), (sx - 1, sy + 4), (sx + 6, sy - 6)], fill=(255, 255, 255), width=2)
    return im

def ill_netanyahu(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + ground + Knesset silhouette (background)
    d.rectangle([0, 0, w, h * 0.70], fill=(190, 220, 235))
    d.rectangle([0, h * 0.70, w, h], fill=(150, 140, 120))
    kx = w * 0.50
    d.pieslice([kx - w * 0.20, h * 0.06, kx + w * 0.20, h * 0.44], 180, 360, fill=(120, 140, 170))
    for i in range(4):
        x0 = kx - w * 0.17 + i * w * 0.09
        d.rectangle([x0, h * 0.36, x0 + w * 0.03, h * 0.58], fill=(200, 210, 220))
    d.rectangle([kx - w * 0.20, h * 0.58, kx + w * 0.20, h * 0.62], fill=(120, 140, 170))
    # Israeli flag (left)
    fx, fy = w * 0.05, h * 0.08
    d.rectangle([fx, fy, fx + w * 0.20, fy + h * 0.20], fill=(255, 255, 255), outline=NAVY, width=2)
    d.rectangle([fx, fy + 2, fx + w * 0.20, fy + 6], fill=(30, 80, 180))
    d.rectangle([fx, fy + h * 0.20 - 6, fx + w * 0.20, fy + h * 0.20 - 2], fill=(30, 80, 180))
    # Star of David (two triangles)
    scx, scy, sr = fx + w * 0.10, fy + h * 0.10, w * 0.035
    d.polygon([(scx, scy - sr), (scx - sr * 0.9, scy + sr * 0.7), (scx + sr * 0.9, scy + sr * 0.7)], outline=(30, 80, 180), width=2)
    d.polygon([(scx, scy + sr), (scx - sr * 0.9, scy - sr * 0.7), (scx + sr * 0.9, scy - sr * 0.7)], outline=(30, 80, 180), width=2)
    # two figures shaking hands
    for fx2, col in ((w * 0.28, NAVY), (w * 0.66, (90, 90, 90))):
        d.ellipse([fx2 - 9, h * 0.42, fx2 + 9, h * 0.42 + 18], fill=(232, 190, 150))
        d.polygon([(fx2 - 15, h * 0.90), (fx2 - 12, h * 0.60), (fx2 + 12, h * 0.60), (fx2 + 15, h * 0.90)], fill=col)
        d.rectangle([fx2 - 3, h * 0.60, fx2 + 3, h * 0.72], fill=(255, 255, 255))
    d.ellipse([w * 0.44, h * 0.64, w * 0.52, h * 0.72], fill=(232, 190, 150))
    # podium + mic + paper
    d.rectangle([w * 0.36, h * 0.74, w * 0.60, h * 0.80], fill=NAVY2)
    d.rectangle([w * 0.39, h * 0.80, w * 0.57, h * 0.94], fill=NAVY)
    d.line([(w * 0.58, h * 0.74), (w * 0.62, h * 0.62)], fill=(60, 60, 60), width=2)
    d.ellipse([w * 0.60, h * 0.58, w * 0.64, h * 0.62], fill=(60, 60, 60))
    d.rectangle([w * 0.40, h * 0.68, w * 0.48, h * 0.73], fill=(255, 255, 255), outline=(150, 150, 150))
    return im

def ill_france(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + ground
    d.rectangle([0, 0, w, h * 0.72], fill=(190, 220, 235))
    d.rectangle([0, h * 0.72, w, h], fill=(150, 140, 120))
    # red banner with 44,500 (top)
    f_rb = font(F_SANS_B, max(11, int(h * 0.20)))
    rb = '44,500'
    rw = f_rb.getlength(rb) + 12
    d.rectangle([w * 0.52, h * 0.04, w * 0.52 + rw, h * 0.04 + f_rb.getbbox('44,500')[3] + 8], fill=RED)
    d.text((w * 0.52 + 6, h * 0.05), rb, font=f_rb, fill=(255, 255, 255))
    f_cap = font(F_SANS, max(8, int(h * 0.12)))
    d.text((w * 0.52, h * 0.04 + f_rb.getbbox('44,500')[3] + 10), 'Paris 12,500', font=f_cap, fill=NAVY)
    # Eiffel Tower (left): legs + crossbars + spire
    tx = w * 0.16
    d.line([(tx - w * 0.10, h * 0.72), (tx, h * 0.10)], fill=(120, 90, 60), width=4)
    d.line([(tx + w * 0.10, h * 0.72), (tx, h * 0.10)], fill=(120, 90, 60), width=4)
    for yy in (h * 0.52, h * 0.38, h * 0.26):
        d.line([(tx - w * 0.07, yy), (tx + w * 0.07, yy)], fill=(120, 90, 60), width=3)
    d.line([(tx, h * 0.10), (tx, h * 0.04)], fill=(120, 90, 60), width=3)
    # 7 protesters (row, varied colours)
    for i, col in enumerate((NAVY, NAVY2, TEAL, RED, GOLD, (120, 70, 140), (90, 140, 60))):
        x = w * (0.38 + i * 0.085)
        d.ellipse([x - 6, h * 0.50, x + 6, h * 0.50 + 12], fill=(232, 190, 150))
        d.polygon([(x - 9, h * 0.90), (x - 7, h * 0.62), (x + 7, h * 0.62), (x + 9, h * 0.90)], fill=col)
    # 2 placards held up
    for px in (w * 0.46, w * 0.72):
        d.rectangle([px - 12, h * 0.30, px + 12, h * 0.44], fill=(255, 255, 255), outline=NAVY, width=2)
        d.line([(px, h * 0.44), (px, h * 0.56)], fill=NAVY, width=2)
        d.line([(px - 8, h * 0.37), (px + 8, h * 0.37)], fill=RED, width=2)
    return im

def ill_blackfriday(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # background
    d.rectangle([0, 0, w, h], fill=(240, 238, 228))
    # rising bar chart (left)
    d.line([(w * 0.06, h * 0.78), (w * 0.40, h * 0.78)], fill=NAVY, width=2)
    d.line([(w * 0.06, h * 0.78), (w * 0.06, h * 0.30)], fill=NAVY, width=2)
    for i, bh in enumerate([0.14, 0.24, 0.36, 0.48]):
        x0 = w * (0.09 + i * 0.08)
        d.rectangle([x0, h * 0.78 - h * bh, x0 + w * 0.05, h * 0.78], fill=TEAL if i < 3 else GOLD)
    d.line([(w * 0.08, h * 0.60), (w * 0.16, h * 0.50), (w * 0.24, h * 0.40), (w * 0.33, h * 0.28)], fill=RED, width=2)
    # laptop with cart icon (centre)
    d.rectangle([w * 0.44, h * 0.26, w * 0.72, h * 0.62], fill=(40, 40, 48), outline=(20, 20, 20), width=2)
    d.rectangle([w * 0.46, h * 0.28, w * 0.70, h * 0.60], fill=(200, 225, 240))
    d.rectangle([w * 0.40, h * 0.62, w * 0.76, h * 0.68], fill=(60, 60, 68))
    # cart on screen
    d.polygon([(w * 0.50, h * 0.34), (w * 0.66, h * 0.34), (w * 0.63, h * 0.50), (w * 0.53, h * 0.50)], fill=NAVY)
    d.ellipse([w * 0.54, h * 0.52, w * 0.56, h * 0.54], fill=NAVY)
    d.ellipse([w * 0.60, h * 0.52, w * 0.62, h * 0.54], fill=NAVY)
    # two shopping bags (right)
    for bx, col in ((w * 0.76, GOLD), (w * 0.86, RED)):
        d.polygon([(bx, h * 0.44), (bx + w * 0.10, h * 0.44), (bx + w * 0.08, h * 0.80), (bx + w * 0.02, h * 0.80)], fill=col, outline=(120, 80, 10), width=1)
        d.arc([bx + w * 0.02, h * 0.32, bx + w * 0.08, h * 0.50], 180, 360, fill=(90, 60, 10), width=2)
    # SALE tag
    d.polygon([(w * 0.06, h * 0.08), (w * 0.22, h * 0.08), (w * 0.22, h * 0.20), (w * 0.06, h * 0.20)], fill=RED)
    d.text((w * 0.08, h * 0.10), 'SALE', font=font(F_SANS_B, max(8, int(h * 0.11))), fill=(255, 255, 255))
    # big $13.1B label
    f_big = font(F_SERIF_B, max(13, int(h * 0.26)))
    d.text((w * 0.44, h * 0.72), '$13.1B', font=f_big, fill=NAVY)
    return im

def ill_macys(w, h):
    im = layer(w, h); d = ImageDraw.Draw(im)
    # sky + street + background buildings
    d.rectangle([0, 0, w, h * 0.66], fill=(190, 220, 235))
    d.rectangle([0, h * 0.66, w, h], fill=(120, 120, 125))
    for bx in (w * 0.02, w * 0.86):
        d.rectangle([bx, h * 0.30, bx + w * 0.12, h * 0.66], fill=(150, 155, 165))
        for wy in (h * 0.36, h * 0.46, h * 0.56):
            d.rectangle([bx + 4, wy, bx + w * 0.05, wy + 5], fill=GOLD)
            d.rectangle([bx + w * 0.07, wy, bx + w * 0.11, wy + 5], fill=GOLD)
    # three balloons with strings
    for (cx, cy, r, col) in [(w * 0.30, h * 0.26, w * 0.11, RED), (w * 0.52, h * 0.18, w * 0.09, (40, 110, 180)), (w * 0.70, h * 0.28, w * 0.08, GOLD)]:
        d.ellipse([cx - r, cy - r * 1.15, cx + r, cy + r * 1.15], fill=col, outline=(120, 40, 25), width=2)
        d.ellipse([cx - r * 0.5, cy - r * 0.8, cx - r * 0.1, cy - r * 0.3], fill=(255, 255, 255))
        d.line([(cx, cy + r * 1.15), (cx - 6, h * 0.66)], fill=(90, 60, 10), width=2)
    # gold star balloon accent
    sx, sy, r = w * 0.88, h * 0.12, w * 0.05
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
    d.polygon(pts, fill=GOLD)
    # confetti
    for (cx, cy, col) in [(w * 0.10, h * 0.20, TEAL), (w * 0.44, h * 0.10, RED), (w * 0.62, h * 0.44, GOLD), (w * 0.80, h * 0.50, NAVY), (w * 0.94, h * 0.60, TEAL), (w * 0.20, h * 0.56, GOLD)]:
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=col)
    # street crowd
    for i, col in enumerate((NAVY, RED, TEAL, GOLD, NAVY2)):
        x = w * (0.24 + i * 0.13)
        d.ellipse([x - 6, h * 0.70, x + 6, h * 0.70 + 11], fill=(232, 190, 150))
        d.polygon([(x - 9, h * 0.98), (x - 7, h * 0.80), (x + 7, h * 0.80), (x + 9, h * 0.98)], fill=col)
    # big 100th label
    f_big = font(F_SERIF_B, max(13, int(h * 0.26)))
    d.text((w * 0.04, h * 0.68), '100th', font=f_big, fill=(255, 255, 255))
    return im

ILLUSTRATIONS = {
    1: ill_taiwan, 2: ill_falklands, 3: ill_victoria, 4: ill_quake, 5: ill_kunar,
    6: ill_wedding, 7: ill_saudi, 8: ill_netanyahu, 9: ill_france, 10: ill_blackfriday,
    11: ill_macys,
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
        if num == 42:
            # Rakhine dot (~3px from Moe Bye dot 6): number goes BELOW the merged
            # blob in the SE Asia region colour, with a white halo so it reads
            # on both land and sea.
            d.text((px - tw / 2, py + 10), str(num), font=fnt, fill=REGION_COLORS['SE ASIA'],
                   stroke_width=2, stroke_fill=(255, 255, 255))
        else:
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
    nums = [('42', 'STORIES'), ('12', 'REGIONS'), ('1,246', 'DRONES'),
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
    # ---- 8 scenes below the top heroes: two rows of 4 (4+4) ----
    def scene_row(stories, y, row_h):
        sw2 = (W - 2 * MX - 3 * 8) // 4
        ill_h = 72
        for i, st in enumerate(stories):
            num, head, deck, region, status, src, _dot = st
            x = MX + i * (sw2 + 8)
            d.rectangle([x, y, x + sw2, y + row_h], fill=PANEL, outline=RULE, width=1)
            ill = ILLUSTRATIONS[num](sw2 - 12, ill_h)
            img.paste(ill, (x + 6, y + 6), ill)
            r = 10
            bx, by = x + 12, y + 12
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED, outline=(255, 255, 255), width=2)
            f_nb = font(F_SANS_B, 11)
            tw = f_nb.getlength(str(num))
            d.text((bx - tw / 2, by - 6), str(num), font=f_nb, fill=(255, 255, 255))
            ty = y + 6 + ill_h + 4
            f_h = fit_font(F_SANS_B, head, sw2 - 12, 12)
            lines = fit_lines(head, f_h, sw2 - 12, 2)
            ly = ty
            for ln in lines:
                d.text((x + 6, ly), ln, font=f_h, fill=INK)
                ly += 14
            f_dk = font(F_SANS, 10)
            dl = fit_lines(deck, f_dk, sw2 - 12, 2)
            for ln in dl:
                d.text((x + 6, ly), ln, font=f_dk, fill=MUTED)
                ly += 13
            f_tg = font(F_SANS_B, 8)
            tag(d, x + 6, y + row_h - 18, region, (255, 255, 255), REGION_COLORS[region], f_tg)
        return y + row_h + GAP
    ROWH = 140
    y = scene_row(STORIES[3:7], y, ROWH)
    y = scene_row(STORIES[7:11], y, ROWH)
    # ---- map + briefs ----
    MAPH = 230
    map_w = 330
    d.rectangle([MX, y, MX + map_w, y + MAPH], fill=PANEL, outline=RULE, width=1)
    f_mt = font(F_SANS_B, 12)
    d.text((MX + 10, y + 6), 'WHERE IT HAPPENED', font=f_mt, fill=NAVY)
    map_x, map_y, map_w2, map_h2 = MX + 8, y + 26, map_w - 16, 138
    draw_map(img, map_x, map_y, map_w2, map_h2)
    # region index (3 cols x 4 rows = 12 regions)
    f_ri = font(F_SANS, 9)
    iy = y + 26 + map_h2 + 8
    for ci in range(3):
        for ri in range(4):
            idx = ci * 4 + ri
            if idx >= len(REGION_INDEX):
                break
            name, cnt = REGION_INDEX[idx]
            xx = MX + 10 + ci * 105
            yy = iy + ri * 12
            # colour key by region name
            key = {'N. America': 'N. AMERICA', 'S. America': 'S. AMERICA', 'W. Europe': 'W. EUROPE',
                   'S. Europe': 'S. EUROPE', 'E. Europe': 'E. EUROPE', 'Middle East': 'MIDDLE EAST',
                   'Gulf': 'GULF', 'Africa': 'AFRICA',
                   'S. Asia': 'S. ASIA', 'E. Asia': 'E. ASIA', 'SE Asia': 'SE ASIA', 'Oceania': 'OCEANIA'}[name]
            d.rectangle([xx, yy + 1, xx + 8, yy + 9], fill=REGION_COLORS[key])
            d.text((xx + 12, yy), f'{name} {cnt}', font=f_ri, fill=INK)
    # briefs panel
    bx0 = MX + map_w + 8
    bw_ = W - MX - bx0
    d.rectangle([bx0, y, bx0 + bw_, y + MAPH], fill=PANEL, outline=RULE, width=1)
    d.text((bx0 + 10, y + 6), 'ALSO ON 28 NOVEMBER', font=f_mt, fill=NAVY)
    f_bf = font(F_SANS, 9)
    col_w = (bw_ - 20) // 2
    per_col = 16
    for ci in range(2):
        for ri in range(per_col):
            idx = ci * per_col + ri
            if idx >= len(BRIEFS):
                break
            num, text, src = BRIEFS[idx]
            xx = bx0 + 10 + ci * (col_w + 4)
            yy = y + 26 + ri * 12
            story = f'{num}. {text}'
            suffix = f' \u00b7 {src}'
            # shrink font if story + source too wide; source stays attached
            f_use = f_bf
            if f_use.getlength(story + suffix) > col_w:
                f_use = font(F_SANS, 8)
            if f_use.getlength(story + suffix) > col_w:
                # last resort: story only, truncated as before
                line = story
                while f_use.getlength(line + ' ...') > col_w and len(line) > 10:
                    line = line[:-1]
                d.text((xx, yy), line + ' ...', font=f_use, fill=INK)
            else:
                d.text((xx, yy), story, font=f_use, fill=INK)
                d.text((xx + f_use.getlength(story), yy), suffix, font=f_use, fill=MUTED)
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
