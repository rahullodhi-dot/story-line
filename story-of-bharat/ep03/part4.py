"""The Spice Saga - Part 4: Chilli."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card, map_base
from geo import Flat
from fx import punch, flash
from plate import Plate
from spice_art import pile, caravel, sfx_coin
from spice_art2 import flames, steam, sfx_sizzle, sfx_triumph
from spice_art3 import chilli, chilli_stem, bowl, CHILLI

AUD = os.path.join(HERE, "part4_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part4_lines.json"), encoding="utf-8"))
LEAD = [0.3] + [0.4] * (len(DUR) - 1); TAIL = 0.45
SD = [round(a + l + TAIL, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
def PE(cv, text, xy, t, t0, size=90, col=PALE, dur=None, kind="serif_b"): punch(cv, text, xy, t, t0, size, col, kind=kind, dur=dur)
F = lambda s: font(s); FI = lambda s: font(s, "serif_i"); HB = lambda s: font(s, "hi_b")
STEM = (60, 120, 40)
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420"}
MEX = (19.4, -99.1); GOA = (15.5, 73.8); GUN = (16.3, 80.45); KAS = (33.9, 74.8); NE = (26.2, 94.0)
G4 = Plate({"fps": 24, "duration": SD[4], "clouds": 0.5, "camera": [{"t": 0, "lat": 10, "lon": -80, "dist": 4.8}, {"t": SD[4], "lat": 18, "lon": -98, "dist": 3.6}],
    "markers": [{"lat": MEX[0], "lon": MEX[1], "t0": 0.8, "size": 0.09, "color": "#ff4030"}], "labels": [{"id": "mx", "lat": MEX[0], "lon": MEX[1]}]}, os.path.join(PL, "g_mexico"))
G5 = Plate({"fps": 24, "duration": SD[5], "clouds": 0.5, "camera": [{"t": 0, "lat": 25, "lon": -60, "dist": 5.2}, {"t": SD[5], "lat": 32, "lon": -30, "dist": 5.2}],
    "arcs": [{"path": [[19.0, -71.0], [25, -55], [33, -30], [37.2, -6.9]], "t0": 0.5, "t1": SD[5] - 0.8, "height": 0.04, "color": "#ff5040"}],
    "markers": [{"lat": 37.2, "lon": -6.9, "t0": SD[5] - 0.9, "size": 0.08}], "labels": [{"id": "es", "lat": 37.2, "lon": -6.9}, {"id": "car", "lat": 19, "lon": -71}]}, os.path.join(PL, "g_columbus"))
G8 = Plate({"fps": 24, "duration": SD[8], "clouds": 0.5, "camera": [{"t": 0, "lat": 5, "lon": 10, "dist": 5.4}, {"t": SD[8], "lat": 12, "lon": 60, "dist": 4.6}],
    "arcs": [{"path": [[38.7, -9.1], [15, -23], [-20, 0], [-35, 18.5], [-15, 41], [5, 55], [15.5, 73.8]], "t0": 0.3, "t1": SD[8] - 0.8, "height": 0.02, "color": "#ff5040"}],
    "markers": [{"lat": GOA[0], "lon": GOA[1], "t0": SD[8] - 0.9, "size": 0.09}], "labels": [{"id": "goa", "lat": GOA[0], "lon": GOA[1]}]}, os.path.join(PL, "g_goa"))
T14 = Plate(dict(TER, duration=SD[14], camera=[{"t": 0, "lon": 79, "lat": 18, "dist": 1.7, "tilt": 38, "head": 0}, {"t": SD[14], "lon": 79, "lat": 20, "dist": 1.5, "tilt": 42, "head": 6}],
    wash=[{"lat": 18, "lon": 79, "t0": 0.2, "t1": SD[14] * 0.8, "r0": 0.05, "r1": 0.9, "alpha": 0.45, "color": "#e03020"}]), os.path.join(PL, "t_india_red"))
def terr(name, ll, dur, lid, d0=0.9, d1=0.55):
    return Plate(dict(TER, duration=dur, camera=[{"t": 0, "lon": ll[1] - 0.3, "lat": ll[0] - 2.0, "dist": d0, "tilt": 48, "head": -10}, {"t": dur, "lon": ll[1], "lat": ll[0] - 0.6, "dist": d1, "tilt": 54, "head": 10}],
        markers=[{"lat": ll[0], "lon": ll[1], "t0": 0.4, "size": 0.035, "beam": 0.07, "color": "#ff4030"}], labels=[{"id": lid, "lat": ll[0], "lon": ll[1]}]), os.path.join(PL, name))
T15 = terr("t_guntur", GUN, SD[15], "gun"); T16 = terr("t_kashmir", KAS, SD[16], "kas", 1.0, 0.7); T17 = terr("t_northeast", NE, SD[17], "ne", 1.0, 0.7)
G18 = Plate({"fps": 24, "duration": SD[18], "clouds": 0.5, "camera": [{"t": 0, "lat": 15, "lon": -95, "dist": 4.8}, {"t": SD[18], "lat": 18, "lon": 78, "dist": 4.0}],
    "markers": [{"lat": 21, "lon": 78, "t0": SD[18] * 0.6, "size": 0.14, "color": "#ff3020"}], "labels": []}, os.path.join(PL, "g_spin"))
FLI = Flat(80.5, 22.5, 30); BASEI = map_base(FLI)
_land = FLI.land(0); LANDM = np.zeros((H, W), np.float32); LANDM[_land.y:_land.y + _land.a.shape[0], _land.x:_land.x + _land.a.shape[1]] = _land.a / 255

def lbl(cv, pl, t, lid, text, k, dy=-80, fg=INK, size=38):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, F(size), p[0], p[1] + dy, k, fg=fg)
def sky(top, bot):
    cv = np.empty((H, W, 3), np.float32); cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY; return cv
def chl(cv, x, y, s, a, k=1.0, col=CHILLI):
    comp(cv, mk(lambda d: chilli(d, x, y, s, a)), col, k); comp(cv, mk(lambda d: chilli_stem(d, x, y, s, a)), STEM, k)
    comp(cv, mk(lambda d: chilli(d, x + 10 * s, y - 14 * s, s * 0.6, a)), (255, 140, 120), 0.25 * k)

def s0(t, dur):
    cv = sky((90, 10, 8), (20, 2, 2)); blob(cv, 960, 640, 520, (255, 90, 30), 0.35 + 0.05 * math.sin(t * 9))
    comp(cv, mk(lambda d: flames(d, 960, 900, 2.2, t)), (255, 110, 30), 0.8); comp(cv, mk(lambda d: flames(d, 960, 900, 1.3, t + 5)), (255, 210, 110), 0.7)
    chl(cv, 960, 600, 2.6, -0.25)
    PE(cv, "HEAT", (960, 200), t, dur * 0.6, 190, (255, 230, 200))
    return cv, lerp(1.0, 1.1, lin(t, 0, dur)), 960, 560, 0, 0
def s1(t, dur):
    seg = dur / 3; i = min(2, int(t / seg)); cv = sky((60, 30, 20), (20, 10, 6)); blob(cv, 960, 620, 420, (255, 160, 90), 0.2)
    cols = [(190, 50, 20), (70, 140, 50), (180, 40, 20)]
    if i < 2:
        comp(cv, mk(lambda d: bowl(d, 960, 620, 1.7)), (210, 200, 190)); comp(cv, mk(lambda d: d.ellipse([960 - 320, 580, 960 + 320, 660], fill=255)), cols[i])
        steam(cv, 960, 520, t, 0.7)
    else:
        comp(cv, mk(lambda d: d.rounded_rectangle([780, 380, 1140, 860], radius=60, fill=255)), (200, 180, 150)); comp(cv, mk(lambda d: d.rounded_rectangle([810, 470, 1110, 840], radius=40, fill=255)), cols[2])
        comp(cv, mk(lambda d: d.rectangle([820, 340, 1100, 400], fill=255)), (120, 80, 50))
    PE(cv, ["FIERY CURRIES", "GREEN CHUTNEYS", "RED PICKLES"][i], (960, 160), t, i * seg, 96, PALE); flash(cv, t, i * seg, 0.07)
    return cv, 1.04, 960, 560, 0, 0
def s2(t, dur):
    cv = BASEI.copy(); cv *= 0.8
    PE(cv, "500 YEARS AGO", (960, 140), t, 0.3, 100, INK)
    k = P(t, dur * 0.5, dur * 0.5 + 0.4)
    chl(cv, 1450, 620, 1.6, -0.3, k)
    if k > 0:
        comp(cv, mk(lambda d: (d.line([(1250, 420), (1650, 820)], fill=255, width=26), d.line([(1650, 420), (1250, 820)], fill=255, width=26))), (200, 20, 20), k)
    PE(cv, "NOT A SINGLE CHILLI", (960, 980), t, dur * 0.55, 80, RED)
    return cv, 1.0, 960, 540, 0, 0
def s3(t, dur):
    cv = PAPER.copy()
    for i, (x, y, a) in enumerate(((360, 860, -0.3), (480, 920, 0.4), (1540, 880, -0.6), (1660, 820, 0.2))): chl(cv, x, y, 1.0, a)
    comp(cv, txt("THE SPICE SAGA", F(120), (960, 380)), INK, 1, (P(t, 0.2, 1.0), "lr"))
    comp(cv, txt("Part 4", FI(54), (960, 500)), INK, P(t, 0.6, 1.0)); PE(cv, "CHILLI", (960, 620), t, 1.2, 140, CHILLI)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s4(t, dur):
    cv = G4.frame(t); lbl(cv, G4, t, "mx", "Mexico", P(t, 1.0, 1.5), fg=RED)
    PE(cv, "THE AMERICAS", (960, 120), t, 0.4, 90, (255, 210, 180))
    label_box(cv, "grown for thousands of years", FI(36), 960, 1000, P(t, dur * 0.55, dur * 0.55 + 0.5))
    return cv, 1.0, 960, 540, 0, 0
def s5(t, dur):
    cv = G5.frame(t); lbl(cv, G5, t, "car", "Caribbean", P(t, 0.4, 0.8)); lbl(cv, G5, t, "es", "Spain", P(t, dur - 1.0, dur - 0.6), fg=RED)
    PE(cv, "1493 · COLUMBUS", (960, 120), t, 0.3, 90, PALE)
    return cv, 1.0, 960, 540, 0, 0
def s6(t, dur):
    cv = sky((40, 30, 30), (14, 10, 10))
    comp(cv, mk(lambda d: pile(d, 560, 700, 220, 14, 3, 420)), (46, 34, 28)); comp(cv, txt("BLACK PEPPER", F(54), (560, 860)), PALE); comp(cv, txt("what he was looking for", FI(32), (560, 920)), PALE)
    k = P(t, dur * 0.45, dur * 0.45 + 0.4); chl(cv, 1360, 620, 1.5, -0.3, k)
    if k > 0: comp(cv, txt("“PEPPER”", F(60), (1360, 860)), RED, k); comp(cv, txt("what he called this", FI(32), (1360, 920)), PALE, k)
    return cv, 1.0, 960, 540, 0, 0
def s7(t, dur):
    cv = sky((60, 14, 10), (20, 4, 4))
    k = P(t, 0.4, 1.4); xa, xb = lerp(300, 620, k), lerp(1620, 1330, k)
    comp(cv, txt("CHILLI", F(140), (xa, 540)), (255, 120, 90)); comp(cv, txt("PEPPER", F(140), (xb, 540)), (240, 230, 220))
    flash(cv, t, 1.4, 0.15)
    label_box(cv, "a 500-year-old mistake", FI(44), 960, 760, P(t, 1.8, 2.3))
    return cv, 1.0, 960, 540, 0, 0
def s8(t, dur):
    cv = G8.frame(t); lbl(cv, G8, t, "goa", "Goa · 1500s", P(t, dur - 1.0, dur - 0.6), fg=RED)
    PE(cv, "THE PORTUGUESE", (960, 120), t, 0.3, 90, PALE)
    return cv, 1.0, 960, 540, 0, 0
def s9(t, dur):
    cv = sky((120, 20, 20), (40, 4, 4)); blob(cv, 960, 560, 420, (255, 120, 100), 0.3)
    rng = random.Random(4)
    for i in range(18):
        x, y, a = 960 + rng.uniform(-600, 600), 640 + rng.uniform(-260, 260), rng.uniform(0, 6.28)
        chl(cv, x, y, 0.7, a, P(t, i * 0.08, i * 0.08 + 0.3))
    PE(cv, "LOVE AT FIRST BITE", (960, 160), t, 0.4, 96, (255, 230, 220))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 560, 0, 0
def longpep(d, x, y, s, fill=255):
    for i in range(16): d.ellipse([x - 26 * s, y - 120 * s + i * 15 * s, x + 26 * s, y - 92 * s + i * 15 * s], fill=fill)
def s10(t, dur):
    cv = PAPER.copy()
    comp(cv, mk(lambda d: pile(d, 600, 700, 200, 14, 5, 380)), (46, 34, 28)); comp(cv, txt("black pepper", F(54), (600, 860)), INK, P(t, 0.3, 0.8))
    for i in range(3): comp(cv, mk(lambda d, i=i: longpep(d, 1240 + i * 120, 620, 1.6)), (90, 70, 50), P(t, 1.4 + i * 0.2, 1.7 + i * 0.2))
    comp(cv, txt("long pepper (pippali)", F(54), (1360, 860)), INK, P(t, 1.8, 2.3))
    PE(cv, "THE OLD HEAT", (960, 150), t, 0.3, 90, RED)
    return cv, 1.0, 960, 540, 0, 0
def s11(t, dur):
    cv = PAPER.copy()
    PE(cv, "मरिच", (480, 380), t, 0.3, 140, INK, kind="hi_b"); comp(cv, txt("Sanskrit: black pepper", FI(36), (480, 500)), INK, P(t, 0.8, 1.2))
    comp(cv, mk(lambda d: arrowhead(d, ppoly(d, [(720, 380), (920, 380)], 1, 8), 26)), INK, P(t, 1.2, 1.6))
    PE(cv, "काली मिर्च", (1300, 300), t, 1.6, 100, (40, 30, 26), kind="hi_b"); comp(cv, txt("kaali mirch = black pepper", FI(32), (1300, 400)), INK, P(t, 2.0, 2.4))
    PE(cv, "लाल मिर्च", (1300, 620), t, dur * 0.6, 100, CHILLI, kind="hi_b"); comp(cv, txt("the chilli borrowed the name", FI(32), (1300, 720)), RED, P(t, dur * 0.6 + 0.4, dur * 0.6 + 0.8))
    return cv, 1.0, 960, 540, 0, 0
def s12(t, dur):
    cv = BASEI.copy(); g = FLI.P(GOA[1], GOA[0])
    m = LANDM
    yy, xx = np.ogrid[0:H, 0:W]; r = lerp(0, 1100, P(t, 0.2, dur * 0.6))
    a = np.clip((r - np.sqrt((xx - g[0]) ** 2 + (yy - g[1]) ** 2)) / 60, 0, 1) * m * 0.38
    comp_a(cv, a.astype(np.float32), 0, 0, CHILLI)
    pulse = 0
    label_box(cv, "Goa", F(36), g[0] - 70, g[1], 1, fg=RED)
    k = P(t, dur * 0.55, dur * 0.55 + 0.5)
    card(cv, (1280, 640, 1860, 900), k); comp(cv, txt("Purandara Dasa", F(46), (1570, 710)), INK, k)
    comp(cv, txt("poet-saint, 16th century", FI(32), (1570, 770)), INK, k); comp(cv, txt("said to have sung of chilli", FI(30), (1570, 830)), RED, k)
    return cv, 1.0, 960, 540, 0, 0
def s13(t, dur):
    cv = sky((150, 190, 210), (220, 210, 170)); comp(cv, mk(lambda d: d.rectangle([0, 780, W, H], fill=255)), (110, 72, 44))
    for i in range(5):
        x = 260 + i * 350; k = P(t, 0.2 + i * 0.15, 0.6 + i * 0.15)
        comp(cv, mk(lambda d, x=x: d.line([(x, 780), (x, 520)], fill=255, width=10)), STEM, k)
        for j in range(4): chl(cv, x + (j % 2 * 2 - 1) * 60, 600 + j * 40, 0.45, 1.4 + (j % 2) * 0.4, k)
    for i, w in enumerate(["CHEAP", "EASY TO GROW", "FLAVOUR FOR ALL"]): PE(cv, w, (960, 140 + i * 100), t, 0.4 + i * dur * 0.25, 70, (90, 30, 20))
    return cv, 1.0, 960, 540, 0, 0
def s14(t, dur):
    cv = T14.frame(t); PE(cv, "WORLD'S #1 PRODUCER", (960, 130), t, 0.4, 96, (255, 200, 170))
    return cv, 1.0, 960, 540, 0, 0
def s15(t, dur):
    cv = T15.frame(t); lbl(cv, T15, t, "gun", "Guntur, Andhra Pradesh", P(t, 0.6, 1.0), fg=RED, dy=-100)
    PE(cv, "ONE OF ASIA'S BIGGEST CHILLI MARKETS", (960, 120), t, 1.0, 60, PALE)
    return cv, 1.0, 960, 540, 0, 0
def s16(t, dur):
    cv = T16.frame(t); lbl(cv, T16, t, "kas", "Kashmir", P(t, 0.6, 1.0), fg=RED, dy=-100)
    PE(cv, "COLOUR WITHOUT THE BURN", (960, 120), t, 1.2, 74, (255, 190, 170))
    return cv, 1.0, 960, 540, 0, 0
def s17(t, dur):
    cv = T17.frame(t); lbl(cv, T17, t, "ne", "Northeast India", P(t, 0.4, 0.8), fg=RED, dy=-100)
    k = P(t, 1.0, 1.5); card(cv, (1480, 200, 1840, 900), k)
    lvl = P(t, 1.5, dur - 0.8)
    comp(cv, mk(lambda d: d.rectangle([1630, 300, 1690, 800], outline=255, width=4)), INK, k)
    comp(cv, mk(lambda d: d.rectangle([1634, min(795, 800 - 496 * lvl), 1686, 796], fill=255)), lerpc((255, 200, 60), (220, 20, 10), lvl), k)
    comp(cv, txt("1,000,000+", F(36), (1660, 260)), RED, P(t, dur - 1.2, dur - 0.8)); comp(cv, txt("Scoville heat", FI(28), (1660, 850)), INK, k)
    PE(cv, "BHUT JOLOKIA · GHOST PEPPER", (760, 120), t, 0.8, 64, (255, 180, 150))
    return cv, 1.0, 960, 540, 0, 0
def s18(t, dur):
    cv = G18.frame(t); PE(cv, "THE TASTE OF INDIA", (960, 130), t, dur * 0.55, 100, (255, 190, 160))
    return cv, 1.0, 960, 540, 0, 0
def sword(d, x, y, s, a, fill=255):
    c, sn = math.cos(a), math.sin(a); P_ = lambda px, py: (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    d.polygon([P_(0, -12), P_(420, -6), P_(460, 0), P_(420, 6), P_(0, 12)], fill=fill); d.polygon([P_(-20, -50), P_(0, -50), P_(0, 50), P_(-20, 50)], fill=fill); d.line([P_(-20, 0), P_(-110, 0)], fill=fill, width=int(22 * s))
def s19(t, dur):
    cv = sky((30, 20, 26), (8, 6, 8)); blob(cv, 960, 640, 520, (255, 120, 50), 0.25 + 0.05 * math.sin(t * 8))
    comp(cv, mk(lambda d: d.rectangle([0, 760, W, H], fill=255)), (20, 30, 44)); comp(cv, mk(lambda d: caravel(d, 1350, 790 + math.sin(t) * 6, 0.9, cross=False)), (10, 10, 12))
    comp(cv, mk(lambda d: (sword(d, 600, 520, 1.1, -0.7), sword(d, 600, 520, 1.1, -2.44))), (200, 200, 210), P(t, 0.4, 1.0))
    PE(cv, "SPICES STARTED WARS", (960, 150), t, 0.6, 90, (255, 210, 180))
    k = P(t, dur - 4.2, dur - 3.6)
    card(cv, (560, 820, 1360, 980), k); comp(cv, txt("NEXT  ·  Part 5", F(44), (960, 870)), RED, k); comp(cv, txt("The Spice Wars", FI(40), (960, 930)), INK, k)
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
    m.track(IND, 0, S[4] + 0.5, src=50, fin=0.3, fout=1.0, gain=0.85)
    m.track(AME, S[4], min(T, S[4] + 70.0), src=0, fin=1.0, fout=2.0, gain=0.75)
    if T > S[4] + 68: m.track(IND, S[4] + 68, T, src=max(0.0, 97.5 - (T - S[4] - 68)), fin=2.0, fout=2.0, gain=0.85)
    sfx_sizzle(m, 0, D[0] + 0.5, 0.14)
    for i in range(3): m.add(m.boom(10 + i, 1.2), S[1] + i * D[1] / 3, 0.25)
    m.add(m.boom(4, 3.0), S[2] + D[2] * 0.5, 0.45); m.add(m.boom(6, 2.0), S[7] + 1.4, 0.35)
    m.add(m.chime(660, 2), S[11] + D[11] * 0.6, 0.12); sfx_sizzle(m, S[17] + 1.5, D[17] - 1.5, 0.1)
    m.add(m.boom(99, 3.5), S[19] + 0.6, 0.4)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview4.png")); sys.exit()
    music(os.path.join(out, "music4.wav"))
    FILM.write_video(os.path.join(out, "video4.mp4"))
    final = os.path.join(out, "SPICE_Part4_Chilli.mp4")
    FILM.mux(os.path.join(out, "video4.mp4"), os.path.join(out, "music4.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
