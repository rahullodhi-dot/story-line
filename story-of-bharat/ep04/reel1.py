"""EP04 Reel 1 - "8 Ways to Marry in Ancient India". Native 1080x1920, full-screen, cinematic look."""
import json, math, os, random, sys
os.environ["SOB_W"], os.environ["SOB_H"] = "1080", "1920"
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from geo import Flat

AUD = os.path.join(HERE, "reel1_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "reel1_lines.json"), encoding="utf-8"))
OLD = json.load(open(os.path.join(HERE, "reel1_old_durations.json")))
LD = [0.2] + [0.3] * (len(DUR) - 1); OLDLD = [0.15] + [0.25] * (len(DUR) - 1)
def R(i, x):  # remap a beat time tuned for the old (faster) narration
    return LD[i] + (x - OLDLD[i]) * DUR[i] / OLD[i]
CX = W // 2
GOLD = (255, 196, 90); EMBER = (255, 120, 40); BLOOD = (200, 30, 24); CREAM = (250, 238, 214); DARK = (8, 6, 6)

_fc = {}
def HF(size, kind="black"):
    key = (size, kind)
    if key not in _fc:
        f = {"black": "seguibl.ttf", "bold": "segoeuib.ttf", "serif": "georgiab.ttf", "ital": "georgiai.ttf"}[kind]
        _fc[key] = ImageFont.truetype(FD + f, size)
    return _fc[key]

def T(cv, text, y, t, t0, size=120, col=CREAM, kind="black", x=None, dur=None, pop=True, alpha=1.0):
    """big text with pop-in + soft shadow"""
    if t < t0: return
    k = ease((t - t0) / 0.22)
    a = k if dur is None else k * (1 - ease((t - t0 - dur) / 0.25))
    a *= alpha
    if a <= 0.01: return
    s = int(size * ((1.3 - 0.3 * k) if pop else 1))
    lay = txt(text, HF(s, kind), (CX if x is None else x, y))
    comp(cv, lay, (0, 0, 0), 0.55 * a, dx=6, dy=8)
    comp(cv, lay, col, a)

def sky(top, bot, mid=None):
    cv = np.empty((H, W, 3), np.float32)
    if mid is None:
        cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY
    else:
        g = GY; a = np.clip(1 - g * 2, 0, 1); b = np.clip(g * 2 - 1, 0, 1); m = 1 - a - b
        cv[:] = np.array(top, np.float32) * a + np.array(mid, np.float32) * m + np.array(bot, np.float32) * b
    return cv

# ---------------------------------------------------------------- particles
_re = random.Random(7)
EMB = [(_re.uniform(0, W), _re.uniform(0.6, 1.6), _re.uniform(0, 10), _re.uniform(2, 6)) for _ in range(70)]
def embers(cv, t, k=1.0, y0=H, rise=260, col=EMBER):
    for x0, sp, ph, r in EMB:
        u = ((t * sp * 0.18 + ph / 10) % 1.0)
        y = y0 - u * (y0 + 100); x = x0 + math.sin(t * 1.3 + ph) * 40
        a = k * (1 - u) * (0.5 + 0.5 * math.sin(t * 6 + ph))
        blob(cv, x, y, r * 2, col, a * 0.9)

_rd = random.Random(3)
DUST = [(_rd.uniform(0, W), _rd.uniform(0, H), _rd.uniform(0.3, 1), _rd.uniform(0, 6)) for _ in range(60)]
def dust(cv, t, k=0.5, col=(255, 230, 190)):
    for x, y, d, ph in DUST:
        blob(cv, (x + t * 18 * d) % W, (y - t * 8 * d) % H, 6, col, k * (0.3 + 0.3 * math.sin(t + ph)))

# ---------------------------------------------------------------- fire
def flame(cv, cx, cy, s, t, k=1.0, seed=0):
    """procedural fire: blurred tongues in 3 heat layers + glow"""
    if k <= 0: return
    blob(cv, cx, cy - 90 * s, 380 * s, (255, 110, 30), 0.35 * k)
    rng = random.Random(seed)
    tongues = [(rng.uniform(-1, 1), rng.uniform(0.6, 1.0), rng.uniform(0, 6)) for _ in range(9)]
    for scale, col, a in ((1.0, (230, 70, 20), 0.9), (0.72, (255, 160, 40), 0.95), (0.42, (255, 240, 190), 1.0)):
        def f(d):
            for ox, hh, ph in tongues:
                fl = 0.75 + 0.25 * math.sin(t * 9 + ph) + 0.12 * math.sin(t * 17 + ph * 2)
                bx = cx + ox * 80 * s * scale; h = 330 * s * scale * hh * fl; w = 70 * s * scale
                sway = math.sin(t * 5 + ph) * 26 * s
                d.polygon([(bx - w, cy), (bx - w * 0.5, cy - h * 0.45), (bx + sway, cy - h), (bx + w * 0.5, cy - h * 0.45), (bx + w, cy)], fill=255)
            d.ellipse([cx - 110 * s * scale, cy - 60 * s * scale, cx + 110 * s * scale, cy + 30 * s * scale], fill=255)
        L = mk(f)
        if L is None: continue
        L.a = np.asarray(Image.fromarray(L.a).filter(ImageFilter.GaussianBlur(10 * s)))
        comp(cv, L, col, a * k)

def diya(d, cx, cy, s):
    d.chord([cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 40 * s], 0, 180, fill=255)
    d.polygon([(cx + 55 * s, cy - 5 * s), (cx + 95 * s, cy - 22 * s), (cx + 60 * s, cy + 10 * s)], fill=255)

def B(p, q): return [min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])]

