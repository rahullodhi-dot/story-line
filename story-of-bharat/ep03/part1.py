"""The Spice Saga - Part 1: Black Pepper (English, 20 short shots, 3D globe + terrain + illustrations + SFX)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card
from fx import punch, flash
from plate import Plate
from spice_art import *  # noqa

AUD = os.path.join(HERE, "part1_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part1_lines.json"), encoding="utf-8"))
LEAD = [0.3] + [0.4] * (len(DUR) - 1); TAIL = 0.45
SD = [round(a + l + TAIL, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
def PE(cv, text, xy, t, t0, size=90, col=PALE, dur=None): punch(cv, text, xy, t, t0, size, col, kind="serif_b", dur=dur)
F = lambda s: font(s); FI = lambda s: font(s, "serif_i")
CAL = (11.25, 75.78); MUZ = (10.15, 76.2); LIS = (38.7, -9.1)
ROUTE = [[38.7, -9.1], [28, -17], [15, -23], [0, -15], [-20, 0], [-35, 18.5], [-25, 35], [-15, 41], [-3.2, 40.1], [5, 55], [11.25, 75.78]]
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420"}

G1 = Plate({"fps": 24, "duration": SD[1], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 25, "lon": -15, "dist": 4.8}, {"t": SD[1] * 0.5, "lat": -20, "lon": 15, "dist": 5.0}, {"t": SD[1], "lat": 5, "lon": 55, "dist": 4.6}],
    "arcs": [{"path": ROUTE, "t0": 0.2, "t1": SD[1] - 0.4, "height": 0.02}],
    "markers": [{"lat": LIS[0], "lon": LIS[1], "t0": 0.1, "size": 0.07}, {"lat": CAL[0], "lon": CAL[1], "t0": SD[1] - 0.5, "size": 0.09}],
    "labels": [{"id": "lis", "lat": LIS[0], "lon": LIS[1]}, {"id": "cape", "lat": -35, "lon": 18.5}, {"id": "cal", "lat": CAL[0], "lon": CAL[1]}]}, os.path.join(PL, "g_route"))
G3 = Plate({"fps": 24, "duration": SD[3], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 8, "lon": 65, "dist": 4.0}, {"t": SD[3], "lat": 11, "lon": 76, "dist": 2.6}],
    "markers": [{"lat": CAL[0], "lon": CAL[1], "t0": 0.2, "size": 0.09}], "labels": [{"id": "cal", "lat": CAL[0], "lon": CAL[1]}]}, os.path.join(PL, "g_calicut"))
T6 = Plate(dict(TER, duration=SD[6], camera=[{"t": 0, "lon": 76.4, "lat": 9.6, "dist": 0.7, "tilt": 55, "head": -60}, {"t": SD[6], "lon": 76.6, "lat": 10.6, "dist": 0.55, "tilt": 58, "head": -45}],
    labels=[{"id": "wg", "lat": 10.2, "lon": 77.0}]), os.path.join(PL, "t_ghats"))
T7 = Plate(dict(TER, duration=SD[7], camera=[{"t": 0, "lon": 75.6, "lat": 11.6, "dist": 1.0, "tilt": 48, "head": -40}, {"t": SD[7], "lon": 76.0, "lat": 10.3, "dist": 0.8, "tilt": 50, "head": -30}],
    markers=[{"lat": CAL[0], "lon": CAL[1], "t0": 0.6, "size": 0.035, "beam": 0.07}, {"lat": 9.96, "lon": 76.26, "t0": 1.0, "size": 0.035, "beam": 0.07}, {"lat": 11.87, "lon": 75.37, "t0": 1.4, "size": 0.035, "beam": 0.07}],
    labels=[{"id": "cal", "lat": CAL[0], "lon": CAL[1]}, {"id": "koc", "lat": 9.96, "lon": 76.26}, {"id": "kan", "lat": 11.87, "lon": 75.37}]), os.path.join(PL, "t_malabar"))
G11 = Plate({"fps": 24, "duration": SD[11], "clouds": 0.45,
    "camera": [{"t": 0, "lat": 15, "lon": 62, "dist": 4.5}, {"t": SD[11], "lat": 20, "lon": 45, "dist": 4.2}],
    "arcs": [{"path": [[10.5, 76], [12, 58], [12.8, 45], [20, 38], [25.7, 32.6]], "t0": 0.3, "t1": SD[11] - 0.6, "height": 0.03}],
    "markers": [{"lat": 10.5, "lon": 76, "t0": 0.1, "size": 0.07}, {"lat": 25.7, "lon": 32.6, "t0": SD[11] - 0.7, "size": 0.08}],
    "labels": [{"id": "in", "lat": 12, "lon": 77}, {"id": "eg", "lat": 25.7, "lon": 32.6}]}, os.path.join(PL, "g_egypt"))
G12 = Plate({"fps": 24, "duration": SD[12], "clouds": 0.45,
    "camera": [{"t": 0, "lat": 15, "lon": 50, "dist": 4.0}, {"t": SD[12], "lat": 12, "lon": 66, "dist": 3.6}],
    "arcs": [{"path": [[23.9, 35.5], [16, 41], [12.6, 43.3], [12, 52], [10, 64], [10.15, 76.2]], "t0": 0.4, "t1": SD[12] - 0.8, "height": 0.02, "color": "#ffd080"}],
    "markers": [{"lat": MUZ[0], "lon": MUZ[1], "t0": SD[12] - 1.0, "size": 0.09}],
    "labels": [{"id": "muz", "lat": MUZ[0], "lon": MUZ[1]}, {"id": "ber", "lat": 23.9, "lon": 35.5}]}, os.path.join(PL, "g_monsoon"))
G16 = Plate({"fps": 24, "duration": SD[16], "clouds": 0.45,
    "camera": [{"t": 0, "lat": 22, "lon": 48, "dist": 4.6}, {"t": SD[16], "lat": 35, "lon": 25, "dist": 4.5}],
    "arcs": [{"path": [[10.5, 76], [12.8, 45], [20, 38.5], [29.9, 32.5], [31.2, 29.9], [36, 20], [45.44, 12.33]], "t0": 0.3, "t1": SD[16] - 1.0, "height": 0.03, "color": "#7fd0ff"}],
    "markers": [{"lat": 45.44, "lon": 12.33, "t0": SD[16] - 1.2, "size": 0.08}, {"lat": 31.2, "lon": 29.9, "t0": SD[16] * 0.5, "size": 0.06}],
    "labels": [{"id": "ven", "lat": 45.44, "lon": 12.33}, {"id": "alx", "lat": 31.2, "lon": 29.9}, {"id": "arab", "lat": 18, "lon": 46}]}, os.path.join(PL, "g_venice"))
G17 = Plate({"fps": 24, "duration": SD[17], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 15, "lon": 5, "dist": 5.4}, {"t": SD[17], "lat": 5, "lon": 50, "dist": 5.0}],
    "arcs": [{"path": ROUTE, "t0": 0.1, "t1": SD[17] * 0.85, "height": 0.02}],
    "markers": [{"lat": CAL[0], "lon": CAL[1], "t0": SD[17] * 0.8, "size": 0.09}], "labels": []}, os.path.join(PL, "g_direct"))
G18 = Plate({"fps": 24, "duration": SD[18], "clouds": 0.5,
    "camera": [{"t": 0, "lat": 35, "lon": 15, "dist": 5.6}, {"t": SD[18], "lat": 20, "lon": 50, "dist": 5.2}],
    "arcs": [{"path": ROUTE, "t0": 0.3, "t1": 3.0, "height": 0.02, "color": "#ff5040"},
             {"path": [[52.37, 4.9], [40, -12], [15, -24], [-20, 0], [-36, 20], [-20, 60], [5, 75], [10, 77]], "t0": 1.2, "t1": 3.9, "height": 0.03, "color": "#ff9a2a"},
             {"path": [[51.5, -0.13], [42, -14], [14, -25], [-22, 2], [-37, 22], [-25, 55], [8, 70], [13, 80]], "t0": 2.1, "t1": 4.8, "height": 0.04, "color": "#5aa0ff"}],
    "labels": [{"id": "pt", "lat": 38.7, "lon": -9.1}, {"id": "nl", "lat": 52.37, "lon": 4.9}, {"id": "gb", "lat": 51.5, "lon": -0.13}]}, os.path.join(PL, "g_three"))

def lbl(cv, pl, t, lid, text, k, dy=-60, fg=INK, size=36):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, F(size), p[0], p[1] + dy, k, fg=fg)

def sky(top, bot):
    cv = np.empty((H, W, 3), np.float32); cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY; return cv

# ---------------------------------------------------------------- shots
def s0(t, dur):
    cv = sky((40, 52, 88), (236, 150, 90)); blob(cv, 1300, 600, 160, (255, 220, 150), 0.9)
    comp(cv, mk(lambda d: d.polygon([(1500, 640), (1580, 600), (1760, 590), (W, 580), (W, 700), (1500, 700)], fill=255)), (20, 24, 26))
    comp(cv, mk(lambda d: [palm(d, x, 610, sc, 0.12 * (1 if i % 2 else -0.6), t=t) for i, (x, sc) in enumerate([(1600, 0.5), (1700, 0.62), (1820, 0.45), (1890, 0.58)])]), (14, 16, 18))
    waves(cv, t, 650, (40, 60, 80), 8, 1.0, 0.8)
    for i in range(3):
        x = lerp(-200, 620, lin(t, 0, dur)) + i * 300; y = 660 + i * 25 + math.sin(t * 1.2 + i) * 6
        comp(cv, mk(lambda d, x=x, y=y, i=i: caravel(d, x, y, 0.55 + 0.08 * i)), (16, 14, 14))
    PE(cv, "MAY 1498", (960, 140), t, 0.3, 120, (255, 235, 200))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 560, 0, 0

def s1(t, dur):
    cv = G1.frame(t)
    lbl(cv, G1, t, "lis", "Lisbon", P(t, 0.2, 0.7))
    lbl(cv, G1, t, "cape", "Cape of Good Hope", P(t, dur * 0.45, dur * 0.45 + 0.5))
    lbl(cv, G1, t, "cal", "Calicut", P(t, dur - 0.6, dur - 0.2), fg=RED)
    PE(cv, "10 MONTHS AT SEA", (960, 120), t, 0.6, 84, (255, 200, 140))
    return cv, 1.0, 960, 540, 0, 0

def s2(t, dur):
    cv = sky((10, 14, 26), (40, 50, 70))
    waves(cv, t, 760, (20, 30, 44), 12, 1.0, 1.0)
    comp(cv, mk(lambda d: caravel(d, 520, 790 + math.sin(t) * 6, 1.25)), (6, 6, 8))
    k = P(t, 0.8, 1.3)
    card(cv, (960, 300, 1800, 640), k)
    comp(cv, txt("“Christians,", F(84), (1380, 420)), INK, k)
    comp(cv, txt("and spices.”", F(84), (1380, 530)), RED, P(t, 2.0, 2.4))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

def s3(t, dur):
    cv = G3.frame(t)
    lbl(cv, G3, t, "cal", "Calicut, Kerala", P(t, 0.4, 0.9), fg=RED, dy=-70)
    PE(cv, "500 YEARS", (960, 130), t, dur * 0.45, 120, (255, 200, 140))
    return cv, 1.0, 960, 540, 0, 0

def s4(t, dur):
    cv = sky((120, 80, 50), (60, 36, 20))
    comp(cv, mk(lambda d: [d.line([(0, y), (W, y + 8)], fill=255, width=3) for y in range(780, H, 70)]), (40, 22, 12))
    comp(cv, mk(lambda d: d.rectangle([0, 760, W, H], fill=255)), (88, 52, 30), 0.65)
    blob(cv, 960, 420, 520, (255, 200, 140), 0.35)
    comp(cv, mk(lambda d: grinder(d, 960, 760, 1.35, t * 4)), (176, 112, 60)); blob(cv, 900, 500, 120, (255, 230, 190), 0.25)
    comp(cv, mk(lambda d: grinder(d, 960, 760, 1.35, t * 4)), (30, 18, 10), 0.35, dx=8, dy=6)
    rng = random.Random(3)
    def fall(d):
        for i in range(26):
            st = rng.uniform(0.4, dur); u = t - st
            if u < 0: continue
            x = 960 + rng.uniform(-40, 40); y = min(770 + rng.uniform(-6, 6), 770 + u * u * 600 - 40)
            peppercorn(d, x + (rng.uniform(-90, 90) if y >= 765 else 0), y, 9)
    comp(cv, mk(fall), PEPPER)
    return cv, lerp(1.0, 1.12, lin(t, 0, dur)), 960, 600, 0, 0

def s5(t, dur):
    cv = PAPER.copy()
    comp(cv, mk(lambda d: vine(d, 300, 1000, 1, t, 1.2, 255, 0)), (60, 100, 50), 0.9)
    comp(cv, mk(lambda d: vine(d, 300, 1000, 1, t, 1.2, 0, 255)), (150, 40, 30), 0.9)
    comp(cv, mk(lambda d: pile(d, 1550, 900, 160, 14, 2, 420)), PEPPER)
    comp(cv, txt("THE SPICE SAGA", F(120), (980, 380)), INK, 1, (P(t, 0.2, 1.2), "lr"))
    comp(cv, txt("Part 1", FI(54), (980, 500)), INK, P(t, 1.0, 1.5))
    PE(cv, "BLACK PEPPER", (980, 610), t, 1.8, 110, RED)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

def s6(t, dur):
    cv = T6.frame(t)
    lbl(cv, T6, t, "wg", "Western Ghats", P(t, 0.4, 0.9))
    k = P(t, 0.3, 0.8)
    card(cv, (1400, 120, 1860, 980), k)
    pr = P(t, 0.5, dur - 0.5)
    comp(cv, mk(lambda d: vine(d, 1630, 930, pr, t, 1.0, 255, 0)), (60, 110, 50), k)
    comp(cv, mk(lambda d: vine(d, 1630, 930, pr, t, 1.0, 0, 255)), lerpc((70, 140, 60), (170, 40, 30), P(t, dur * 0.5, dur)), k)
    comp(cv, txt("Piper nigrum", FI(34), (1630, 160)), INK, k)
    return cv, 1.0, 960, 540, 0, 0

def s7(t, dur):
    cv = T7.frame(t)
    for lid, nm, ts in (("cal", "Calicut", 0.7), ("koc", "Kochi", 1.1), ("kan", "Kannur", 1.5)):
        lbl(cv, T7, t, lid, nm, P(t, ts, ts + 0.4), dy=-90)
    PE(cv, "MALABAR COAST", (960, 130), t, 1.6, 100, (255, 210, 150))
    return cv, 1.0, 960, 540, 0, 0

def s8(t, dur):
    cv = sky((18, 12, 8), (8, 6, 4)); blob(cv, 960, 640, 520, (255, 190, 80), 0.25 * P(t, 0.5, 2.0))
    g = P(t, 0.4, 2.2)
    comp(cv, mk(lambda d: pile(d, 960, 860, 320, 15, 5, 760)), lerpc(PEPPER, GOLD, g))
    rng = random.Random(int(t * 8))
    for _ in range(int(14 * g)):
        x, y = rng.uniform(600, 1320), rng.uniform(560, 860); blob(cv, x, y, 12, (255, 240, 190), rng.uniform(0.3, 0.9))
    PE(cv, "BLACK GOLD", (960, 260), t, 0.6, 150, GOLD)
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 640, 0, 0

def s9(t, dur):
    cv = sky((70, 50, 40), (226, 170, 110))
    comp(cv, mk(lambda d: [d.polygon([(x - 260, 760), (x, 760 - 300), (x + 260, 760)], fill=255) for x in (300, 700, 1600)]), (150, 100, 60), 0.6)
    comp(cv, mk(lambda d: d.rectangle([0, 760, W, H], fill=255)), (190, 140, 90))
    comp(cv, mk(lambda d: sarcophagus(d, 960, 900, 1.25)), (204, 160, 60)); comp(cv, mk(lambda d: [d.rectangle([960 - 150 * 1.25, 900 + y * 1.25, 960 + 150 * 1.25, 900 + (y + 12) * 1.25], fill=255) for y in range(-460, -250, 30)]), (40, 70, 140), 0.75)
    comp(cv, mk(lambda d: sarcophagus(d, 960, 900, 1.25)), (60, 40, 20), 0.25, dx=10, dy=8)
    PE(cv, "c. 1213 BCE", (960, 120), t, 0.4, 100, (255, 235, 200))
    label_box(cv, "Pharaoh Ramesses II", F(44), 1500, 300, P(t, 1.2, 1.8))
    return cv, lerp(1.0, 1.07, lin(t, 0, dur)), 960, 560, 0, 0

def s10(t, dur):
    cv = sky((30, 22, 16), (12, 9, 6)); blob(cv, 900, 520, 420, (255, 190, 120), 0.2)
    comp(cv, mk(lambda d: profile(d, 760, 560, 1.7, 255, None)), (196, 172, 132)); comp(cv, mk(lambda d: profile(d, 760, 560, 1.7, 0, 255)), (150, 125, 90), 0.7)
    for i, (dx, dy) in enumerate(((0, 0), (16, 10), (-6, 14))):
        comp(cv, mk(lambda d, dx=dx, dy=dy: peppercorn(d, 760 + 118 * 1.7 + dx, 560 - 40 * 1.7 + 18 + dy, 9)), PEPPER, P(t, 0.6 + i * 0.25, 0.9 + i * 0.25))
    blob(cv, 760 + 118 * 1.7, 560 - 40 * 1.7 + 25, 54, (255, 120, 60), 0.35 * P(t, 0.6, 1.2))
    PE(cv, "PEPPERCORNS", (1450, 300), t, 1.0, 84, GOLD)
    PE(cv, "in his nose", (1450, 400), t, 1.6, 56, PALE)
    return cv, lerp(1.0, 1.15, lin(t, 0, dur)), 1000, 500, 0, 0

def s11(t, dur):
    cv = G11.frame(t)
    lbl(cv, G11, t, "in", "Kerala", P(t, 0.2, 0.6), fg=RED)
    lbl(cv, G11, t, "eg", "Egypt", P(t, dur - 0.8, dur - 0.4))
    PE(cv, "THOUSANDS OF KM", (960, 130), t, 0.8, 84, (255, 200, 140))
    return cv, 1.0, 960, 540, 0, 0

def s12(t, dur):
    cv = G12.frame(t)
    lbl(cv, G12, t, "ber", "Red Sea port", P(t, 0.3, 0.8))
    lbl(cv, G12, t, "muz", "Muziris", P(t, dur - 1.0, dur - 0.6), fg=RED)
    k = P(t, 0.6, 1.4)
    for j in range(3):
        y0 = 560 + j * 90; sh = ((t * 120 + j * 200) % 500)
        comp(cv, mk(lambda d, y0=y0, sh=sh: arrowhead(d, ppoly(d, bez((700 + sh, y0), (850 + sh, y0 - 40), (1000 + sh, y0), 20), 1, 6), 22)), (200, 230, 255), 0.55 * k)
    PE(cv, "MONSOON WINDS", (960, 130), t, 0.5, 90, (200, 230, 255))
    return cv, 1.0, 960, 540, 0, 0

def s13(t, dur):
    cv = sky((40, 10, 14), (12, 4, 6))
    rng = random.Random(4)
    def coins(d):
        for i in range(40):
            st = rng.uniform(0, dur * 0.7); u = max(0.0, t - st); x = rng.uniform(300, 1620)
            y = min(-60 + u * u * 900, 820 + rng.uniform(-80, 40)); r = rng.uniform(34, 52)
            if t >= st: coin(d, x, y, r)
    comp(cv, mk(coins), GOLD)
    comp(cv, mk(coins), (80, 50, 10), 0.3, dx=4, dy=4)
    label_box(cv, "Roman gold coins, found in India", F(46), 960, 140, P(t, 1.0, 1.6))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

def s14(t, dur):
    cv = PAPER.copy()
    comp(cv, txt("PLINY THE ELDER", F(50), (960, 200)), INK, P(t, 0.2, 0.7))
    comp(cv, txt("Roman writer, 1st century CE", FI(34), (960, 260)), INK, P(t, 0.5, 1.0))
    PE(cv, "50,000,000", (960, 500), t, dur * 0.4, 190, RED)
    PE(cv, "sesterces a year, to India", (960, 660), t, dur * 0.4 + 0.5, 64, INK)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 520, 0, 0

def s15(t, dur):
    cv = sky((20, 10, 16), (90, 30, 20)); blob(cv, 960, 640, 520, (255, 120, 40), 0.35 + 0.08 * math.sin(t * 9))
    comp(cv, mk(lambda d: rome_walls(d)), (14, 10, 10))
    comp(cv, mk(lambda d: [soldier_spear(d, 2000 - (t * 120) % 2400 + i * 130, 662, 1.1, ph=t * 6 + i) for i in range(14)]), (8, 6, 6))
    PE(cv, "408 CE", (960, 130), t, 0.3, 110, (255, 220, 180))
    PE(cv, "3,000 lb OF PEPPER", (960, 400), t, dur * 0.55, 120, GOLD)
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0

def s16(t, dur):
    cv = G16.frame(t)
    lbl(cv, G16, t, "arab", "Arab traders", P(t, 0.4, 0.9))
    lbl(cv, G16, t, "alx", "Alexandria", P(t, dur * 0.5, dur * 0.5 + 0.4))
    lbl(cv, G16, t, "ven", "Venice", P(t, dur - 1.1, dur - 0.7), fg=RED)
    PE(cv, "PRICES SOAR", (960, 130), t, dur * 0.6, 90, GOLD)
    return cv, 1.0, 960, 540, 0, 0

def s17(t, dur):
    cv = G17.frame(t)
    PE(cv, "A ROUTE OF THEIR OWN", (960, 130), t, 0.4, 84, (255, 200, 140))
    return cv, 1.0, 960, 540, 0, 0

def s18(t, dur):
    cv = G18.frame(t)
    for lid, nm, ts, col in (("pt", "Portuguese", 0.4, (180, 40, 30)), ("nl", "Dutch", 1.3, (200, 110, 20)), ("gb", "English", 2.2, (40, 70, 160))):
        lbl(cv, G18, t, lid, nm, P(t, ts, ts + 0.4), fg=col, dy=-50)
    return cv, 1.0, 960, 540, 0, 0

def s19(t, dur):
    cv = PAPER.copy()
    blob(cv, 600, 560, 380, (240, 170, 40), 0.3 * P(t, 0.5, 2.0))
    comp(cv, mk(lambda d: d.chord([330, 520, 870, 820], 0, 180, fill=255)), (120, 70, 40), P(t, 0.3, 0.9)); comp(cv, mk(lambda d: pile(d, 600, 690, 420, 8, 7, 480)), (236, 172, 30), P(t, 0.4, 1.0)); comp(cv, mk(lambda d: d.ellipse([330, 640, 870, 700], outline=255, width=6)), (90, 50, 28), P(t, 0.3, 0.9))
    PE(cv, "the world's oldest curry?", (1250, 420), t, 1.2, 64, INK)
    k = P(t, dur - 4.0, dur - 3.4)
    card(cv, (880, 640, 1660, 800), k)
    comp(cv, txt("NEXT  ·  Part 2", F(44), (1270, 690)), RED, k)
    comp(cv, txt("Turmeric & Ginger", FI(40), (1270, 750)), INK, k)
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
    m.track(IND, 0, S[4] + 0.15, src=0, fin=0.5, fout=0.25, gain=0.85)               # tense intro, hard drop at kitchen line
    m.track(AME, S[5], min(T, S[5] + 69.0), src=0, fin=0.2, fout=2.5, gain=0.8)
    if T > S[5] + 67:
        m.track(IND, S[5] + 67, T, src=max(0.0, 97.5 - (T - S[5] - 67)), fin=2.0, fout=2.0, gain=0.85)
    sfx_waves(m, 0, S[3], 0.14)
    for k in range(5): sfx_creak(m, 0.8 + k * 2.3, 0.12, k)
    sfx_grind(m, S[4] + 0.6, D[4] - 0.8, 0.4)
    sfx_coin(m, S[8] + 0.6, 0.28); sfx_coin(m, S[13] + 0.5, 0.2); sfx_coin(m, S[14] + D[14] * 0.4, 0.22)
    sfx_drums(m, S[15], D[15], 0.4)
    m.add(m.boom(3, 2.5), S[5] + 1.8, 0.3); m.add(m.boom(9, 2.5), S[15] + D[15] * 0.55, 0.35)
    m.add(m.chime(660, 2), S[19] + 1.2, 0.12)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview1.png")); sys.exit()
    music(os.path.join(out, "music1.wav"))
    FILM.write_video(os.path.join(out, "video1.mp4"))
    final = os.path.join(out, "SPICE_Part1_Black_Pepper.mp4")
    FILM.mux(os.path.join(out, "video1.mp4"), os.path.join(out, "music1.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
