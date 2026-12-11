"""The Spice Saga - Part 3: Cardamom."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageChops, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card
from fx import punch, flash
from plate import Plate
from spice_art import pile, sfx_coin
from spice_art2 import cardamom, steam, sfx_shehnai, sfx_dholak, sfx_triumph, TURM
from spice_art3 import *  # noqa

AUD = os.path.join(HERE, "part3_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part3_lines.json"), encoding="utf-8"))
LEAD = [0.3] + [0.4] * (len(DUR) - 1); TAIL = 0.45
SD = [round(a + l + TAIL, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
def PE(cv, text, xy, t, t0, size=90, col=PALE, dur=None, kind="serif_b"): punch(cv, text, xy, t, t0, size, col, kind=kind, dur=dur)
F = lambda s: font(s); FI = lambda s: font(s, "serif_i")
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420"}
CH = (9.75, 77.15); GUA = (15.47, -90.37)
T5 = Plate(dict(TER, duration=SD[5], camera=[{"t": 0, "lon": 76.6, "lat": 9.4, "dist": 0.8, "tilt": 50, "head": -30}, {"t": SD[5], "lon": 77.0, "lat": 10.2, "dist": 0.65, "tilt": 54, "head": -15}],
    labels=[{"id": "wg", "lat": 10.3, "lon": 77.0}, {"id": "tn", "lat": 10.6, "lon": 78.3}]), os.path.join(PL, "t_ghats3"))
T6 = Plate(dict(TER, duration=SD[6], camera=[{"t": 0, "lon": 77.1, "lat": 9.3, "dist": 0.45, "tilt": 55, "head": 30}, {"t": SD[6], "lon": 77.15, "lat": 9.55, "dist": 0.38, "tilt": 58, "head": 55}],
    markers=[{"lat": CH[0], "lon": CH[1], "t0": 0.3, "size": 0.03, "beam": 0.06, "color": "#9fe070"}], labels=[{"id": "ch", "lat": CH[0], "lon": CH[1]}]), os.path.join(PL, "t_cardhills"))
G9 = Plate({"fps": 24, "duration": SD[9], "clouds": 0.4,
    "camera": [{"t": 0, "lat": 15, "lon": 65, "dist": 4.3}, {"t": SD[9], "lat": 22, "lon": 45, "dist": 4.0}],
    "arcs": [{"path": [[9.9, 76.3], [15, 62], [23.6, 58.5], [24.5, 46.7], [33.5, 36.3]], "t0": 0.3, "t1": SD[9] - 0.8, "height": 0.03, "color": "#ffd070"}],
    "markers": [{"lat": 24.5, "lon": 46.7, "t0": SD[9] * 0.6, "size": 0.07}], "labels": [{"id": "ar", "lat": 24, "lon": 46}]}, os.path.join(PL, "g_arab"))
G10 = Plate({"fps": 24, "duration": SD[10], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 40, "lon": 30, "dist": 4.3}, {"t": SD[10], "lat": 52, "lon": 22, "dist": 4.0}],
    "arcs": [{"path": [[41.0, 28.98], [46.5, 30.7], [50.45, 30.52], [58.5, 31.3], [59.3, 18.1]], "t0": 0.8, "t1": SD[10] - 1.0, "height": 0.03, "color": "#9fd0ff"}],
    "markers": [{"lat": 41.0, "lon": 28.98, "t0": 0.4, "size": 0.07}, {"lat": 59.3, "lon": 18.1, "t0": SD[10] - 1.1, "size": 0.07}],
    "labels": [{"id": "con", "lat": 41.0, "lon": 28.98}, {"id": "sca", "lat": 60.5, "lon": 15}]}, os.path.join(PL, "g_vikings"))
G15 = Plate({"fps": 24, "duration": SD[15], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 12, "lon": 77, "dist": 4.2}, {"t": SD[15] * 0.6, "lat": 15, "lon": -60, "dist": 4.6}, {"t": SD[15], "lat": 15.5, "lon": -90, "dist": 3.3}],
    "markers": [{"lat": GUA[0], "lon": GUA[1], "t0": SD[15] * 0.6, "size": 0.09, "color": "#9fe070"}], "labels": [{"id": "gua", "lat": GUA[0], "lon": GUA[1]}]}, os.path.join(PL, "g_guatemala"))
G17 = Plate({"fps": 24, "duration": SD[17], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 20, "lon": -60, "dist": 5.4}, {"t": SD[17], "lat": 25, "lon": 10, "dist": 5.4}],
    "arcs": [{"path": [[15.47, -90.37], [15, -60], [30, -30], [36, -5], [32, 20], [25, 45]], "t0": 0.6, "t1": SD[17] - 1.0, "height": 0.05, "color": "#9fe070"}],
    "markers": [{"lat": 25, "lon": 45, "t0": SD[17] - 1.1, "size": 0.08}], "labels": [{"id": "gua", "lat": GUA[0], "lon": GUA[1]}, {"id": "me", "lat": 25, "lon": 45}]}, os.path.join(PL, "g_shipme"))

def lbl(cv, pl, t, lid, text, k, dy=-70, fg=INK, size=36):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, F(size), p[0], p[1] + dy, k, fg=fg)
def sky(top, bot):
    cv = np.empty((H, W, 3), np.float32); cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY; return cv
def _outline(d, x, y, s, a):
    im = Image.new("L", (W, H), 0); cardamom(ImageDraw.Draw(im), x, y, s, a)
    e = ImageChops.subtract(im, im.filter(ImageFilter.MinFilter(5))); d.bitmap((0, 0), e, fill=255)
    for j in (-0.5, 0, 0.5):
        c, sn = math.cos(a), math.sin(a); d.line([(x + (-55 * c - j * 18 * sn) * s, y + (-55 * sn + j * 18 * c) * s), (x + (55 * c - j * 18 * sn) * s, y + (55 * sn + j * 18 * c) * s)], fill=255, width=2)
def pods(cv, cx, cy, n, s, seed, k=1.0):
    rng = random.Random(seed)
    for i in range(n):
        x, y, a = cx + rng.uniform(-260, 260), cy + rng.uniform(-90, 90), rng.uniform(0, 3.1)
        comp(cv, mk(lambda d, x=x, y=y, a=a: cardamom(d, x, y, s, a)), lerpc(POD, (90, 130, 55), rng.random()), k)
        comp(cv, mk(lambda d, x=x, y=y, a=a: _outline(d, x, y, s, a)), (40, 60, 24), 0.8 * k)

def s0(t, dur):
    cv = sky((150, 170, 165), (60, 80, 70)); forest(cv, t)
    PE(cv, "THE MISTY FORESTS", (960, 120), t, 0.4, 90, (240, 245, 235)); PE(cv, "of South India", (960, 220), t, 1.2, 56, (230, 240, 230), kind="serif_i")
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 560, 0, 0
def s1(t, dur):
    seg = dur / 3; i = min(2, int(t / seg)); u = t - i * seg
    bgs = [((40, 60, 90), (14, 20, 30)), ((200, 140, 80), (90, 50, 30)), ((90, 50, 30), (30, 16, 10))]
    cv = sky(*bgs[i])
    if i == 0:
        comp(cv, mk(lambda d: d.rectangle([0, 760, W, H], fill=255)), (20, 30, 44)); comp(cv, mk(lambda d: longship(d, 960, 780, 1.6)), (12, 12, 14))
    if i == 1: comp(cv, mk(lambda d: dallah(d, 960, 820, 2.0)), (200, 160, 70)); steam(cv, 1330, 360, t, 0.8)
    if i == 2: comp(cv, mk(lambda d: cup(d, 960, 800, 2.2)), (240, 230, 215)); comp(cv, mk(lambda d: d.ellipse([960 - 165, 800 - 320, 960 + 165, 800 - 270], fill=255)), CHAI); steam(cv, 960, 420, t)
    PE(cv, ["VIKINGS", "ARABS", "INDIANS"][i], (960, 150), t, i * seg, 110, PALE)
    flash(cv, t, i * seg, 0.08)
    return cv, lerp(1.0, 1.07, u / seg), 960, 560, 0, 0
def s2(t, dur):
    cv = sky((30, 40, 26), (10, 14, 8)); pods(cv, 960, 760, 40, 1.4, 3)
    PE(cv, "THE BIGGEST GROWER TODAY…", (960, 220), t, 0.3, 74, PALE)
    PE(cv, "ISN'T INDIA", (960, 380), t, dur * 0.55, 140, (255, 120, 90))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0
def s3(t, dur):
    cv = PAPER.copy(); pods(cv, 400, 860, 22, 1.2, 4); pods(cv, 1560, 880, 18, 1.1, 5)
    comp(cv, txt("THE SPICE SAGA", F(120), (980, 380)), INK, 1, (P(t, 0.2, 1.0), "lr"))
    comp(cv, txt("Part 3", FI(54), (980, 500)), INK, P(t, 0.6, 1.0)); PE(cv, "CARDAMOM", (980, 610), t, 1.2, 120, (70, 110, 40))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s4(t, dur):
    cv = sky((50, 30, 40), (16, 10, 14))
    comp(cv, mk(lambda d: crown(d, 560, 460, 1.4)), (220, 180, 70)); comp(cv, mk(lambda d: pile(d, 560, 720, 120, 12, 2, 300)), (46, 34, 28))
    comp(cv, mk(lambda d: crown(d, 1360, 460, 1.2)), (230, 200, 120), P(t, 1.6, 2.2)); pods(cv, 1360, 680, 9, 1.0, 7, P(t, 1.6, 2.2))
    comp(cv, txt("KING", F(70), (560, 880)), (230, 190, 90)); comp(cv, txt("black pepper", FI(40), (560, 950)), PALE)
    comp(cv, txt("QUEEN", F(70), (1360, 880)), (200, 230, 150), P(t, 1.8, 2.3)); comp(cv, txt("cardamom", FI(40), (1360, 950)), PALE, P(t, 1.9, 2.4))
    return cv, 1.0, 960, 540, 0, 0
def s5(t, dur):
    cv = T5.frame(t); lbl(cv, T5, t, "wg", "Western Ghats", P(t, 0.4, 0.9)); lbl(cv, T5, t, "tn", "Tamil Nadu", P(t, 1.2, 1.6))
    PE(cv, "IN THE SHADE OF THE FOREST", (960, 120), t, dur * 0.3, 70, (220, 240, 210))
    return cv, 1.0, 960, 540, 0, 0
def s6(t, dur):
    cv = T6.frame(t); lbl(cv, T6, t, "ch", "Cardamom Hills", P(t, 0.4, 0.9), fg=(60, 110, 40), dy=-90, size=42)
    PE(cv, "THE CARDAMOM HILLS", (960, 120), t, 1.4, 90, (200, 240, 170))
    return cv, 1.0, 960, 540, 0, 0
def s7(t, dur):
    cv = sky((40, 50, 30), (14, 18, 10)); k = P(t, 1.0, 2.2)
    comp(cv, mk(lambda d: pod_open(d, 960, 560, 2.4, 1, "seeds")), SEED, P(t, 1.0, 1.6))
    comp(cv, mk(lambda d: pod_open(d, 960, 560, 2.4, k, "shell")), POD)
    for j in range(5):
        u = (t * 0.35 + j / 5) % 1.0; blob(cv, 900 + j * 30 + math.sin(u * 7 + j) * 60, 420 - u * 260, 40 + u * 50, (200, 240, 180), 0.25 * (1 - u) * P(t, 2.0, 3.0))
    label_box(cv, "tiny black seeds", F(42), 960, 900, P(t, 2.0, 2.6))
    return cv, lerp(1.0, 1.1, lin(t, 0, dur)), 960, 560, 0, 0
def s8(t, dur):
    cv = PAPER.copy(); comp(cv, mk(lambda d: amphora(d, 500, 760, 1.5)), (176, 96, 56))
    PE(cv, "ΚΑΡΔΑΜΩΜΟΝ", (1250, 400), t, 0.4, 90, INK); comp(cv, txt("kardamomon", FI(54), (1250, 520)), INK, P(t, 1.2, 1.7))
    comp(cv, txt("a luxury from the distant East", FI(38), (1250, 620)), RED, P(t, 2.2, 2.7))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s9(t, dur):
    cv = G9.frame(t); lbl(cv, G9, t, "ar", "Arabia", P(t, dur * 0.6, dur * 0.6 + 0.4))
    k = P(t, dur * 0.55, dur * 0.55 + 0.5)
    card(cv, (1400, 600, 1820, 1000), k); comp(cv, mk(lambda d: dallah(d, 1610, 960, 1.0)), (190, 150, 60), k)
    comp(cv, txt("Arabic coffee", FI(34), (1610, 640)), INK, k)
    return cv, 1.0, 960, 540, 0, 0
def s10(t, dur):
    cv = G10.frame(t); lbl(cv, G10, t, "con", "Constantinople", P(t, 0.5, 1.0)); lbl(cv, G10, t, "sca", "Scandinavia", P(t, dur - 1.2, dur - 0.8))
    label_box(cv, "according to popular history", FI(32), 960, 1000, P(t, 0.4, 0.9))
    PE(cv, "~1,000 YEARS AGO", (960, 120), t, 1.0, 80, (200, 225, 255))
    return cv, 1.0, 960, 540, 0, 0
def s11(t, dur):
    cv = sky((150, 100, 60), (60, 34, 18)); comp(cv, mk(lambda d: d.rounded_rectangle([260, 620, 1660, 980], radius=30, fill=255)), (60, 50, 50))
    for i in range(10):
        x, y = 420 + (i % 5) * 270, 720 + (i // 5) * 150
        comp(cv, mk(lambda d, x=x, y=y: bun(d, x, y, 1.0, 255, 0)), (206, 150, 80), P(t, 0.2 + i * 0.1, 0.5 + i * 0.1))
        comp(cv, mk(lambda d, x=x, y=y: bun(d, x, y, 1.0, 0, 255)), (120, 70, 30), P(t, 0.2 + i * 0.1, 0.5 + i * 0.1))
    PE(cv, "KARDEMUMMABULLAR", (960, 200), t, 1.0, 80, (255, 235, 200)); comp(cv, txt("Scandinavian cardamom buns", FI(40), (960, 300)), PALE, P(t, 1.6, 2.1))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 600, 0, 0
def s12(t, dur):
    seg = dur / 4; i = min(3, int(t / seg)); u = t - i * seg
    cv = sky((90, 50, 30), (30, 16, 10)); blob(cv, 960, 600, 420, (255, 180, 100), 0.2)
    if i == 0: comp(cv, mk(lambda d: bowl(d, 960, 640, 1.6)), (180, 130, 90)); comp(cv, mk(lambda d: d.ellipse([960 - 300, 600, 960 + 300, 680], fill=255)), (245, 235, 210)); pods(cv, 960, 630, 4, 0.6, 8)
    if i == 1: comp(cv, mk(lambda d: handi(d, 960, 720, 1.4)), (150, 90, 60)); steam(cv, 960, 400, t)
    if i == 2: comp(cv, mk(lambda d: [d.ellipse([x - 70, 600 - 60, x + 70, 600 + 60], fill=255) for x in (700, 960, 1220)]), (230, 170, 80)); comp(cv, mk(lambda d: [d.ellipse([x - 70, 480, x + 70, 600], fill=255) for x in (830, 1090)]), (220, 150, 60))
    if i == 3: comp(cv, mk(lambda d: cup(d, 960, 820, 2.2)), (240, 230, 215)); comp(cv, mk(lambda d: d.ellipse([960 - 165, 800 - 320, 960 + 165, 800 - 270], fill=255)), CHAI); steam(cv, 960, 420, t)
    PE(cv, ["KHEER", "BIRYANI", "SWEETS", "CHAI"][i], (960, 160), t, i * seg, 110, PALE); flash(cv, t, i * seg, 0.07)
    return cv, lerp(1.0, 1.06, u / seg), 960, 560, 0, 0
def s13(t, dur):
    cv = sky((40, 40, 50), (14, 14, 18))
    vals = [1.0, 0.7, 0.45]; names = ["Saffron", "Vanilla", "Cardamom"]; cols = [(196, 40, 30), (60, 40, 30), POD]
    k = P(t, 0.6, 2.2)
    for i, (v, nm, c) in enumerate(zip(vals, names, cols)):
        x = 560 + i * 300
        comp(cv, mk(lambda d, x=x, v=v: d.rectangle([x, 860 - 520 * v * k, x + 200, 860], fill=255)), c)
        comp(cv, txt(nm, F(42), (x + 100, 920)), PALE, k)
    PE(cv, "HAND-PICKED, POD BY POD", (960, 140), t, 0.3, 74, PALE)
    comp(cv, txt("most expensive spices (by weight, illustrative)", FI(28), (960, 1000)), PALE, 0.7 * k)
    return cv, 1.0, 960, 540, 0, 0
def s14(t, dur):
    cv = sky((30, 50, 30), (10, 18, 10)); pods(cv, 960, 820, 50, 1.3, 11)
    PE(cv, "FOR CENTURIES", (960, 250), t, 0.2, 80, PALE); PE(cv, "INDIA  #1", (960, 420), t, 1.0, 160, (200, 240, 150))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0
def s15(t, dur):
    cv = G15.frame(t); lbl(cv, G15, t, "gua", "Guatemala", P(t, dur * 0.65, dur * 0.65 + 0.4), fg=(60, 110, 40))
    PE(cv, "1914", (960, 130), t, 0.3, 110, PALE)
    k = P(t, dur * 0.7, dur * 0.7 + 0.5)
    card(cv, (80, 820, 820, 990), k); comp(cv, txt("Oscar Majus Klöffer", F(42), (450, 875)), INK, k); comp(cv, txt("German coffee planter", FI(32), (450, 935)), INK, k)
    return cv, 1.0, 960, 540, 0, 0
def s16(t, dur):
    cv = sky((40, 60, 40), (14, 20, 14)); k = P(t, 0.8, 2.6)
    comp(cv, mk(lambda d: d.rectangle([600, 860 - 560 * k, 860, 860], fill=255)), (80, 160, 90))
    comp(cv, mk(lambda d: d.rectangle([1060, 860 - 330 * k, 1320, 860], fill=255)), (230, 150, 60))
    comp(cv, txt("Guatemala", F(48), (730, 920)), PALE, k); comp(cv, txt("India", F(48), (1190, 920)), PALE, k)
    PE(cv, "TODAY'S BIGGEST GROWER", (960, 150), t, 0.3, 74, PALE)
    comp(cv, txt("production comparison (illustrative)", FI(28), (960, 1000)), PALE, 0.7 * k)
    return cv, 1.0, 960, 540, 0, 0
def s17(t, dur):
    cv = G17.frame(t); lbl(cv, G17, t, "gua", "Guatemala", P(t, 0.3, 0.7), fg=(60, 110, 40)); lbl(cv, G17, t, "me", "Middle East", P(t, dur - 1.2, dur - 0.8))
    PE(cv, "BARELY USED AT HOME", (960, 120), t, 0.6, 74, (255, 200, 160))
    return cv, 1.0, 960, 540, 0, 0
def s18(t, dur):
    cv = sky((90, 50, 30), (30, 16, 10))
    for i in range(12):
        x, y = 260 + (i % 6) * 280, 560 + (i // 6) * 300; k = P(t, 0.2 + i * 0.15, 0.5 + i * 0.15)
        comp(cv, mk(lambda d, x=x, y=y: cup(d, x, y, 0.8)), (240, 230, 215), k); comp(cv, mk(lambda d, x=x, y=y: d.ellipse([x - 60, y - 128, x + 60, y - 108], fill=255)), CHAI, k)
    PE(cv, "WORLD'S BIGGEST CONSUMER", (960, 150), t, 0.4, 80, PALE); PE(cv, "INDIA", (960, 280), t, 1.0, 110, (255, 200, 120))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s19(t, dur):
    cv = sky((60, 10, 10), (20, 4, 4)); blob(cv, 760, 560, 380, (255, 60, 40), 0.3 * P(t, 0.5, 2.0))
    for i, (x, y, a) in enumerate(((700, 520, -0.4), (820, 640, 0.3), (640, 700, 0.9))):
        comp(cv, mk(lambda d, x=x, y=y, a=a: chilli(d, x, y, 1.3, a)), CHILLI, P(t, 0.3 + i * 0.3, 0.7 + i * 0.3))
        comp(cv, mk(lambda d, x=x, y=y, a=a: chilli_stem(d, x, y, 1.3, a)), (60, 120, 40), P(t, 0.3 + i * 0.3, 0.7 + i * 0.3))
    PE(cv, "didn't come from India at all", (1250, 380), t, dur * 0.4, 56, PALE, kind="serif_i")
    k = P(t, dur - 4.0, dur - 3.4)
    card(cv, (900, 620, 1700, 780), k); comp(cv, txt("NEXT  ·  Part 4", F(44), (1300, 670)), RED, k); comp(cv, txt("Chilli", FI(40), (1300, 730)), INK, k)
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19]
FILM = Film(SHOTS, DUR, lead=0.4, tail=TAIL, first_lead=0.3, xf=0.3)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts; T = FILM.total; D = FILM.durs
    BG = os.path.join(HERE, "..", "bgMusic")
    IND = os.path.join(BG, "stereo_color-indian-cinematic-484488.mp3")
    AME = os.path.join(BG, "luminewave-american-history-banjo-and-indian-throat-version-621137.mp3")
    m.track(IND, 0, S[5] + 0.5, src=35, fin=0.5, fout=1.2, gain=0.85)
    m.track(AME, S[5], min(T, S[5] + 70.0), src=0, fin=1.0, fout=2.0, gain=0.75)
    if T > S[5] + 68: m.track(IND, S[5] + 68, T, src=max(0.0, 97.5 - (T - S[5] - 68)), fin=2.0, fout=2.0, gain=0.85)
    for i in range(3): m.add(m.boom(20 + i, 1.5), S[1] + i * D[1] / 3, 0.25)
    m.add(m.boom(5, 3.0), S[2] + D[2] * 0.55, 0.45)
    for i in range(4): m.add(m.boom(30 + i, 1.2), S[12] + i * D[12] / 4, 0.2)
    sfx_shehnai(m, S[12] + 3 * D[12] / 4, D[12] / 4 + 0.4, 0.08, 392.0)
    m.add(m.boom(7, 3.5), S[15] + 0.3, 0.35); sfx_coin(m, S[16] + 2.6, 0.18)
    m.add(m.chime(660, 2), S[19] + 0.6, 0.12); m.add(m.boom(99, 3.0), S[19] + D[19] * 0.4, 0.3)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview3.png")); sys.exit()
    music(os.path.join(out, "music3.wav"))
    FILM.write_video(os.path.join(out, "video3.mp4"))
    final = os.path.join(out, "SPICE_Part3_Cardamom.mp4")
    FILM.mux(os.path.join(out, "video3.mp4"), os.path.join(out, "music3.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