# ---------------------------------------------------------------- silhouettes (origin = feet, facing +1 right / -1 left)
def person(d, x, y, s, face=1, female=False, arm=0.0, crown=False, fill=255):
    S = lambda a, b: (x + a * s * face, y + b * s)
    if female:
        d.polygon([S(-55, 0), S(60, 0), S(24, -150), S(-20, -150)], fill=fill)                     # saree skirt
        d.polygon([S(-24, -150), S(24, -150), S(20, -235), S(-20, -235)], fill=fill)
        d.ellipse(B(S(-19, -280), S(19, -238)), fill=fill)
        d.polygon([S(-22, -272), S(-60, -150), S(-50, -60), S(-26, -150)], fill=fill)               # pallu
    else:
        d.polygon([S(-30, 0), S(-8, 0), S(-4, -120), S(4, -120), S(10, 0), S(32, 0), S(24, -140), S(-24, -140)], fill=fill)
        d.polygon([S(-28, -140), S(28, -140), S(24, -240), S(-24, -240)], fill=fill)
        d.ellipse(B(S(-20, -288), S(20, -244)), fill=fill)
        d.ellipse(B(S(-24, -300), S(24, -266)), fill=fill)                                          # turban
        if crown: d.polygon([S(-22, -296), S(22, -296), S(14, -330), S(0, -318), S(-14, -330)], fill=fill)
    ax = 60 + arm * 40; ay = -150 - arm * 70
    d.line([S(14, -228), S(ax, ay)], fill=fill, width=int(16 * s))

