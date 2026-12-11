"""The Spice Saga - Part 2: Turmeric & Ginger."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card
from fx import punch, flash
from plate import Plate
from spice_art import pile, grinder, peppercorn, sfx_coin, sfx_drums
from spice_art2 import *  # noqa

AUD = os.path.join(HERE, "part2_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part2_lines.json"), encoding="utf-8"))
LEAD = [0.3] + [0.4] * (len(DUR) - 1); TAIL = 0.45
SD = [round(a + l + TAIL, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
def PE(cv, text, xy, t, t0, size=90, col=PALE, dur=None, kind="serif_b"): punch(cv, text, xy, t, t0, size, col, kind=kind, dur=dur)
F = lambda s: font(s); FI = lambda s: font(s, "serif_i"); HB = lambda s: font(s, "hi_b")
FAR = (29.03, 76.43)
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420"}
T0 = Plate(dict(TER, duration=SD[0], camera=[{"t": 0, "lon": 77.5, "lat": 24.5, "dist": 1.3, "tilt": 40, "head": 0}, {"t": SD[0], "lon": 76.5, "lat": 28.1, "dist": 0.5, "tilt": 52, "head": 8}],
    markers=[{"lat": FAR[0], "lon": FAR[1], "t0": 1.2, "size": 0.035, "beam": 0.07}], labels=[{"id": "far", "lat": FAR[0], "lon": FAR[1]}]), os.path.join(PL, "t_farmana"))
HUBS = [("Erode", 11.34, 77.72), ("Sangli", 16.85, 74.58), ("Nizamabad", 18.67, 78.1)]
T8 = Plate(dict(TER, duration=SD[8], camera=[{"t": 0, "lon": 77.8, "lat": 13.5, "dist": 1.25, "tilt": 38, "head": 4}, {"t": SD[8], "lon": 77.6, "lat": 14.8, "dist": 1.1, "tilt": 42, "head": 10}],
    markers=[{"lat": la, "lon": lo, "t0": 0.4 + i * 0.4, "size": 0.035, "beam": 0.07, "color": "#ffc030"} for i, (_, la, lo) in enumerate(HUBS)],
    labels=[{"id": n, "lat": la, "lon": lo} for n, la, lo in HUBS]), os.path.join(PL, "t_turmeric"))
WORD = [[10.5, 76.5], [37.98, 23.73], [41.9, 12.5], [51.5, -0.13]]
G17 = Plate({"fps": 24, "duration": SD[17], "clouds": 0.45,
    "camera": [{"t": 0, "lat": 25, "lon": 55, "dist": 5.0}, {"t": SD[17], "lat": 42, "lon": 15, "dist": 4.7}],
    "arcs": [{"path": WORD[:2], "t0": 0.5, "t1": 2.0, "height": 0.04}, {"path": WORD[1:3], "t0": 2.2, "t1": 3.4, "height": 0.03}, {"path": WORD[2:], "t0": 3.6, "t1": 5.2, "height": 0.04}],
    "markers": [{"lat": la, "lon": lo, "t0": [0.2, 2.0, 3.4, 5.2][i], "size": 0.06} for i, (la, lo) in enumerate(WORD)],
    "labels": [{"id": f"w{i}", "lat": la, "lon": lo} for i, (la, lo) in enumerate(WORD)]}, os.path.join(PL, "g_ginger"))

def lbl(cv, pl, t, lid, text, k, dy=-70, fg=INK, size=36, f=None):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, (f or F)(size), p[0], p[1] + dy, k, fg=fg)
def sky(top, bot):
    cv = np.empty((H, W, 3), np.float32); cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY; return cv
def kitchen(t, k=1.0):
    cv = sky((70, 40, 24), (26, 14, 8)); blob(cv, 960, 700, 520, (255, 150, 60), 0.25 * k); return cv
def pot_scene(cv, t, x=960, y=700, s=1.2):
    comp(cv, mk(lambda d: flames(d, x, y + 200 * s, s, t)), (255, 140, 40), 0.9)
    comp(cv, mk(lambda d: flames(d, x, y + 200 * s, s * 0.6, t + 3)), (255, 220, 120), 0.8)
    comp(cv, mk(lambda d: pot(d, x, y, s)), CLAY)
    comp(cv, mk(lambda d: d.ellipse([x - 150 * s, y - 100 * s, x + 150 * s, y - 50 * s], fill=255)), (200, 140, 30))
    steam(cv, x, y - 120 * s, t)

# ---------------------------------------------------------------- shots
def s0(t, dur):
    cv = T0.frame(t)
    lbl(cv, T0, t, "far", "Farmana, Haryana", P(t, 1.4, 1.9), fg=RED, dy=-110)
    PE(cv, "4,500 YEARS AGO", (960, 130), t, 0.3, 100, (255, 225, 180))
    return cv, 1.0, 960, 540, 0, 0
def s1(t, dur):
    cv = kitchen(t); pot_scene(cv, t)
    PE(cv, "a Harappan dinner", (960, 140), t, 0.4, 70, (255, 220, 170), kind="serif_i")
    return cv, lerp(1.0, 1.1, lin(t, 0, dur)), 960, 640, 0, 0
def s2(t, dur):
    cv = kitchen(t); pot_scene(cv, t)
    k = P(t, dur * 0.3, dur * 0.45)
    if k > 0: microscope_lens(cv, 960, 560, lerp(900, 380, k), t, k)
    label_box(cv, "microscopic starch grains", F(40), 960, 1000, P(t, dur * 0.5, dur * 0.5 + 0.5))
    PE(cv, "FARMANA", (960, 120), t, 0.2, 70, PALE)
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 560, 0, 0
def s3(t, dur):
    cv = sky((40, 26, 18), (14, 9, 6))
    items = [(lambda d: ginger_root(d, 960, 560, 1.4), TURM, "Turmeric", 0.0, (420, 560)), (lambda d: ginger_root(d, 960, 560, 1.4), GINGER, "Ginger", 0.6, (960, 560)),
             (lambda d: eggplant(d, 960, 560, 1.4), AUBER, "Eggplant", 1.2, (1500, 560))]
    for fn, col, nm, ts, (x, y) in items:
        k = P(t, ts, ts + 0.3)
        comp(cv, mk(fn), col, k, dx=x - 960, dy=y - 560)
        if nm == "Eggplant": comp(cv, mk(lambda d: eggplant_cap(d, 960, 560, 1.4)), LEAF, k, dx=x - 960, dy=y - 560)
        if k > 0: punch(cv, nm.upper(), (x, 820), t, ts, 60, col if nm != "Eggplant" else (190, 140, 220), kind="serif_b")
    return cv, 1.0, 960, 540, 0, 0
def s4(t, dur):
    cv = kitchen(t, 1.4); pot_scene(cv, t, 960, 760, 1.0)
    PE(cv, "ONE OF THE WORLD'S", (960, 150), t, 0.2, 70, PALE)
    PE(cv, "OLDEST CURRIES", (960, 260), t, 0.6, 120, TURM)
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0
def s5(t, dur):
    cv = PAPER.copy()
    comp(cv, mk(lambda d: pile(d, 400, 900, 380, 9, 3, 520)), TURM)
    comp(cv, mk(lambda d: ginger_root(d, 1600, 860, 1.1)), GINGER)
    comp(cv, txt("THE SPICE SAGA", F(120), (980, 380)), INK, 1, (P(t, 0.2, 1.0), "lr"))
    comp(cv, txt("Part 2", FI(54), (980, 500)), INK, P(t, 0.8, 1.2))
    PE(cv, "TURMERIC & GINGER", (980, 610), t, 1.4, 100, RED)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s6(t, dur):
    cv = sky((150, 190, 210), (220, 210, 170))
    comp(cv, mk(lambda d: d.rectangle([0, 700, W, H], fill=255)), (110, 72, 44))
    comp(cv, mk(lambda d: turmeric_plant(d, 900, 700, 1.4, P(t, 0, 1.5))), LEAF)
    comp(cv, mk(lambda d: ginger_root(d, 900, 800, 1.0)), (196, 130, 40), P(t, 1.2, 2.0))
    label_box(cv, "the root  =  turmeric", F(44), 1400, 860, P(t, 1.8, 2.4))
    label_box(cv, "Curcuma longa", FI(38), 1400, 300, P(t, 0.6, 1.1))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 640, 0, 0
def s7(t, dur):
    cv = PAPER.copy(); seg = dur / 4
    steps = [("BOIL", lambda d: pot(d, 0, 0, 0.6)), ("DRY", lambda d: d.ellipse([-80, -80, 80, 80], fill=255)), ("GRIND", lambda d: mortar(d, 0, 0, 0.8)), ("POWDER", lambda d: pile(d, 0, 40, 200, 7, 9, 260))]
    cols = [CLAY, (240, 190, 60), (110, 90, 80), TURM]
    for i, (nm, fn) in enumerate(steps):
        x = 300 + i * 440; k = P(t, i * seg * 0.8, i * seg * 0.8 + 0.4)
        comp(cv, mk(lambda d, fn=fn, x=x: fn(_Shift(d, x, 520))), cols[i], k)
        if k > 0: comp(cv, txt(nm, F(52), (x, 760)), INK, k)
        if 0 < i: comp(cv, mk(lambda d, x=x: arrowhead(d, ppoly(d, [(x - 300, 520), (x - 150, 520)], 1, 8), 26)), INK, k)
    return cv, 1.0, 960, 540, 0, 0
class _Shift:
    def __init__(s, d, x, y): s.d, s.x, s.y = d, x, y
    def _p(s, pts): return [(a + s.x, b + s.y) for a, b in pts]
    def _b(s, b): return [b[0] + s.x, b[1] + s.y, b[2] + s.x, b[3] + s.y]
    def polygon(s, pts, **k): s.d.polygon(s._p(pts), **k)
    def ellipse(s, b, **k): s.d.ellipse(s._b(b), **k)
    def chord(s, b, a0, a1, **k): s.d.chord(s._b(b), a0, a1, **k)
    def rectangle(s, b, **k): s.d.rectangle(s._b(b), **k)
    def line(s, pts, **k): s.d.line(s._p(pts), **k)
def s8(t, dur):
    cv = T8.frame(t)
    for n, _, _ in HUBS: lbl(cv, T8, t, n, n, P(t, 0.6, 1.0), dy=-90)
    k = P(t, 0.8, 1.4)
    card(cv, (1440, 280, 1860, 780), k)
    comp(cv, mk(lambda d: d.ellipse([1500, 330, 1800, 630], fill=255)), (200, 190, 170), k)
    comp(cv, mk(lambda d: pie(d, 1650, 480, 150, 0.75 * P(t, 1.2, 2.6))), TURM, k)
    comp(cv, txt("~75%", F(70), (1650, 690)), RED, P(t, 2.4, 2.8))
    comp(cv, txt("of world turmeric", FI(30), (1650, 745)), INK, P(t, 2.4, 2.8))
    return cv, 1.0, 960, 540, 0, 0
def s9(t, dur):
    cv = sky((60, 30, 40), (20, 10, 14))
    comp(cv, mk(lambda d: d.chord([300, 520, 860, 820], 0, 180, fill=255)), (90, 60, 40)); comp(cv, mk(lambda d: pile(d, 580, 680, 300, 8, 3, 460)), (196, 40, 30))
    comp(cv, mk(lambda d: d.chord([1060, 520, 1620, 820], 0, 180, fill=255)), (90, 60, 40)); comp(cv, mk(lambda d: pile(d, 1340, 680, 300, 8, 5, 460)), TURM)
    comp(cv, txt("SAFFRON", F(56), (580, 900)), (230, 120, 100), P(t, 0.4, 0.9)); comp(cv, txt("most expensive spice", FI(32), (580, 960)), PALE, P(t, 0.6, 1.1))
    comp(cv, txt("“INDIAN SAFFRON”", F(56), (1340, 900)), TURM, P(t, 1.6, 2.1)); comp(cv, txt("turmeric, in medieval Europe", FI(32), (1340, 960)), PALE, P(t, 1.8, 2.3))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
def s10(t, dur):
    cv = sky((120, 80, 20), (60, 34, 8)); blob(cv, 960, 540, 520, (255, 200, 80), 0.35)
    comp(cv, mk(lambda d: pile(d, 960, 820, 500, 8, 11, 700)), TURM)
    PE(cv, "NEVER JUST FOOD", (960, 300), t, 0.4, 120, (255, 245, 220))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 540, 0, 0
def s11(t, dur):
    seg = dur / 4; i = min(3, int(t / seg)); u = t - i * seg
    cv = sky([(40, 60, 40), (60, 40, 40), (40, 30, 50), (120, 60, 20)][i], (16, 12, 10))
    if i == 0: comp(cv, mk(lambda d: mortar(d, 960, 600, 1.4)), (120, 100, 85)); comp(cv, mk(lambda d: pile(d, 960, 620, 120, 7, 2, 220)), TURM)
    if i == 1: comp(cv, mk(lambda d: d.rounded_rectangle([700, 480, 1220, 640], radius=40, fill=255)), (230, 220, 200)); comp(cv, mk(lambda d: d.rectangle([880, 500, 1040, 620], fill=255)), TURM)
    if i == 2:
        comp(cv, mk(lambda d: diya(d, 960, 640, 1.6)), CLAY); comp(cv, mk(lambda d: flame_small(d, 1180, 610, 1.6, t)), (255, 190, 80)); blob(cv, 1180, 520, 80, (255, 200, 90), 0.5)
    if i == 3: comp(cv, mk(lambda d: hands(d, 960, 720, 1.3)), TURM)
    names = ["AYURVEDA", "HEALING WOUNDS", "PRAYERS", "HALDI CEREMONY"]
    punch(cv, names[i], (960, 160), t, i * seg, 90, PALE, kind="serif_b")
    flash(cv, t, i * seg, 0.08)
    return cv, lerp(1.0, 1.06, u / seg), 960, 560, 0, 0
def s12(t, dur):
    cv = sky((20, 20, 30), (6, 6, 10))
    PE(cv, "1995", (960, 480), t, 0.3, 260, (240, 240, 250))
    PE(cv, "ancient knowledge, put to the test", (960, 680), t, 1.4, 54, PALE, kind="serif_i")
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 540, 0, 0
DOC = (240, 236, 226)
def doc_left(cv, t, k):
    comp(cv, mk(lambda d: patent_doc(d, 200, 170, 1.0)), (30, 30, 30), 0.3 * k, dx=10, dy=10)
    comp(cv, mk(lambda d: patent_doc(d, 200, 170, 1.0)), DOC, k)
    comp(cv, txt("UNITED STATES PATENT", F(34), (480, 230)), (20, 30, 70), k)
    comp(cv, txt("No. 5,401,504  ·  1995", F(30), (480, 280)), INK, k)
    comp(cv, txt("Use of turmeric in wound healing", FI(28), (480, 340)), INK, k)
    comp(cv, mk(lambda d: [d.line([(250, y), (710, y)], fill=255, width=4) for y in range(400, 860, 34)]), (150, 150, 150), k)
def leaves_right(cv, t, k):
    comp(cv, mk(lambda d: palm_leaves(d, 1080, 260, 1.0)), (200, 160, 90), k)
    comp(cv, mk(lambda d: [d.line([(1110, 260 + i * 70 + 26), (1690, 260 + i * 70 + 26)], fill=255, width=3) for i in range(5)]), (110, 70, 30), 0.5 * k)
    comp(cv, txt("हरिद्रा", HB(70), (1400, 330)), (90, 50, 20), k)
    comp(cv, txt("ancient Indian texts", FI(34), (1400, 680)), PALE, k)
def s13(t, dur):
    cv = sky((24, 26, 34), (10, 10, 14)); doc_left(cv, t, P(t, 0.2, 0.7))
    label_box(cv, "patent granted", F(40), 1350, 520, P(t, 1.5, 2.0), fg=RED)
    return cv, 1.0, 960, 540, 0, 0
def s14(t, dur):
    cv = sky((24, 26, 34), (10, 10, 14)); doc_left(cv, t, 1); leaves_right(cv, t, P(t, 0.3, 0.9))
    PE(cv, "CSIR, INDIA FIGHTS BACK", (1400, 160), t, 1.0, 54, TURM)
    comp(cv, mk(lambda d: d.line([(960, 120), (960, 980)], fill=255, width=4)), PALE, 0.4)
    return cv, 1.0, 960, 540, 0, 0
def s15(t, dur):
    cv = sky((24, 26, 34), (10, 10, 14)); doc_left(cv, t, 1); leaves_right(cv, t, 1)
    k = P(t, 0.8, 1.0)
    if k > 0:
        s = lerp(1.6, 1.0, k)
        comp(cv, mk(lambda d: stamp(d, 480, 560, 460 * s, 150 * s, -0.25)), (200, 20, 20), k)
        comp(cv, txt("REVOKED", F(int(96 * s)), (480, 560)), (200, 20, 20), k)
    flash(cv, t, 1.0, 0.15, (255, 230, 220))
    PE(cv, "1997", (480, 820), t, 1.4, 90, (255, 120, 100))
    PE(cv, "INDIA WINS", (1400, 820), t, dur * 0.6, 84, TURM)
    sh = 10 * (1 - P(t, 1.0, 1.4)) if t > 1.0 else 0
    return cv, 1.02, 960, 540, sh * math.sin(t * 90), sh * math.cos(t * 70)
def s16(t, dur):
    cv = PAPER.copy()
    PE(cv, "शृङ्गवेर", (960, 300), t, 0.6, 150, RED, kind="hi_b")
    comp(cv, txt("shringavera", FI(60), (960, 440)), INK, P(t, 1.4, 1.9))
    comp(cv, mk(lambda d: ginger_root(d, 960, 760, 1.6)), GINGER, P(t, 2.4, 3.0))
    label_box(cv, "the horn-shaped root", F(40), 1460, 760, P(t, 3.0, 3.5))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0
WORDS = [("शृङ्गवेर", 0.2, "hi"), ("zingiberi", 2.0, "Greece"), ("zingiber", 3.4, "Rome"), ("GINGER", 5.2, "England")]
def s17(t, dur):
    cv = G17.frame(t)
    for i, (w, ts, place) in enumerate(WORDS):
        p = G17.pos(t, f"w{i}")
        if p and 40 < p[0] < W - 40:
            f = HB(40) if i == 0 else (F(40) if i == 3 else FI(40))
            dy = [-70, -120, 70, -70][i]; dx = [0, 60, -60, 0][i]
            label_box(cv, w, f, p[0] + dx, p[1] + dy, P(t, ts, ts + 0.4), fg=RED if i == 3 else INK)
    return cv, 1.0, 960, 540, 0, 0
def s18(t, dur):
    cv = sky((60, 36, 22), (24, 14, 8))
    rng = random.Random(6)
    for i in range(7):
        st = rng.uniform(0, dur * 0.6); u = max(0.0, t - st); x = 260 + i * 240; y = min(-150 + u * u * 700, 760 + rng.uniform(-40, 40))
        if t >= st:
            comp(cv, mk(lambda d, x=x, y=y: gingerbread(d, x, y, 0.85)), (176, 104, 46))
            comp(cv, mk(lambda d, x=x, y=y: [d.ellipse([x - 9, y - 90 + j * 40, x + 9, y - 72 + j * 40], fill=255) for j in range(3)]), (250, 240, 230))
    PE(cv, "GINGERBREAD", (960, 160), t, dur * 0.55, 100, (255, 220, 170))
    return cv, 1.0, 960, 540, 0, 0
def s19(t, dur):
    cv = PAPER.copy()
    for i in range(9):
        a = i * 0.7; x, y = 480 + (i % 3) * 140, 450 + (i // 3) * 110
        comp(cv, mk(lambda d, x=x, y=y, a=a: cardamom(d, x, y, 1.3, a)), (110, 150, 70), P(t, 0.2 + i * 0.1, 0.5 + i * 0.1))
    PE(cv, "the Queen of Spices", (1300, 400), t, 1.0, 72, INK, kind="serif_i")
    k = P(t, dur - 4.0, dur - 3.4)
    card(cv, (900, 620, 1700, 780), k)
    comp(cv, txt("NEXT  ·  Part 3", F(44), (1300, 670)), RED, k)
    comp(cv, txt("Cardamom", FI(40), (1300, 730)), INK, k)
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
    m.track(AME, 0, S[12] + 0.3, src=0, fin=0.5, fout=1.0, gain=0.75)                     # earthy intro (banjo + throat)
    m.track(IND, S[12], S[15] + D[15], src=20, fin=0.5, fout=1.5, gain=0.95)               # serious legal battle
    m.track(AME, S[16] - 0.5, T, src=max(0.0, 70.0 - (T - S[16] + 0.5)), fin=1.5, fout=2.0, gain=0.75)
    sfx_sizzle(m, S[1], D[1] + D[2], 0.12)
    m.add(m.chime(660, 1.5), S[3] + 0.0, 0.1); m.add(m.chime(740, 1.5), S[3] + 0.6, 0.1); m.add(m.chime(830, 1.5), S[3] + 1.2, 0.1)
    sfx_shehnai(m, S[11] + 3 * D[11] / 4, D[11] / 4 + 0.6, 0.1); sfx_dholak(m, S[11] + 3 * D[11] / 4, D[11] / 4 + 0.3, 0.22)
    m.add(m.boom(5, 3.0), S[12] + 0.3, 0.4)
    sfx_stamp(m, S[15] + 1.0, 0.7); sfx_triumph(m, S[15] + D[15] * 0.6, 0.18)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview2.png")); sys.exit()
    music(os.path.join(out, "music2.wav"))
    FILM.write_video(os.path.join(out, "video2.mp4"))
    final = os.path.join(out, "SPICE_Part2_Turmeric_Ginger.mp4")
    FILM.mux(os.path.join(out, "video2.mp4"), os.path.join(out, "music2.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
