"""EP04 Part 1 - Marry First, Love Later (16:9, cinematic)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from cine import *  # noqa
from geo import Flat

AUD = os.path.join(HERE, "part1_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part1_lines.json"), encoding="utf-8"))
LEAD = [0.5] + [0.6] * (len(DUR) - 1)
def bt(i, frac):  # time inside shot i where narration reaches fraction frac
    return LEAD[i] + DUR[i] * frac

# ---------------------------------------------------------------- maps
def land_mask(fl):
    lay = fl.land(0); m = np.zeros((H, W), np.float32)
    if lay is not None: m[lay.y:lay.y + lay.a.shape[0], lay.x:lay.x + lay.a.shape[1]] = lay.a / 255
    return m
def map_canvas(m, sea=((10, 22, 30), (16, 34, 44)), landc=(214, 176, 120)):
    lc = np.full((H, W, 3), landc, np.float32) * (0.9 + 0.1 * (PAPER[..., :1] / 255))
    base = sky(*sea) * (1 - m[..., None]) + lc * m[..., None]
    e = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), np.float32) / 255 - m
    comp_a(base, np.clip(e, 0, 1) * 0.8, 0, 0, (50, 30, 16))
    return base
def region_glow(fl, lon0, lon1, lat0, lat1, m, blur=12):
    x0, y0 = fl.P(lon0, lat1); x1, y1 = fl.P(lon1, lat0)
    r = np.zeros((H, W), np.float32); r[int(max(y0, 0)):int(min(y1, H)), int(max(x0, 0)):int(min(x1, W))] = 1
    r *= m
    e = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    return r, e

FW = Flat(60, 18, 9.5); MW = land_mask(FW); BASEW = map_canvas(MW)
IND_W, IND_WG = region_glow(FW, 68, 89, 6, 30, MW, 18)

FS = Flat(73.5, 30.0, 95); MS = land_mask(FS); BASES = map_canvas(MS, landc=(200, 170, 120))
RIVERS = {
    "Indus": [(35.9, 74.5), (34.0, 72.9), (32.0, 71.5), (30.0, 70.9), (28.0, 69.7), (26.0, 68.4), (24.6, 67.7)],
    "Jhelum": [(34.1, 74.8), (33.2, 73.6), (32.5, 73.4), (31.2, 72.2)],
    "Chenab": [(33.2, 75.8), (32.8, 74.6), (32.0, 73.6), (31.2, 72.2), (29.4, 71.0)],
    "Ravi": [(32.4, 76.0), (31.6, 74.4), (30.8, 72.4)],
    "Beas": [(32.0, 77.1), (31.6, 75.9), (31.2, 75.0)],
    "Sutlej": [(31.4, 77.5), (31.2, 76.4), (31.0, 75.0), (30.0, 73.5), (29.3, 71.0)],
    "Sarasvati": [(30.7, 77.0), (29.6, 75.7), (29.0, 74.3), (28.3, 72.8)],
}
RIVL = {k: FS.line(v, 10) for k, v in RIVERS.items()}

# ---------------------------------------------------------------- small icons (drawn in mask d)
def kundli(d, cx, cy, r):
    d.rectangle([cx - r, cy - r, cx + r, cy + r], outline=255, width=6)
    d.line([cx - r, cy - r, cx + r, cy + r], fill=255, width=5); d.line([cx + r, cy - r, cx - r, cy + r], fill=255, width=5)
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=255, width=5)

def wheat(d, cx, cy, s):
    d.line([cx, cy + 160 * s, cx, cy - 120 * s], fill=255, width=int(8 * s))
    for k in range(6):
        y = cy - 110 * s + k * 34 * s
        for sd in (-1, 1): d.ellipse(B((cx + sd * 6 * s, y), (cx + sd * 44 * s, y + 22 * s)), fill=255)
    d.ellipse([cx - 14 * s, cy - 150 * s, cx + 14 * s, cy - 105 * s], fill=255)

def gada(d, cx, cy, s):
    d.line([cx, cy + 170 * s, cx, cy - 40 * s], fill=255, width=int(18 * s))
    d.ellipse([cx - 75 * s, cy - 170 * s, cx + 75 * s, cy - 20 * s], fill=255)
    d.polygon([(cx - 12 * s, cy - 165 * s), (cx + 12 * s, cy - 165 * s), (cx, cy - 215 * s)], fill=255)

def coins(d, cx, cy, s):
    for k in range(6): d.ellipse([cx - 90 * s, cy + 120 * s - k * 38 * s, cx + 90 * s, cy + 160 * s - k * 38 * s], fill=255)

def lotus(d, cx, cy, s):
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a - 90); tx, ty = cx + math.cos(r) * 150 * s, cy + 40 * s + math.sin(r) * 150 * s
        d.polygon([(cx, cy + 60 * s), (cx + math.cos(r + 0.5) * 60 * s, cy + 40 * s + math.sin(r + 0.5) * 60 * s), (tx, ty),
                   (cx + math.cos(r - 0.5) * 60 * s, cy + 40 * s + math.sin(r - 0.5) * 60 * s)], fill=255)

def seasons(d, cx, cy, s, ph):
    d.ellipse([cx - 120 * s, cy - 120 * s, cx + 120 * s, cy + 120 * s], outline=255, width=int(10 * s))
    for k in range(4):
        a = ph + k * math.pi / 2; px, py = cx + math.cos(a) * 120 * s, cy + math.sin(a) * 120 * s
        d.ellipse([px - 28 * s, py - 28 * s, px + 28 * s, py + 28 * s], fill=255)

def child(d, cx, cy, s):
    person(d, cx - 90 * s, cy + 160 * s, s * 1.0, 1)
    person(d, cx + 30 * s, cy + 160 * s, s * 0.55, 1)
    person(d, cx + 130 * s, cy + 160 * s, s * 0.95, -1, female=True)

def friends(d, cx, cy, s):
    person(d, cx - 70 * s, cy + 160 * s, s, 1, arm=-0.6)
    person(d, cx + 70 * s, cy + 160 * s, s, -1, female=True, arm=-0.6)

# ---------------------------------------------------------------- shots
def s0(t, dur):  # world map, India glows
    cv = BASEW.copy()
    k = P(t, 0.3, 1.2)
    comp_a(cv, IND_W * k * 0.75, 0, 0, (255, 120, 40))
    comp_a(cv, np.clip(IND_WG * 2.2 * k * (0.8 + 0.2 * math.sin(t * 4)), 0, 1), 0, 0, (255, 150, 60))
    dust(cv, t, 0.3)
    T(cv, "LOWEST DIVORCE RATE", 175, t, bt(0, 0.45), 96, GOLD)
    T(cv, "IN THE WORLD", 275, t, bt(0, 0.75), 60, CREAM, kind="bold", pop=False)
    ix, iy = FW.P(79, 20)
    return cv, lerp(1.0, 1.15, ease(t / dur)), ix, CY + 60, 0, 0

def s1(t, dur):  # THEY DON'T CHOOSE
    cv = sky((14, 10, 12), (40, 20, 16))
    embers(cv, t, 0.4)
    comp(cv, mk(lambda d: [person(d, 520, 900, 1.5, 1), person(d, 1400, 900, 1.45, -1, female=True)]), (4, 2, 2))
    comp(cv, mk(lambda d: d.rectangle([0, 900, W, H], fill=255)), (6, 4, 4))
    T(cv, "THEY DON'T", 330, t, bt(1, 0.45), 130, CREAM)
    T(cv, "CHOOSE", 500, t, bt(1, 0.6), 170, BLOOD)
    return cv, lerp(1.0, 1.06, ease(t / dur)), CX, 500, 0, 0

def s2(t, dur):  # strangers / parents / stars
    cv = sky((10, 12, 30), (40, 30, 50)); stars(cv, t, 0.7)
    g = 1 - 0.25 * P(t, bt(2, 0.3), bt(2, 0.5))
    comp(cv, mk(lambda d: [person(d, CX - 500 * g, 930, 1.6, 1), person(d, CX + 500 * g, 930, 1.55, -1, female=True)]), (6, 4, 10))
    pk = P(t, bt(2, 0.3), bt(2, 0.45))
    if pk > 0:
        comp(cv, mk(lambda d: [person(d, CX - 800, 930, 1.9, 1, arm=1.0), person(d, CX + 800, 930, 1.9, -1, arm=1.0)]), (30, 22, 30), pk)
    sk = P(t, bt(2, 0.62), bt(2, 0.8))
    if sk > 0:
        L = mk(lambda d: kundli(d, CX, 400, 200))
        comp(cv, L, GOLD, sk * (0.8 + 0.2 * math.sin(t * 5)))
        blob(cv, CX, 400, 260, (255, 200, 120), 0.25 * sk)
    T(cv, "STRANGERS", 120, t, bt(2, 0.02), 80, CREAM, dur=bt(2, 0.28))
    T(cv, "CHOSEN BY PARENTS", 120, t, bt(2, 0.32), 80, CREAM, dur=bt(2, 0.28))
    T(cv, "MATCHED BY THE STARS", 120, t, bt(2, 0.62), 80, GOLD)
    comp(cv, mk(lambda d: d.rectangle([0, 930, W, H], fill=255)), (6, 4, 8))
    return cv, 1.0, CX, CY, 0, 0

_rk = random.Random(5)
CRACKS = []
for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):
    pts = [(CX, 520)]; r = 0
    while r < 1300:
        r += _rk.uniform(60, 140); aa = a + _rk.uniform(-0.15, 0.15)
        pts.append((CX + math.cos(aa) * r, 520 + math.sin(aa) * r))
    CRACKS.append(pts)
def s3(t, dur):  # recipe for disaster - glass crack
    cv = sky((30, 20, 24), (70, 30, 24))
    comp(cv, mk(lambda d: [person(d, CX - 120, 930, 1.6, 1), person(d, CX + 120, 930, 1.55, -1, female=True)]), (8, 4, 4))
    comp(cv, mk(lambda d: d.rectangle([0, 930, W, H], fill=255)), (10, 6, 6))
    tk = bt(3, 0.65)
    if t > tk:
        k = P(t, tk, tk + 0.35)
        comp(cv, mk(lambda d: [ppoly(d, p, k, 4) for p in CRACKS]), (240, 235, 230), 0.9)
        if t < tk + 0.12: cv += 255 * 0.5 * (1 - (t - tk) / 0.12)
        T(cv, "DISASTER?", 260, t, tk, 150, BLOOD)
    sh = 10 * math.sin(t * 60) * max(0, 1 - (t - tk) / 0.4) if t > tk else 0
    return cv, 1.02, CX, CY, sh, 0

def s4(t, dur):  # west: love -> marriage
    cv = sky((60, 70, 120), (240, 150, 150))
    blob(cv, 1450, 650, 200, (255, 230, 200), 0.8)
    comp(cv, mk(lambda d: d.rectangle([0, 900, W, H], fill=255)), (40, 30, 50))
    g = ease(t / dur)
    comp(cv, mk(lambda d: [person(d, 700 + 120 * g, 900, 1.5, 1, arm=0.3 * g), person(d, 1220 - 120 * g, 900, 1.45, -1, female=True, arm=0.3 * g)]), (30, 20, 40))
    if t > bt(4, 0.35): blob(cv, CX, 520, 80, (255, 120, 150), 0.6 * P(t, bt(4, 0.35), bt(4, 0.55)))
    T(cv, "LOVE", 200, t, bt(4, 0.3), 110, PINK, x=520)
    T(cv, "→", 200, t, bt(4, 0.6), 110, CREAM, x=850)
    T(cv, "MARRIAGE", 200, t, bt(4, 0.72), 110, CREAM, x=1330)
    return cv, lerp(1.0, 1.05, g), CX, 600, 0, 0

def s5(t, dur):  # india: marriage -> love, mandap
    cv = sky((20, 10, 10), (110, 40, 20))
    comp(cv, mk(lambda d: mandap(d, CX, 940, 1.1)), (14, 6, 6))
    flame(cv, CX, 930, 0.55, t, 1.0, 3)
    comp(cv, mk(lambda d: [seated(d, CX - 200, 940, 1.4, 1), seated(d, CX + 200, 940, 1.35, -1, female=True)]), (10, 4, 4))
    embers(cv, t, 0.6, 940)
    comp(cv, mk(lambda d: d.rectangle([0, 940, W, H], fill=255)), (12, 6, 6))
    T(cv, "MARRIAGE", 150, t, bt(5, 0.35), 100, CREAM, x=600)
    T(cv, "→", 150, t, bt(5, 0.55), 100, CREAM, x=1060)
    T(cv, "LOVE", 150, t, bt(5, 0.75), 110, PINK, x=1360)
    return cv, lerp(1.06, 1.0, ease(t / dur)), CX, 600, 0, 0

def s6(t, dur):  # title card
    cv = sky((6, 4, 4), (40, 12, 6))
    flame(cv, CX, 1080, 1.3, t, 0.9, 1); embers(cv, t, 1.0)
    T(cv, "WHY INDIAN MARRIAGES", 330, t, 0.3, 110, CREAM)
    T(cv, "ARE SO DIFFERENT", 470, t, 0.7, 130, GOLD)
    T(cv, "3,000 YEARS", 640, t, bt(6, 0.75), 70, CREAM, kind="bold", pop=False)
    return cv, lerp(1.0, 1.06, ease(t / dur)), CX, 480, 0, 0

def s7(t, dur):  # timeline: song older than Rome, Buddha
    cv = sky((14, 10, 10), (34, 20, 14)); dust(cv, t, 0.3)
    k = P(t, 0.1, 0.9)
    comp(cv, mk(lambda d: d.line([380, 560, 380 + 1260 * k, 560], fill=255, width=8)), CREAM, 0.8)
    X = lambda yr: 380 + (yr + 1500) / 3500 * 1260   # -1500 .. 2000
    marks = [(-1500, "RIG VEDA", "c. 1500 BCE", GOLD, 0.1), (-753, "ROME", "753 BCE", CREAM, bt(7, 0.55)), (-480, "BUDDHA", "c. 500 BCE", CREAM, bt(7, 0.8)), (2026, "TODAY", "", CREAM, 0.6)]
    for yr, a, b, col, t0 in marks:
        x = X(min(yr, 2000))
        if t >= t0:
            kk = P(t, t0, t0 + 0.3)
            comp(cv, mk(lambda d, x=x: d.ellipse([x - 22, 538, x + 22, 582], fill=255)), col, kk)
            up = yr in (-1500, -480)
            T(cv, a, 450 if up else 670, t, t0, 64 if yr != -1500 else 80, col, x=x)
            if b: T(cv, b, 380 if up else 740, t, t0 + 0.1, 40, col, kind="bold", x=x, pop=False)
    if t > 0.2: blob(cv, X(-1500), 560, 120, (255, 190, 90), 0.5 + 0.2 * math.sin(t * 4))
    return cv, lerp(1.0, 1.04, ease(t / dur)), CX, CY, 0, 0

def s8(t, dur):  # Sapta Sindhu map with seven rivers
    cv = BASES.copy()
    for i, (nm, L) in enumerate(RIVL.items()):
        k = P(t, 0.4 + i * 0.35, 1.2 + i * 0.35)
        if k <= 0: continue
        comp(cv, L, (70, 160, 220), 0.25 * k, wp=(k, "tb")); comp(cv, L, (40, 110, 170), k, wp=(k, "tb"))
    T(cv, "SAPTA SINDHU", 120, t, bt(8, 0.3), 90, GOLD)
    T(cv, "the land of seven rivers", 210, t, bt(8, 0.4), 50, CREAM, kind="ital", pop=False)
    if t > bt(8, 0.75):
        x, y = FS.P(75.5, 31.0); kk = P(t, bt(8, 0.75), bt(8, 0.9))
        label_box(cv, "RIG VEDA", font(60), x, y - 100, kk, fg=RED)
        blob(cv, x, y, 60, (255, 120, 40), 0.7 * kk)
    return cv, lerp(1.08, 1.0, ease(t / dur)), CX, CY, 0, 0

def s9(t, dur):  # palm-leaf manuscript: storm, fire, sky... one hymn glows
    cv = sky((24, 14, 8), (50, 30, 14))
    blob(cv, 300, 300, 300, (255, 180, 90), 0.25)
    for j in range(4):
        y = 300 + j * 150
        comp(cv, mk(lambda d, y=y: d.rounded_rectangle([200, y, 1720, y + 110], radius=50, fill=255)), (200, 160, 100), 1)
        comp(cv, mk(lambda d, y=y: d.ellipse([940, y + 45, 980, y + 65], fill=255)), (60, 40, 20))
        for r in range(2):
            pts = [(260 + q, y + 35 + r * 40 + 4 * math.sin(q / 17 + j + r)) for q in range(0, 620, 18)] + []
            comp(cv, mk(lambda d, pts=pts: d.line(pts, fill=255, width=4)), (70, 40, 20), 0.8)
            pts2 = [(1020 + q, y + 35 + r * 40 + 4 * math.sin(q / 17 + j * 2 + r)) for q in range(0, 640, 18)]
            comp(cv, mk(lambda d, pts2=pts2: d.line(pts2, fill=255, width=4)), (70, 40, 20), 0.8)
    for i, (w, t0) in enumerate((("STORM", 0.15), ("FIRE", 0.3), ("SKY", 0.42))):
        T(cv, w, 160, t, bt(9, t0), 70, CREAM, x=560 + i * 400, dur=bt(9, 0.62) - bt(9, t0))
    gk = P(t, bt(9, 0.65), bt(9, 0.8))
    if gk > 0:
        comp(cv, mk(lambda d: d.rounded_rectangle([200, 600, 1720, 710], radius=50, outline=255, width=8)), GOLD, gk)
        blob(cv, CX, 655, 500, (255, 200, 100), 0.35 * gk)
        T(cv, "ONE HYMN IS DIFFERENT", 160, t, bt(9, 0.68), 80, GOLD)
    return cv, lerp(1.0, 1.08, ease(t / dur)), CX, 650, 0, 0

def s10(t, dur):  # bride = daughter of the Sun
    cv = sky((8, 6, 20), (60, 30, 40)); stars(cv, t, 0.8)
    k = P(t, 0.2, 1.5)
    blob(cv, CX, 520, 520, (255, 170, 80), 0.45 * k); blob(cv, CX, 520, 260, (255, 230, 160), 0.9 * k); blob(cv, CX, 520, 120, (255, 255, 230), k)
    fk = P(t, bt(10, 0.6), bt(10, 0.85))
    if fk > 0: comp(cv, mk(lambda d: person(d, CX, 800, 2.1, 1, female=True)), (60, 20, 10), fk)
    T(cv, "A WEDDING", 140, t, bt(10, 0.05), 90, CREAM, dur=bt(10, 0.5))
    T(cv, "SURYA", 140, t, bt(10, 0.6), 110, GOLD)
    T(cv, "daughter of the Sun", 950, t, bt(10, 0.7), 54, CREAM, kind="ital", pop=False)
    return cv, lerp(1.0, 1.1, ease(t / dur)), CX, 560, 0, 0

def s11(t, dur):  # groom = Soma, the Moon
    cv = sky((4, 6, 20), (20, 24, 60)); stars(cv, t, 1.0)
    blob(cv, 300, 520, 300, (255, 170, 80), 0.3)
    my = lerp(900, 420, ease(t / (dur * 0.8)))
    blob(cv, 1350, my, 380, (150, 170, 255), 0.35); blob(cv, 1350, my, 150, (240, 245, 255), 1.0)
    comp(cv, mk(lambda d: person(d, 1350, my + 520, 1.9, -1, crown=True)), (10, 14, 40), P(t, 0.4, 1.0))
    T(cv, "SOMA", 150, t, bt(11, 0.4), 120, (200, 215, 255), x=1350)
    T(cv, "the Moon", 260, t, bt(11, 0.7), 54, CREAM, kind="ital", x=1350, pop=False)
    return cv, 1.0, CX, CY, 0, 0

def s12(t, dur):  # cosmic wedding -> modern mandap (match cut)
    cut = bt(12, 0.45)
    if t < cut:
        cv = sky((6, 6, 20), (40, 26, 50)); stars(cv, t)
        blob(cv, 560, 480, 200, (255, 220, 150), 0.9); blob(cv, 1360, 480, 140, (230, 240, 255), 0.95)
        comp(cv, mk(lambda d: [person(d, 760, 900, 1.6, 1, female=True), person(d, 1160, 900, 1.6, -1, crown=True)]), (20, 14, 40))
        T(cv, "THE STRANGE PART", 160, t, bt(12, 0.05), 80, GOLD)
        z = lerp(1.0, 1.25, ease(t / cut))
    else:
        tt = t - cut
        cv = sky((30, 14, 10), (140, 60, 30))
        comp(cv, mk(lambda d: mandap(d, CX, 960, 1.15)), (18, 8, 6))
        flame(cv, CX, 950, 0.55, t, 1.0, 6)
        comp(cv, mk(lambda d: [seated(d, CX - 210, 960, 1.4, 1, female=True), seated(d, CX + 210, 960, 1.4, -1), priest(d, CX + 520, 960, 1.1)]), (10, 4, 4))
        embers(cv, t, 0.6, 960)
        comp(cv, mk(lambda d: d.rectangle([0, 960, W, H], fill=255)), (12, 6, 6))
        T(cv, "STILL RECITED", 140, t, cut + 0.2, 100, CREAM); T(cv, "TODAY", 260, t, cut + 0.5, 110, GOLD)
        if tt < 0.12: cv += 255 * 0.5 * (1 - tt / 0.12)
        z = lerp(1.08, 1.0, ease(tt / (dur - cut)))
    return cv, z, CX, 560, 0, 0

def s13(t, dur):  # not the priest, not the parents: FIRE
    cv = sky((10, 6, 6), (30, 12, 8))
    a1, a2, a3 = bt(13, 0.52), bt(13, 0.72), bt(13, 0.9)
    if t < a3:
        comp(cv, mk(lambda d: priest(d, 560, 880, 1.7)), (60, 40, 30), 1 - 0.7 * P(t, a1 + 0.3, a1 + 0.7))
        comp(cv, mk(lambda d: [person(d, 1250, 880, 1.6, -1), person(d, 1420, 880, 1.55, -1, female=True)]), (60, 40, 30), 1 - 0.7 * P(t, a2 + 0.3, a2 + 0.7))
        T(cv, "ONE GUEST", 160, t, bt(13, 0.1), 90, GOLD, dur=a1 - bt(13, 0.1) - 0.2)
        T(cv, "NOT THE PRIEST", 160, t, a1, 80, CREAM, dur=a2 - a1 - 0.25, x=560)
        T(cv, "NOT THE PARENTS", 160, t, a2, 80, CREAM, dur=1.0, x=1330)
        comp(cv, mk(lambda d: d.rectangle([0, 880, W, H], fill=255)), (8, 4, 4))
        z = 1.0
    else:
        flame(cv, CX, 980, 2.0, t, 1.0, 8); embers(cv, t, 1.2)
        T(cv, "FIRE", 260, t, a3, 220, GOLD)
        if t < a3 + 0.12: cv += np.array((255, 140, 60), np.float32) * 0.6 * (1 - (t - a3) / 0.12)
        z = lerp(1.0, 1.08, P(t, a3, dur))
    return cv, z, CX, 600, 0, 0

def s14(t, dur):  # sparks to heaven (tilt up)
    cv = sky((4, 4, 16), (40, 14, 8)); stars(cv, t, 0.9)
    flame(cv, CX, 1060, 1.2, t, 1.0, 2)
    for k in range(40):
        ph = k * 0.37; u = (t * 0.25 + k / 40) % 1
        x = CX + math.sin(ph * 3 + t) * 200 * u; y = 900 - u * 1000
        blob(cv, x, y, 8, (255, 190, 90), (1 - u) * 0.9)
    T(cv, "AGNI", 160, t, 0.2, 140, GOLD)
    T(cv, "messenger of the gods", 270, t, bt(14, 0.2), 54, CREAM, kind="ital", pop=False)
    if t > bt(14, 0.72): blob(cv, CX, 120, 300, (255, 230, 170), 0.5 * P(t, bt(14, 0.72), bt(14, 0.95)))
    return cv, 1.12, CX, lerp(760, 380, ease(t / dur)), 0, 0

def s15(t, dur):  # top-down: seven diyas around fire
    cv = sky((20, 12, 8), (26, 16, 10))
    comp(cv, mk(lambda d: d.ellipse([CX - 440, CY - 360, CX + 440, CY + 360], outline=255, width=6)), (120, 70, 30), 0.6)
    flame(cv, CX, CY + 90, 0.5, t, 1.0, 5)
    for i in range(7):
        a = -math.pi / 2 + i * 2 * math.pi / 7; x, y = CX + math.cos(a) * 440, CY + math.sin(a) * 360
        comp(cv, mk(lambda d, x=x, y=y: diya(d, x, y + 20, 0.6)), (120, 70, 30))
        k = P(t, bt(15, 0.3) + i * 0.35, bt(15, 0.3) + i * 0.35 + 0.2)
        if k > 0: blob(cv, x, y, 40, (255, 200, 90), k); blob(cv, x, y, 120, (255, 140, 40), 0.3 * k)
    a = t * 0.9 - math.pi / 2
    for off, fem in ((0, False), (0.35, True)):
        x, y = CX + math.cos(a - off) * 300, CY + math.sin(a - off) * 250
        comp(cv, mk(lambda d, x=x, y=y: d.ellipse([x - 34, y - 34, x + 34, y + 34], fill=255)), (230, 60, 40) if fem else (240, 200, 120))
    T(cv, "SAPTAPADI", 90, t, bt(15, 0.75), 100, GOLD)
    return cv, lerp(1.0, 1.06, ease(t / dur)), CX, CY, 0, 0

VOWS1 = [("FOOD", wheat), ("STRENGTH", gada), ("WEALTH", coins), ("HAPPINESS", lotus)]
VOWS2 = [("CHILDREN", child), ("SEASONS OF LIFE", None), ("FRIENDSHIP", friends)]
def vow_shot(t, dur, i_line, vows, start_n, fracs, hold_last=False):
    cv = sky((24, 12, 8), (60, 24, 12)); embers(cv, t, 0.4)
    idx = max([j for j, f in enumerate(fracs) if t >= bt(i_line, f) - 0.15] + [0])
    nm, fn = vows[idx]; t0 = bt(i_line, fracs[idx]) - 0.15; tt = t - t0
    k = ease(tt / 0.2)
    blob(cv, CX, 520, 300, (255, 170, 80), 0.3 * k)
    if fn is None: comp(cv, mk(lambda d: seasons(d, CX, 520, 1.3, t * 1.5)), GOLD, k)
    else: comp(cv, mk(lambda d: fn(d, CX, 520, 1.3)), GOLD, k)
    T(cv, f"STEP {start_n + idx}", 130, t, t0, 60, CREAM, kind="bold", pop=False)
    T(cv, nm, 850, t, t0, 110, GOLD if not (hold_last and idx == len(vows) - 1) else PINK)
    if tt < 0.1: cv += 255 * 0.35 * (1 - tt / 0.1)
    return cv, lerp(1.0, 1.05, min(1, tt / 2)), CX, 520, 0, 0

def s16(t, dur): return vow_shot(t, dur, 16, VOWS1, 1, [0.0, 0.42, 0.62, 0.8])
def s17(t, dur): return vow_shot(t, dur, 17, VOWS2, 5, [0.0, 0.3, 0.75], hold_last=True)

def s18(t, dur):  # no signature, no ring -> sealed
    cv = sky((10, 6, 6), (50, 18, 10))
    a1, a2, a3 = bt(18, 0.0), bt(18, 0.25), bt(18, 0.5)
    if t < a3:
        for txt_, x, t0 in (("SIGNATURE", 620, a1), ("RING", 1300, a2)):
            if t >= t0:
                T(cv, txt_, 520, t, t0, 110, CREAM, x=x)
                xk = P(t, t0 + 0.4, t0 + 0.6)
                if xk > 0: comp(cv, mk(lambda d, x=x: d.line([x - 300, 560, x - 300 + 600 * xk, 480], fill=255, width=22)), BLOOD)
        T(cv, "NO", 360, t, a1, 70, BLOOD, x=620); T(cv, "NO", 360, t, a2, 70, BLOOD, x=1300)
        z = 1.0
    else:
        tt = t - a3
        flame(cv, CX, 960, 1.0, t, 1.0, 11)
        comp(cv, mk(lambda d: [person(d, CX - 280, 960, 1.8, 1, female=True), person(d, CX + 280, 960, 1.85, -1)]), (6, 2, 2))
        embers(cv, t, 0.8, 960)
        comp(cv, mk(lambda d: d.rectangle([0, 960, W, H], fill=255)), (8, 4, 4))
        T(cv, "SEALED", 180, t, bt(18, 0.8), 140, GOLD)
        if tt < 0.1: cv += 255 * 0.4 * (1 - tt / 0.1)
        z = lerp(1.0, 1.12, ease(tt / (dur - a3)))
    return cv, z, CX, 640, 0, 0

def s19(t, dur):  # cliffhanger: 8 ways, love marriage, kidnapping
    cv = sky((6, 4, 4), (34, 10, 6))
    a1, a2, a3 = bt(19, 0.32), bt(19, 0.55), bt(19, 0.86)
    flame(cv, CX, 1100, 1.1, t, 0.7, 1); embers(cv, t, 0.8)
    T(cv, "ONLY ONE WAY", 400, t, 0.2, 100, CREAM, dur=a1 - 0.5)
    if t >= a1:
        T(cv, "8", 380, t, a1, 360, GOLD, x=CX if t < a2 else 420)
        T(cv, "WAYS", 620, t, a1 + 0.2, 90, CREAM, x=CX if t < a2 else 420)
    if t >= a2: T(cv, "LOVE MARRIAGE", 330, t, a2, 90, PINK, x=1250)
    if t >= a3:
        T(cv, "KIDNAPPING", 520, t, a3, 110, BLOOD, x=1250)
        if t < a3 + 0.15: cv += np.array(BLOOD, np.float32) * 0.6 * (1 - (t - a3) / 0.15)
    tail = bt(19, 1.0) + 0.3
    if t > tail:
        k = P(t, tail, tail + 0.5); cv *= 1 - 0.9 * k
        T(cv, "PART 2", 500, t, tail + 0.4, 120, GOLD)
    sh = 10 * math.sin(t * 60) * max(0, 1 - (t - a3) / 0.4) if t > a3 else 0
    return cv, lerp(1.0, 1.05, ease(t / dur)), CX, CY, sh, 0

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19]
FILM = CineFilm(SHOTS, DUR, lead=0.6, tail=0.8, first_lead=0.5, last_tail=2.5, xf=0.6)

def music(path):
    """calm synth score: tanpura drone + soft pad, gentle chimes on reveals (no whooshes / booms)"""
    m = Mixer(FILM.total); S = FILM.starts; TT = FILM.total
    m.pad([0, 3, TT - 4, TT], [0, 0.05, 0.05, 0])
    m.tanpura(0.5, TT - 3, 0.06)
    m.add(m.chime(440, 3.0), S[0] + 0.3, 0.10)
    m.add(m.chime(330, 3.0), S[6] + 0.5, 0.12)
    m.add(m.chime(660, 3.0), S[9] + bt(9, 0.68), 0.10); m.add(m.chime(880, 3.0), S[10] + bt(10, 0.6), 0.08)
    m.add(m.chime(550, 3.0), S[12] + bt(12, 0.45), 0.10)
    m.add(m.boom(9, 3.0), S[13] + bt(13, 0.9), 0.15)
    for i in range(7): m.add(m.chime(440 * 2 ** (i / 7), 2.0), S[15] + bt(15, 0.3) + i * 0.35, 0.05)
    m.add(m.chime(330, 3.0), S[18] + bt(18, 0.8), 0.10)
    m.add(m.boom(12, 3.0), S[19] + bt(19, 0.86), 0.25)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")]
        ims = [FILM.render(x).resize((480, 270)) for x in ts]; cols = 4; rows = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (480 * cols, 270 * rows))
        for k, im in enumerate(ims): sh.paste(im, ((k % cols) * 480, (k // cols) * 270))
        sh.save(os.path.join(out, "part1_preview.png")); sys.exit()
    music(os.path.join(out, "part1_music.wav"))
    FILM.write_video(os.path.join(out, "part1_video.mp4"))
    final = os.path.join(out, "MARRIAGE_Part1_nosubs.mp4")
    FILM.mux(os.path.join(out, "part1_video.mp4"), os.path.join(out, "part1_music.wav"), AUD, final)
    FILM.srt(LINES, os.path.join(out, "MARRIAGE_Part1.srt"))
    print("done", final)