def priest(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse(B(S(-90, -40), S(90, 10)), fill=fill)
    d.polygon([S(-60, -20), S(60, -20), S(35, -170), S(-35, -170)], fill=fill)
    d.ellipse(B(S(-24, -222), S(24, -172)), fill=fill)
    d.polygon([S(-6, -222), S(6, -222), S(0, -246)], fill=fill)                                        # shikha

def bovine(d, x, y, s, face=1, bull=False, fill=255):
    S = lambda a, b: (x + a * s * face, y + b * s)
    d.ellipse(B(S(-140, -190), S(120, -80)), fill=fill)
    for lx in (-110, -70, 70, 100): d.rectangle(B(S(lx - 12, -110), S(lx + 12, 0)), fill=fill)
    d.polygon([S(100, -180), S(150, -200), S(200, -150), S(190, -110), S(110, -120)], fill=fill)
    d.line([S(150, -200), S(140, -250 if bull else -230), S(120, -262 if bull else -238)], fill=fill, width=int(9 * s))
    d.line([S(-140, -160), S(-170, -60)], fill=fill, width=int(8 * s))
    if bull: d.ellipse(B(S(40, -235), S(110, -160)), fill=fill)                                     # hump

def horse(d, x, y, s, ph, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse(B(S(-160, -260), S(130, -140)), fill=fill)
    d.polygon([S(60, -250), S(130, -360), S(160, -380), S(190, -360), S(130, -230)], fill=fill)            # neck
    d.polygon([S(140, -385), S(175, -395), S(260, -330), S(250, -305), S(215, -315), S(150, -340)], fill=fill)  # head
    d.polygon([S(150, -385), S(158, -420), S(172, -390)], fill=fill)                                          # ear
    d.polygon([S(70, -260), S(120, -370), S(100, -300), S(60, -230)], fill=fill)                              # mane
    d.polygon([S(-150, -240), S(-240, -200), S(-270, -120), S(-220, -170), S(-150, -200)], fill=fill)       # tail
    for k, lx in enumerate((-130, -95, 80, 110)):
        sw = math.sin(ph + k * 1.6) * 55; kn = math.sin(ph + k * 1.6 + 1) * 35
        d.line([S(lx, -170), S(lx + kn, -85), S(lx + sw, 0)], fill=fill, width=int(22 * s), joint="curve")

def chariot(d, x, y, s, ph, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    r = 110 * s; cx, cy = S(0, -110)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=fill, width=int(16 * s))
    for k in range(8):
        a = ph * 2 + k * math.pi / 4
        d.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)], fill=fill, width=int(7 * s))
    d.polygon([S(-150, -170), S(140, -170), S(120, -300), S(-120, -270)], fill=fill)
    d.line([S(130, -190), S(330, -230)], fill=fill, width=int(12 * s))
    person(d, x - 10 * s, y - 280 * s, s * 0.8, 1, crown=True, arm=1.0, fill=fill)
    person(d, x - 70 * s, y - 280 * s, s * 0.75, 1, female=True, fill=fill)
    horse(d, x + 480 * s, y, s, ph, fill=fill)

def coin(d, x, y, r, sq=0.35, fill=255):
    d.ellipse([x - r, y - r * sq, x + r, y + r * sq], fill=fill)

# ---------------------------------------------------------------- india map (vertical frame)
FL = Flat(80.0, 18.0, 34)
_land = FL.land(0)
LAND = np.zeros((H, W), np.float32)
if _land is not None:
    LAND[_land.y:_land.y + _land.a.shape[0], _land.x:_land.x + _land.a.shape[1]] = _land.a / 255
