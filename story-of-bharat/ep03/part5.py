"""The Spice Saga - Part 5: The Spice Wars (Colachel 1741)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card, map_base
from geo import Flat
from fx import punch, flash
from plate import Plate
from spice_art import pile, caravel, dhow, waves, palm, soldier_spear, sfx_drums, sfx_waves, sfx_coin
from spice_art2 import cardamom, TURM, sfx_stamp, sfx_triumph
from spice_art3 import chilli, chilli_stem, CHILLI

AUD = os.path.join(HERE, "part5_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part5_lines.json"), encoding="utf-8"))
LEAD = [0.3] + [0.4] * (len(DUR) - 1); TAIL = 0.45
SD = [round(a + l + TAIL, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
def PE(cv, text, xy, t, t0, size=90, col=PALE, dur=None, kind="serif_b"): punch(cv, text, xy, t, t0, size, col, kind=kind, dur=dur)
F = lambda s: font(s); FI = lambda s: font(s, "serif_i")
DUTCH = (230, 120, 30); TRAV = (190, 30, 30)
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.9, "bg": "#0b2a46"}
COCHIN = (9.96, 76.24); GOA = (15.5, 73.8); COL = (8.17, 77.26); PADMA = (8.25, 77.33)
G4 = Plate({"fps": 24, "duration": SD[4], "clouds": 0.5, "camera": [{"t": 0, "lat": 0, "lon": 55, "dist": 4.8}, {"t": SD[4], "lat": 10, "lon": 70, "dist": 4.2}],
    "arcs": [{"path": [[-15, 41], [-3, 40], [5, 55], [11, 75.5]], "t0": 0.3, "t1": SD[4] - 0.8, "height": 0.02, "color": "#ff5040"}], "labels": []}, os.path.join(PL, "g_portuguese"))
T5 = Plate(dict(TER, duration=SD[5], camera=[{"t": 0, "lon": 75.2, "lat": 10.5, "dist": 1.3, "tilt": 45, "head": -55}, {"t": SD[5], "lon": 74.8, "lat": 13.0, "dist": 1.2, "tilt": 48, "head": -45}],
    markers=[{"lat": COCHIN[0], "lon": COCHIN[1], "t0": 0.4, "size": 0.035, "beam": 0.07, "color": "#ff5040"}, {"lat": GOA[0], "lon": GOA[1], "t0": SD[5] * 0.5, "size": 0.035, "beam": 0.07, "color": "#ff5040"}],
    labels=[{"id": "co", "lat": COCHIN[0], "lon": COCHIN[1]}, {"id": "goa", "lat": GOA[0], "lon": GOA[1]}]), os.path.join(PL, "t_forts"))
T9 = Plate(dict(TER, duration=SD[9], camera=[{"t": 0, "lon": 76.0, "lat": 9.0, "dist": 0.7, "tilt": 52, "head": -40}, {"t": SD[9], "lon": 76.2, "lat": 9.5, "dist": 0.5, "tilt": 56, "head": -25}],
    markers=[{"lat": COCHIN[0], "lon": COCHIN[1], "t0": 0.4, "size": 0.035, "beam": 0.07, "color": "#ffa030"}], labels=[{"id": "co", "lat": COCHIN[0], "lon": COCHIN[1]}]), os.path.join(PL, "t_cochin"))
T10 = Plate(dict(TER, duration=SD[10], camera=[{"t": 0, "lon": 77.0, "lat": 7.2, "dist": 0.8, "tilt": 50, "head": 10}, {"t": SD[10], "lon": 77.2, "lat": 7.7, "dist": 0.6, "tilt": 54, "head": 25}],
    markers=[{"lat": PADMA[0], "lon": PADMA[1], "t0": 0.4, "size": 0.035, "beam": 0.07, "color": "#ff3030"}], labels=[{"id": "tr", "lat": PADMA[0], "lon": PADMA[1]}]), os.path.join(PL, "t_travancore"))
T13 = Plate(dict(TER, duration=SD[13], camera=[{"t": 0, "lon": 77.5, "lat": 6.9, "dist": 0.55, "tilt": 55, "head": 30}, {"t": SD[13], "lon": 77.3, "lat": 7.6, "dist": 0.38, "tilt": 58, "head": 45}],
    markers=[{"lat": COL[0], "lon": COL[1], "t0": 0.3, "size": 0.04, "beam": 0.08, "color": "#ff3030"}], labels=[{"id": "col", "lat": COL[0], "lon": COL[1]}]), os.path.join(PL, "t_colachel"))
FLI = Flat(80.5, 22.5, 30); BASEI = map_base(FLI)
_l = FLI.land(0); LANDM = np.zeros((H, W), np.float32); LANDM[_l.y:_l.y + _l.a.shape[0], _l.x:_l.x + _l.a.shape[1]] = _l.a / 255
YY, XX = np.ogrid[0:H, 0:W]

def lbl(cv, pl, t, lid, text, k, dy=-90, fg=INK, size=38):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, F(size), p[0], p[1] + dy, k, fg=fg)
def sky(top, bot):
    cv = np.empty((H, W, 3), np.float32); cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY; return cv
def conch(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-150, 20), S(-60, -90), S(60, -110), S(150, -40), S(120, 40), S(30, 70), S(-80, 60)], fill=fill)
    for k in range(3): d.arc([*S(-40 + k * 20, -80 + k * 15), *S(120 - k * 20, 40 - k * 15)], 200, 340, fill=0, width=max(2, int(6 * s)))
def king(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-80, 0), S(80, 0), S(60, -260), S(-60, -260)], fill=fill); d.ellipse([*S(-38, -340), *S(38, -264)], fill=fill)
    d.polygon([S(-44, -330), S(44, -330), S(30, -390), S(0, -420), S(-30, -390)], fill=fill)
    d.line([S(60, -220), S(160, -340)], fill=fill, width=int(10 * s)); d.line([S(140, -300), S(250, -470)], fill=fill, width=int(8 * s))
def tricorn(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-110, 0), S(110, 0), S(90, -240), S(-90, -240)], fill=fill); d.ellipse([*S(-40, -330), *S(40, -250)], fill=fill)
    d.polygon([S(-80, -320), S(80, -320), S(50, -370), S(0, -350), S(-50, -370)], fill=fill)
def obelisk(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-50, 0), S(50, 0), S(30, -460), S(0, -520), S(-30, -460)], fill=fill); d.rectangle([*S(-90, -10), *S(90, 30)], fill=fill)
def masala_dabba(cv, cx, cy, r, t, k):
    comp(cv, mk(lambda d: d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=255)), (190, 195, 200), k)
    comp(cv, mk(lambda d: d.ellipse([cx - r * 0.94, cy - r * 0.56, cx + r * 0.94, cy + r * 0.56], fill=255)), (150, 155, 160), k)
    cols = [(46, 34, 28), TURM, (206, 170, 110), (120, 160, 70), CHILLI, (200, 120, 60), (150, 40, 30)]
    pos = [(0, 0)] + [(math.cos(a) * r * 0.6, math.sin(a) * r * 0.34) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
    for i, ((px, py), c) in enumerate(zip(pos, cols)):
        kk = k * P(t, 0.3 + i * 0.25, 0.6 + i * 0.25); rr = r * 0.22
        comp(cv, mk(lambda d, px=px, py=py: d.ellipse([cx + px - rr, cy + py - rr * 0.6, cx + px + rr, cy + py + rr * 0.6], fill=255)), (120, 125, 130), kk)
        comp(cv, mk(lambda d, px=px, py=py: d.ellipse([cx + px - rr * 0.85, cy + py - rr * 0.5, cx + px + rr * 0.85, cy + py + rr * 0.5], fill=255)), c, kk)

def s0(t, dur):
    cv = sky((40, 40, 70), (230, 140, 90)); blob(cv, 700, 600, 140, (255, 220, 160), 0.8)
    waves(cv, t, 650, (40, 60, 80), 8, 1.0, 0.8)
    for i in range(3): comp(cv, mk(lambda d, i=i: caravel(d, 300 + i * 260, 640 + i * 10 + math.sin(t + i) * 5, 0.42, cross=False)), (14, 14, 16))
    comp(cv, mk(lambda d: d.polygon([(900, 760), (1300, 700), (W, 690), (W, H), (900, H)], fill=255)), (180, 150, 110))
    comp(cv, mk(lambda d: [palm(d, x, 720, 0.55, 0.1, t=t) for x in (1700, 1820)]), (20, 24, 20))
    comp(cv, mk(lambda d: [soldier_spear(d, 1100 + i * 70, 860 + (i % 2) * 20, 0.9, ph=0) for i in range(8)]), (24, 14, 12))
    PE(cv, "AUGUST 1741", (960, 130), t, 0.3, 120, (255, 235, 210))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 560, 0, 0
def s1(t, dur):
    cv = sky((30, 24, 30), (10, 8, 10))
    comp(cv, mk(lambda d: d.rectangle([0, 0, W // 2, H], fill=255)), (60, 34, 14), 0.5)
    comp(cv, txt("VOC", F(200), (480, 470)), DUTCH, P(t, 0.2, 0.7)); comp(cv, txt("Dutch East India Company", FI(40), (480, 620)), PALE, P(t, 0.5, 1.0))
    comp(cv, txt("richest company on Earth", F(36), (480, 690)), (255, 200, 120), P(t, 1.2, 1.7))
    comp(cv, mk(lambda d: conch(d, 1440, 460, 1.4)), (240, 230, 210), P(t, dur * 0.55, dur * 0.55 + 0.5))
    comp(cv, txt("Travancore", F(70), (1440, 640)), TRAV, P(t, dur * 0.6, dur * 0.6 + 0.4))
    PE(cv, "VS", (960, 470), t, dur * 0.5, 120, (255, 255, 255))
    return cv, 1.0, 960, 540, 0, 0
def s2(t, dur):
    cv = sky((60, 30, 14), (20, 10, 4)); comp(cv, mk(lambda d: pile(d, 960, 860, 400, 13, 6, 900)), (96, 68, 50))
    PE(cv, "SPICES", (960, 360), t, dur * 0.55, 170, (255, 200, 120))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 560, 0, 0
def s3(t, dur):
    cv = PAPER.copy()
    comp(cv, txt("THE SPICE SAGA", F(120), (960, 380)), INK, 1, (P(t, 0.2, 1.0), "lr"))
    comp(cv, txt("Part 5", FI(54), (960, 500)), INK, P(t, 0.6, 1.0)); PE(cv, "THE SPICE WARS", (960, 620), t, 1.2, 120, RED)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s4(t, dur):
    cv = G4.frame(t); PE(cv, "THEY CAME TO CONTROL", (960, 130), t, dur * 0.5, 90, (255, 190, 170)); return cv, 1.0, 960, 540, 0, 0
def s5(t, dur):
    cv = T5.frame(t); lbl(cv, T5, t, "co", "Cochin fort", P(t, 0.5, 0.9), fg=RED); lbl(cv, T5, t, "goa", "Goa · 1510", P(t, dur * 0.55, dur * 0.55 + 0.4), fg=RED)
    return cv, 1.0, 960, 540, 0, 0
def s6(t, dur):
    cv = sky((60, 90, 120), (150, 170, 180)); waves(cv, t, 700, (40, 70, 100), 10, 1.0, 1.0)
    comp(cv, mk(lambda d: dhow(d, 1300, 740 + math.sin(t) * 6, 1.1)), (60, 40, 30)); comp(cv, mk(lambda d: caravel(d, 520, 740 + math.sin(t + 1) * 6, 0.9)), (20, 18, 18))
    k = P(t, dur * 0.4, dur * 0.4 + 0.5)
    card(cv, (760, 160, 1160, 420), k); comp(cv, txt("CARTAZ", F(56), (960, 230)), RED, k); comp(cv, txt("Portuguese pass", FI(34), (960, 300)), INK, k); comp(cv, txt("no pass = attack", F(30), (960, 360)), INK, k)
    return cv, 1.0, 960, 540, 0, 0
def s7(t, dur):
    cv = sky((30, 30, 40), (10, 10, 14))
    k1, k2 = P(t, 0.4, 0.9), P(t, dur * 0.55, dur * 0.55 + 0.5)
    comp(cv, mk(lambda d: [d.rectangle([260, 300 + i * 40, 860, 320 + i * 40], fill=255) for i in range(0, 9, 2)]), (200, 40, 40), k1)
    comp(cv, mk(lambda d: d.rectangle([260, 300, 500, 460], fill=255)), (240, 240, 240), k1)
    comp(cv, txt("English East India Company", F(40), (560, 720)), PALE, k1); PE(cv, "1600", (560, 820), t, 0.6, 90, (255, 200, 170))
    comp(cv, txt("VOC", F(180), (1360, 450)), DUTCH, k2); comp(cv, txt("Dutch East India Company", F(40), (1360, 720)), PALE, k2); PE(cv, "1602", (1360, 820), t, dur * 0.6, 90, DUTCH)
    return cv, 1.0, 960, 540, 0, 0
def s8(t, dur):
    cv = sky((50, 40, 40), (16, 12, 12)); waves(cv, t, 760, (30, 40, 56), 8, 1.0, 1.0)
    for i in range(5): comp(cv, mk(lambda d, i=i: caravel(d, 200 + i * 380, 790 + math.sin(t + i) * 5, 0.6 + (i % 2) * 0.1, cross=False)), (12, 12, 14))
    for i, w in enumerate(["ARMIES", "WARSHIPS", "THE POWER TO WAGE WAR"]): PE(cv, w, (960, 140 + i * 95), t, 0.4 + i * 0.9, 70 if i < 2 else 60, (255, 200, 170))
    return cv, 1.0, 960, 540, 0, 0
def s9(t, dur):
    cv = T9.frame(t); lbl(cv, T9, t, "co", "Cochin", P(t, 0.5, 0.9), fg=DUTCH)
    PE(cv, "1663 · DUTCH TAKE COCHIN", (960, 120), t, 0.4, 80, (255, 200, 150)); return cv, 1.0, 960, 540, 0, 0
def s10(t, dur):
    cv = T10.frame(t); lbl(cv, T10, t, "tr", "Travancore", P(t, 0.5, 0.9), fg=TRAV)
    k = P(t, 1.0, 1.5); card(cv, (1400, 220, 1840, 880), k)
    comp(cv, mk(lambda d: king(d, 1600, 760, 1.0)), (40, 24, 20), k); comp(cv, txt("Marthanda Varma", F(36), (1620, 820)), INK, k)
    return cv, 1.0, 960, 540, 0, 0
def s11(t, dur):
    cv = sky((40, 30, 26), (14, 10, 8)); comp(cv, mk(lambda d: pile(d, 560, 820, 220, 13, 8, 500)), (96, 68, 50))
    comp(cv, mk(lambda d: caravel(d, 1400, 760, 0.9, cross=False)), (12, 12, 14)); blob(cv, 1180, 680, 54, (255, 200, 120), 0.6 * (0.5 + 0.5 * math.sin(t * 6)))
    PE(cv, "THE DUTCH THREATENED WAR", (960, 160), t, dur * 0.45, 76, (255, 150, 120)); return cv, 1.0, 960, 540, 0, 0
def s12(t, dur):
    cv = PAPER.copy(); k = P(t, 0.3, 0.8)
    comp(cv, txt("according to legend", FI(40), (960, 220)), INK, k)
    comp(cv, txt("“I am thinking of", F(70), (960, 400)), INK, P(t, 0.8, 1.4)); comp(cv, txt("invading Europe one day.”", F(70), (960, 500)), RED, P(t, 1.6, 2.2))
    comp(cv, txt("— Marthanda Varma (as the story goes)", FI(34), (960, 620)), INK, P(t, 2.6, 3.0))
    return cv, lerp(1.0, 1.04, lin(t, 0, dur)), 960, 540, 0, 0
def s13(t, dur):
    cv = T13.frame(t); lbl(cv, T13, t, "col", "Colachel", P(t, 0.4, 0.8), fg=TRAV, dy=-110)
    PE(cv, "COLACHEL · 1741", (960, 120), t, 0.3, 100, (255, 210, 180)); return cv, 1.0, 960, 540, 0, 0
def s14(t, dur):
    cv = PAPER * np.array([0.92, 0.9, 0.86], np.float32)
    comp(cv, mk(lambda d: d.polygon([(0, 700), (500, 640), (1100, 700), (1500, 660), (W, 690), (W, H), (0, H)], fill=255)), (90, 130, 160))
    comp(cv, mk(lambda d: d.ellipse([820, 380, 1100, 560], fill=255)), DUTCH, 0.85); comp(cv, txt("DUTCH", F(40), (960, 470)), (40, 20, 0))
    k = P(t, 0.3, dur * 0.6); r = lerp(420, 200, k)
    for a in np.linspace(0, math.pi, 7):
        sx, sy = 960 - math.cos(a) * (r + 160), 470 - math.sin(a) * (r * 0.6 + 100); ex, ey = 960 - math.cos(a) * (r + 10), 470 - math.sin(a) * (r * 0.6 - 30)
        comp(cv, mk(lambda d, sx=sx, sy=sy, ex=ex, ey=ey: arrowhead(d, ppoly(d, [(sx, sy), (ex, ey)], 1, 14), 30)), TRAV, P(t, 0.3, 0.8))
    comp(cv, mk(lambda d: caravel(d, 1500, 860, 0.5, cross=False)), (40, 40, 44), 1 - 0.6 * P(t, dur * 0.5, dur * 0.7))
    kk = P(t, dur * 0.55, dur * 0.6)
    if kk > 0: comp(cv, mk(lambda d: (d.line([(1400, 740), (1600, 900)], fill=255, width=16), d.line([(1600, 740), (1400, 900)], fill=255, width=16))), TRAV, kk)
    comp(cv, txt("supplies cut off", FI(36), (1500, 960)), INK, kk)
    PE(cv, "SURRENDER", (960, 160), t, dur * 0.78, 100, TRAV)
    return cv, 1.0, 960, 540, 0, 0
def s15(t, dur):
    cv = sky((70, 40, 30), (20, 12, 10)); blob(cv, 960, 620, 420, (255, 190, 120), 0.3)
    comp(cv, mk(lambda d: obelisk(d, 960, 960, 1.2)), (200, 190, 170)); label_box(cv, "Colachel victory pillar", FI(36), 960, 1010, P(t, 1.0, 1.5))
    PE(cv, "ONE OF THE FIRST", (960, 160), t, 0.4, 90, (255, 230, 200)); PE(cv, "ASIA DEFEATS EUROPE", (960, 280), t, 1.6, 70, (255, 190, 140))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0
def s16(t, dur):
    cv = sky((30, 26, 30), (10, 8, 10)); k = P(t, dur * 0.55, dur * 0.75)
    comp(cv, mk(lambda d: tricorn(d, 960, 880, 1.7)), lerpc(DUTCH, TRAV, k))
    comp(cv, txt("Eustachius De Lannoy", F(56), (960, 200)), PALE, P(t, 0.4, 0.9))
    PE(cv, "SWITCHED SIDES", (960, 320), t, dur * 0.6, 84, (255, 160, 140)); flash(cv, t, dur * 0.6, 0.1)
    return cv, 1.0, 960, 560, 0, 0
def s17(t, dur):
    cv = sky((120, 150, 170), (200, 190, 160))
    def fort(d):
        d.rectangle([300, 600, 1620, 900], fill=255); x = 300
        while x < 1620: d.rectangle([x, 560, x + 50, 600], fill=255); x += 90
        d.rectangle([860, 420, 1060, 600], fill=255); d.polygon([(840, 420), (960, 330), (1080, 420)], fill=255); d.rectangle([950, 260, 970, 330], fill=255); d.rectangle([930, 280, 990, 296], fill=255)
    comp(cv, mk(fort), (110, 84, 64)); comp(cv, mk(lambda d: d.rectangle([0, 900, W, H], fill=255)), (80, 110, 60))
    label_box(cv, "Udayagiri Fort", F(44), 960, 160, P(t, 0.3, 0.8)); comp(cv, txt("trained Travancore's army for decades", FI(36), (960, 990)), (40, 30, 20), P(t, 1.0, 1.5))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s18(t, dur):
    cv = BASEI.copy(); r = lerp(0, 1200, P(t, 0.4, dur - 0.5))
    a = np.zeros((H, W), np.float32)
    for lat, lon in ((22.57, 88.36), (13.08, 80.27), (19.08, 72.88)):
        x, y = FLI.P(lon, lat); a = np.maximum(a, np.clip((r * 0.6 - np.sqrt((XX - x) ** 2 + (YY - y) ** 2)) / 80, 0, 1))
    comp_a(cv, (a * LANDM * 0.5).astype(np.float32), 0, 0, (200, 30, 30))
    PE(cv, "THE ENGLISH COMPANY", (960, 130), t, 0.3, 90, INK)
    label_box(cv, "Plassey 1757  ·  Crown rule 1858", F(36), 960, 1000, P(t, dur * 0.6, dur * 0.6 + 0.5))
    return cv, 1.0, 960, 540, 0, 0
def s19(t, dur):
    cv = sky((80, 50, 30), (24, 14, 8)); blob(cv, 960, 600, 460, (255, 200, 140), 0.25)
    masala_dabba(cv, 960, 640, 520, t, 1)
    PE(cv, "THOUSANDS OF YEARS OF HISTORY", (960, 140), t, dur * 0.65, 64, (255, 230, 200))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 600, 0, 0
def s20(t, dur):
    cv = PAPER.copy()
    comp(cv, txt("THE SPICE SAGA", F(130), (960, 360)), INK, 1, (P(t, 0.2, 1.0), "lr"))
    PE(cv, "Which story should we tell next?", (960, 540), t, 1.2, 62, RED, kind="serif_i")
    k = P(t, 2.4, 3.0); card(cv, (660, 680, 1260, 820), k); comp(cv, txt("Comment below  ↓", F(48), (960, 750)), INK, k)
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.04, lin(t, 0, dur)), 960, 540, 0, 0

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20]
FILM = Film(SHOTS, DUR, lead=0.4, tail=TAIL, first_lead=0.3, xf=0.3)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts; T = FILM.total; D = FILM.durs
    BG = os.path.join(HERE, "..", "bgMusic")
    IND = os.path.join(BG, "stereo_color-indian-cinematic-484488.mp3")
    AME = os.path.join(BG, "luminewave-american-history-banjo-and-indian-throat-version-621137.mp3")
    m.track(IND, 0, S[4] + 0.5, src=10, fin=0.5, fout=1.0, gain=0.85)
    m.track(AME, S[4], S[13] + 0.3, src=0, fin=1.0, fout=1.0, gain=0.7)
    m.track(IND, S[13], S[16] + 0.5, src=40, fin=0.3, fout=1.0, gain=0.95)
    m.track(AME, S[16], T, src=max(0.0, 70.0 - (T - S[16])), fin=1.0, fout=2.0, gain=0.75)
    sfx_waves(m, 0, D[0] + 1, 0.12); sfx_drums(m, S[0] + 1.0, D[0] - 1.0, 0.25)
    m.add(m.boom(3, 2.0), S[1] + D[1] * 0.5, 0.4); sfx_coin(m, S[1] + 1.2, 0.15)
    for k in range(3): m.add(m.boom(10 + k, 2.0), S[8] + 0.4 + k * 0.9, 0.3)
    m.add(m.boom(20, 2.5), S[11] + 1.0, 0.3)
    sfx_drums(m, S[13], D[13] + D[14], 0.4); m.add(m.boom(30, 3.0), S[14] + D[14] * 0.78, 0.45)
    sfx_triumph(m, S[15] + 0.4, 0.18); m.add(m.chime(660, 2), S[16] + D[16] * 0.6, 0.12)
    m.add(m.chime(550, 2.5), S[19] + D[19] * 0.65, 0.12); m.add(m.boom(99, 3.5), S[20] + 0.4, 0.3)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview5.png")); sys.exit()
    music(os.path.join(out, "music5.wav"))
    FILM.write_video(os.path.join(out, "video5.mp4"))
    final = os.path.join(out, "SPICE_Part5_The_Spice_Wars.mp4")
    FILM.mux(os.path.join(out, "video5.mp4"), os.path.join(out, "music5.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