_E = Image.fromarray((LAND * 255).astype(np.uint8))
EDGE = np.asarray(_E.filter(ImageFilter.MaxFilter(7)), np.float32) / 255 - LAND
GLOWE = np.asarray(Image.fromarray((np.clip(EDGE, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
_SEA = sky((10, 22, 30), (16, 34, 44))
_LANDC = np.full((H, W, 3), (214, 176, 120), np.float32) * (0.9 + 0.1 * (PAPER[..., :1] / 255))
MAPBG = _SEA * (1 - LAND[..., None]) + _LANDC * LAND[..., None]

# ---------------------------------------------------------------- shots (each returns cv, zoom, fx, fy, shx, shy)
def s0(t, dur):  # hook: fire + 8 WAYS + KIDNAPPING
    cv = sky((6, 4, 4), (40, 10, 6))
    flame(cv, CX, 1250, 1.6, t, 1.0, 1)
    embers(cv, t, 1.0)
    kk = R(0, 3.6)
    T(cv, "8", 560, t, 0.15, 460, GOLD, dur=kk - 0.6)
    T(cv, "WAYS TO MARRY", 860, t, 0.6, 96, CREAM, dur=kk - 1.05)
    if t >= kk - 0.5:
        T(cv, "ONE OF THEM WAS", 700, t, kk - 0.5, 72, CREAM, kind="bold")
    if t >= kk:
        cv *= 1 - 0.35 * ease((t - kk) / 0.3)
        T(cv, "KIDNAPPING", 860, t, kk, 136, BLOOD)
        if t < kk + 0.15: cv += np.array(BLOOD, np.float32) * 0.5 * (1 - (t - kk) / 0.15)
    sh = 14 * math.sin(t * 70) * max(0, 1 - (t - kk) / 0.4) if t > kk else 0
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), CX, 1000, sh, 0

def s1(t, dur):  # map of India + the 1..8 ladder
    cv = MAPBG.copy()
    comp_a(cv, np.clip(GLOWE * (1.6 + 0.4 * math.sin(t * 3)), 0, 1), 0, 0, (255, 140, 50))
    comp_a(cv, np.clip(EDGE, 0, 1) * 0.9, 0, 0, (60, 30, 14))
    dust(cv, t, 0.4)
    T(cv, "ANCIENT INDIA", 230, t, 0.1, 84, CREAM)
    for i in range(8):
        y = 430 + i * 112; k = P(t, 0.5 + i * 0.22, 0.75 + i * 0.22)
        col = lerpc(GOLD, BLOOD, i / 7)
        if k > 0:
            comp(cv, mk(lambda d, y=y: d.ellipse([70, y - 44, 158, y + 44], fill=255)), col, k)
            comp(cv, txt(str(i + 1), HF(56), (114, y)), DARK, k)
    T(cv, "MOST RESPECTED", 430, t, 0.7, 44, (110, 50, 10), kind="bold", x=410, pop=False)
    T(cv, "MOST FORBIDDEN", 1214, t, 2.3, 44, BLOOD, kind="bold", x=410, pop=False)
    return cv, lerp(1.0, 1.1, ease(t / dur)), CX, 900, 0, 0

def number_head(cv, t, n, name, col=GOLD):
    T(cv, n, 300, t, 0.05, 220, col)
    T(cv, name, 470, t, 0.3, 92, CREAM)

def s2(t, dur):  # 1 Brahma: father gives daughter, sacred fire, dawn
    cv = sky((40, 30, 60), (250, 170, 90), (200, 110, 90))
    blob(cv, CX, 1000, 380, (255, 220, 150), 0.7)
    px = -30 * ease(t / dur)
    comp(cv, mk(lambda d: d.rectangle([0, 1300, W, H], fill=255)), (24, 14, 12))
    flame(cv, CX, 1300, 0.6, t, 1.0, 4)
    comp(cv, mk(lambda d: [person(d, 230 + px, 1300, 1.4, 1, arm=0.6), person(d, 380 + px, 1300, 1.3, 1, female=True)]), (14, 8, 8))
    comp(cv, mk(lambda d: person(d, 860 - px, 1300, 1.45, -1, crown=False, arm=0.3)), (14, 8, 8))
    embers(cv, t, 0.5, 1300)
    number_head(cv, t, "1", "BRAHMA")
    T(cv, "the father's gift", 570, t, 0.8, 52, CREAM, kind="ital", pop=False)
    return cv, lerp(1.04, 1.0, ease(t / dur)), CX, 1000, 0, 0

def s3(t, dur):  # 2, 3, 4 quick cards
    seg = dur / 3; i = min(2, int(t / seg)); tt = t - i * seg
    if i == 0:   # Daiva: priest at yajna
        cv = sky((10, 8, 20), (90, 40, 20))
        flame(cv, CX + 80, 1250, 1.0, t, 1.0, 9); embers(cv, t, 0.8, 1250)
        comp(cv, mk(lambda d: priest(d, 330, 1290, 1.6)), (10, 6, 6))
        number_head(cv, tt, "2", "DAIVA"); T(cv, "given to a priest", 570, tt, 0.4, 50, CREAM, kind="ital", pop=False)
    elif i == 1:  # Arsha: cow + bull
        cv = sky((60, 90, 120), (240, 200, 140))
        comp(cv, mk(lambda d: d.rectangle([0, 1250, W, H], fill=255)), (60, 44, 30))
        comp(cv, mk(lambda d: [bovine(d, 300 + tt * 20, 1260, 1.2, 1), bovine(d, 760 - tt * 20, 1260, 1.3, -1, bull=True)]), (24, 16, 12))
        dust(cv, t, 0.5)
        number_head(cv, tt, "3", "ARSHA"); T(cv, "a cow and a bull", 570, tt, 0.4, 50, (40, 24, 16), kind="ital", pop=False)
    else:         # Prajapatya: walk together
        cv = sky((250, 200, 140), (120, 60, 40))
        blob(cv, CX, 900, 520, (255, 240, 200), 0.5)
        w = tt * 50
        comp(cv, mk(lambda d: [person(d, 360 + w, 1320, 1.3, 1), person(d, 520 + w, 1320, 1.25, 1, female=True)]), (30, 14, 10))
        comp(cv, mk(lambda d: d.rectangle([0, 1320, W, H], fill=255)), (40, 20, 14))
        number_head(cv, tt, "4", "PRAJAPATYA", (120, 30, 20))
        T(cv, "\"Follow dharma together\"", 1000, tt, 0.5, 54, CREAM, kind="ital", pop=False)
    if tt < 0.12: cv += 255 * 0.6 * (1 - tt / 0.12)
    return cv, lerp(1.0, 1.06, tt / seg), CX, 1000, 0, 0

_rc = random.Random(4)
COINS = [(_rc.uniform(120, W - 120), _rc.uniform(0, 1.2), _rc.uniform(26, 46)) for _ in range(40)]
def s4(t, dur):  # 5 Asura: money for bride
    cv = sky((20, 14, 10), (60, 40, 20))
    blob(cv, CX, 1100, 500, (255, 190, 80), 0.25)
    pile = min(1, t / dur)
    comp(cv, mk(lambda d: d.pieslice([CX - 380, 1250 - 200 * pile, CX + 380, 1250 + 200 * pile], 180, 360, fill=255)), (200, 150, 50))
    for x, d0, r in COINS:
        y = -100 + (t - d0) * 1300
        if -60 < y < 1250 - 180 * pile:
            comp(cv, mk(lambda d, x=x, y=y, r=r: coin(d, x, y, r, 0.35 + 0.3 * abs(math.sin(y / 60)))), GOLD, 1)
    comp(cv, mk(lambda d: person(d, 820, 1250, 1.3, -1, female=True)), (14, 8, 8))
    number_head(cv, t, "5", "ASURA")
    T(cv, "a bride for money", 570, t, 0.4, 50, CREAM, kind="ital", pop=False)
    xk = R(4, 3.0)
    if t > xk:
        k = ease((t - xk) / 0.2); s = 1.4 - 0.4 * k
        comp(cv, mk(lambda d: [d.line([CX - 260 * s, 1000 - 260 * s, CX + 260 * s, 1000 + 260 * s], fill=255, width=60),
                               d.line([CX + 260 * s, 1000 - 260 * s, CX - 260 * s, 1000 + 260 * s], fill=255, width=60)]), BLOOD, 0.9 * k)
    return cv, 1.0 + 0.04 * ease(t / dur), CX, 1000, 0, 0

_rf = random.Random(9)
FLIES = [(_rf.uniform(0, W), _rf.uniform(600, 1500), _rf.uniform(0, 6)) for _ in range(40)]
def s5(t, dur):  # 6 Gandharva: love marriage, moonlit forest
    cv = sky((10, 16, 40), (50, 30, 70))
    blob(cv, 780, 720, 120, (255, 250, 230), 0.95); blob(cv, 780, 720, 380, (180, 180, 255), 0.3)
    for j, (yb, col, sp) in enumerate(((1100, (30, 30, 60), 10), (1250, (18, 16, 36), 25))):
        rng = random.Random(j)
        comp(cv, mk(lambda d, rng=rng, yb=yb, j=j: [d.ellipse([x - 150, yb - 260 - rng.uniform(0, 150), x + 150, yb + 60], fill=255)
                                               for x in [rng.uniform(-100, W + 100) for _ in range(9)]] + [d.rectangle([0, yb, W, H], fill=255)]), col, 1, dx=-t * sp)
    g = ease(t / (dur * 0.7))
    comp(cv, mk(lambda d: [person(d, 340 + 90 * g, 1330, 1.45, 1, arm=0.4 + 0.3 * g), person(d, 760 - 90 * g, 1330, 1.4, -1, female=True, arm=0.4 + 0.3 * g)]), (4, 4, 10))
    for x, y, ph in FLIES:
        blob(cv, x + math.sin(t + ph) * 30, y + math.cos(t * 0.7 + ph) * 30, 8, (220, 255, 140), 0.5 + 0.5 * math.sin(t * 4 + ph))
    number_head(cv, t, "6", "GANDHARVA", (255, 150, 190))
    if t > R(5, 3.2): T(cv, "A LOVE MARRIAGE", 1000, t, R(5, 3.2), 84, (255, 150, 190))
    return cv, lerp(1.0, 1.1, ease(t / dur)), CX, 1150, 0, 0

def s6(t, dur):  # 7 Rakshasa: chariot carries bride away
    cv = sky((40, 6, 6), (200, 70, 30))
    blob(cv, 300, 900, 260, (255, 200, 120), 0.5)
    comp(cv, mk(lambda d: d.rectangle([0, 1300, W, H], fill=255)), (30, 10, 8))
    x = -420 + ease(t / dur) * 760
    for k in range(10):
        blob(cv, x - 200 - k * 70, 1280 - k * 6, 60 + k * 14, (150, 90, 60), 0.25 * (1 - k / 10))
    comp(cv, mk(lambda d: chariot(d, x, 1300, 0.62, t * 9)), (8, 4, 4))
    number_head(cv, t, "7", "RAKSHASA", BLOOD)
    T(cv, "taken by force", 570, t, 0.4, 50, CREAM, kind="ital", pop=False)
    sh = math.sin(t * 50) * 6
    return cv, 1.03, CX, 1000, sh, math.cos(t * 43) * 4

def s7(t, dur):  # Krishna + Rukmini's letter
    cv = sky((30, 20, 40), (90, 50, 50))
    dust(cv, t, 0.5)
    k = P(t, 0.2, 1.4)
    top, bot = 380, 380 + 820 * k
    comp(cv, mk(lambda d: d.rectangle([150, top, W - 150, bot], fill=255)), (40, 20, 10), 0.4, dx=12, dy=14)
    comp_rgb(cv, PAPER[:int(bot - top) + 1, 150:W - 150] if bot - top > 1 else PAPER[:2, 150:W - 150],
             np.ones((max(int(bot - top) + 1, 2), W - 300), np.float32), 150, top)
    for i in range(8):
        y = top + 120 + i * 85
        if y < bot - 40:
            p = P(t, 1.0 + i * 0.22, 1.5 + i * 0.22)
            pts = [(240 + j, y + 6 * math.sin(j / 23 + i)) for j in range(0, 600 - (i % 3) * 80, 20)]
            comp(cv, mk(lambda d, pts=pts, p=p: ppoly(d, pts, p, 6)), INK, 0.85)
    for yy in (top, bot):
        comp(cv, mk(lambda d, yy=yy: d.rounded_rectangle([120, yy - 26, W - 120, yy + 26], radius=26, fill=255)), (120, 70, 30))
    T(cv, "RUKMINI'S LETTER", 250, t, 0.3, 84, GOLD)
    T(cv, "\"Come and take me.\"", 1000, t, R(7, 2.8), 64, RED, kind="ital", pop=False)
    return cv, lerp(1.0, 1.05, ease(t / dur)), CX, 800, 0, 0

def s8(t, dur):  # 8 Paishacha: darkness, the flame dies
    cv = np.zeros((H, W, 3), np.float32) + 4
    die = 1 - ease((t - (dur - 1.4)) / 0.8)
    comp(cv, mk(lambda d: diya(d, CX, 1180, 1.6)), (90, 50, 30))
    flame(cv, CX, 1130, 0.28, t, die * (0.85 + 0.15 * math.sin(t * 13)), 12)
    number_head(cv, t, "8", "PAISHACHA", BLOOD)
    T(cv, "FORBIDDEN", 820, t, 1.5, 110, BLOOD)
    return cv, lerp(1.0, 1.12, ease(t / dur)), CX, 1100, 0, 0

def s9(t, dur):  # CTA: full ladder
    cv = sky((20, 10, 8), (60, 20, 12))
    embers(cv, t, 0.6)
    names = ["BRAHMA", "DAIVA", "ARSHA", "PRAJAPATYA", "ASURA", "GANDHARVA", "RAKSHASA", "PAISHACHA"]
    for i, nm in enumerate(names):
        y = 330 + i * 110; k = P(t, 0.1 + i * 0.12, 0.35 + i * 0.12); col = lerpc(GOLD, BLOOD, i / 7)
        comp(cv, mk(lambda d, y=y: d.rounded_rectangle([140, y - 46, W - 140, y + 46], radius=46, outline=255, width=4)), col, k * 0.9)
        comp(cv, txt(f"{i + 1}   {nm}", HF(58, "bold"), (CX, y)), CREAM, k)
    T(cv, "Which one did your", 1260, t, 1.6, 64, CREAM, kind="bold", pop=False)
    T(cv, "GRANDPARENTS have?", 1340, t, 1.9, 74, GOLD)
    fo = P(t, dur - 0.6, dur)
    if fo > 0: cv *= 1 - fo
    return cv, 1.0, CX, 960, 0, 0

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]

# ---------------------------------------------------------------- film with grade (vignette + grain)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1))[..., None]
GRAIN = [np.random.default_rng(i).normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32) for i in range(6)]

class Reel(Film):
    def render(self, T_):
        img = super().render(T_)
        a = np.asarray(img, np.float32) * VIG
        g = GRAIN[int(T_ * FPS) % 6]; a += np.repeat(np.repeat(g, 2, 0), 2, 1)
        a = a * np.array([1.03, 1.0, 0.94], np.float32)  # warm grade
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

FILM = Reel(SHOTS, DUR, lead=0.3, tail=0.4, first_lead=0.2, last_tail=1.0, xf=0.35)

def whoosh(m, t0, gain=0.25, d=0.6):
    n = m.lpn(d, 2500, int(t0 * 100), hp=300); T_ = m.tt(d)
    m.add(n * np.sin(np.pi * np.clip(T_ / d, 0, 1)) ** 2, t0 - d * 0.5, gain)

def music(path):
    """calm score: tanpura + soft pad, chimes on reveals, two soft booms (hook, rakshasa)"""
    m = Mixer(FILM.total); S = FILM.starts; D = FILM.durs; TT = FILM.total
    m.pad([0, 1.5, TT - 2, TT], [0, 0.05, 0.05, 0])
    m.tanpura(0.2, TT - 1.5, 0.07)
    m.add(m.boom(2, 3.0), S[0] + R(0, 3.6), 0.3)
    for i in range(1, len(S)): m.add(m.chime(440 * 2 ** (i / 10), 2.5), S[i] + 0.3, 0.07)
    m.add(m.chime(880, 3.0), S[5] + R(5, 3.2), 0.08)
    m.add(m.boom(40, 2.0), S[6] + 0.4, 0.18)
    m.write(path)

def sheet(times, path):
    ims = [FILM.render(t).resize((270, 480)) for t in times]
    sh = Image.new("RGB", (270 * len(ims), 480))
    for k, im in enumerate(ims): sh.paste(im, (270 * k, 0))
    sh.save(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        sheet([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "reel1_preview.png")); sys.exit()
    music(os.path.join(out, "reel1_music.wav"))
    FILM.write_video(os.path.join(out, "reel1_video.mp4"))
    final = os.path.join(out, "REEL1_8_Ways_To_Marry_nosubs.mp4")
    FILM.mux(os.path.join(out, "reel1_video.mp4"), os.path.join(out, "reel1_music.wav"), AUD, final)
    FILM.srt(LINES, os.path.join(out, "REEL1_8_Ways_To_Marry.srt"))
    print("done", final)
