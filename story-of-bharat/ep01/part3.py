"""Story of Bharat - Ep1 Part3: The Collision (India meets Asia -> Himalaya -> Shaligram answer -> today -> rivers)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from geo import Flat, Globe
from kit import *   # noqa

AUD = os.path.join(HERE, "part3_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part3_lines.json"), encoding="utf-8"))
F_LBL, F_LBL_S, F_IT, F_TT = font(46), font(34, "serif"), font(30, "serif_i"), font(78)
G = Globe(440)
SEA = (60, 110, 150)

def ammonite(d, cx, cy, r, fill=255):
    b = 0.19; pts = []
    for i in range(160):
        th = i / 160 * 4.2 * math.pi; rr = r * math.exp(b * (th - 4.2 * math.pi))
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    d.line(pts, fill=fill, width=max(2, int(r * 0.12)), joint="curve")

def peaks(fl, pts, scale=1.0, seed=4):
    rng = random.Random(seed)
    def f(d):
        for (la, lo), (la2, lo2) in zip(pts, pts[1:]):
            for k in range(4):
                u = k / 4; lat = la + (la2 - la) * u + rng.uniform(-0.4, 0.6); lon = lo + (lo2 - lo) * u + rng.uniform(-0.3, 0.3)
                x, y = fl.P(lon, lat); s = rng.uniform(16, 30) * scale
                if s > 1: d.polygon([(x - s, y), (x, y - s * 1.2), (x + s, y)], fill=255)
    return mk(f)
HIM = [(35.5, 74.5), (34, 77), (32.6, 78.6), (31.1, 79.6), (30.1, 81.0), (29.2, 83.0), (28.4, 85.0), (28.0, 87.0),
       (27.9, 89.0), (28.0, 91.0), (28.2, 93.0), (28.6, 95.0), (28.8, 97.0)]

# ================================================================ S0: approach + contact (60 -> 46 Ma)
def shot0(t, dur):
    cv = space(t)
    Ma = lerp(60, 46, lin(t, 0, dur)); lat0, lon0 = lerp(5, 18, lin(t, 0, dur)), lerp(72, 80, lin(t, 0, dur))
    paint_globe(cv, G, Ma, lat0, lon0, india_glow=0.4)
    date_counter(cv, Ma)
    c = place(G, Ma, 501, lat0, lon0)
    if c:
        label_box(cv, "India", F_LBL, c[0] + 90, c[1] + 20, P(t, 0.3, 1.0), fg=RED)
        tip = (c[0], c[1] - 150)
        k = P(t, 6.0, 7.0)
        if k > 0:
            blob(cv, *tip, lerp(40, 220, k), (255, 170, 90), 0.8 * (1 - 0.5 * P(t, 8, 10)))
    a = G.project(42, 85, lat0, lon0)
    if a: label_box(cv, "Asia", F_LBL, a[0], a[1], P(t, 1.0, 1.8))
    comp(cv, txt("C O L L I S I O N", font(66), (960, 1000)), (255, 200, 140), 1, (P(t, 6.2, 7.4), "lr"))
    sh = 6 * (1 - P(t, 6.0, 7.2)) if t > 6.0 else 0
    return cv, lerp(1.02, 1.06, lin(t, 0, dur)), 960, 540, sh * math.sin(t * 80), sh * math.cos(t * 70)

# ================================================================ S1/S2: cross-section (Tethys squeezed -> mountains)
FLOOR = 700; ASIA_X = 1340
def section(cv, t, close, rise, show_labels=1.0):
    cv[:] = PAPER
    xi = lerp(260, 880, close)
    sea_top = 540
    comp(cv, mk(lambda d: d.rectangle([xi - 5, FLOOR, ASIA_X + 5, FLOOR + 140], fill=255)), (78, 74, 82), 1)
    # sea water between plates
    if xi < ASIA_X:
        comp(cv, mk(lambda d: d.rectangle([xi, sea_top, ASIA_X, FLOOR], fill=255)), SEA, 0.55 * (1 - rise))
    # layered sediments: compressed + uplifted
    width = ASIA_X - xi; n = 6
    for i in range(n):
        def layer(d, i=i):
            top, bot = [], []
            for k in range(0, 61):
                u = k / 60; x = xi + width * u
                bump = math.exp(-((u - 0.62) / 0.32) ** 2) * math.sin(math.pi * u) ** 0.7
                fold = math.sin(u * (6 + 14 * close) * math.pi) * 10 * close
                th = 12 * (1 + 1.2 * close)
                h = (i + 1) * th + bump * (380 * rise) * (1 - i * 0.08) + fold
                top.append((x, FLOOR - h)); bot.append((x, FLOOR - h + th))
            d.polygon(top + bot[::-1], fill=255)
        col = (176 - i * 10, 150 - i * 9, 112 - i * 8)
        comp(cv, mk(layer), col, 1)
    # ammonites carried in a layer
    for j, u in enumerate((0.45, 0.62, 0.8)):
        x = xi + width * u; bump = math.exp(-((u - 0.62) / 0.32) ** 2) * math.sin(math.pi * u) ** 0.7
        y = FLOOR - 3 * 12 * (1 + 1.2 * close) - bump * 380 * rise * 0.8
        comp(cv, mk(lambda d: ammonite(d, x, y, 16)), (90, 60, 30), 0.9)
    # India + Asia crust blocks
    comp(cv, mk(lambda d: d.polygon([(-10, FLOOR), (xi, FLOOR), (xi + 30, FLOOR + 140), (-10, FLOOR + 140)], fill=255)), (150, 70, 46), 1)
    comp(cv, mk(lambda d: d.polygon([(ASIA_X, FLOOR - 40), (W + 10, FLOOR - 60), (W + 10, FLOOR + 140), (ASIA_X - 60, FLOOR + 140)], fill=255)), (110, 98, 84), 1)
    comp(cv, mk(lambda d: d.rectangle([0, FLOOR + 140, W, H], fill=255)), (92, 70, 54), 1)
    comp(cv, txt("INDIA", F_LBL, (max(120, xi - 160), FLOOR + 100)), PALE, show_labels)
    comp(cv, txt("ASIA", F_LBL, (1640, FLOOR + 50)), PALE, show_labels)
    if close < 0.85:
        comp(cv, txt("Tethys Sea", F_IT, ((xi + ASIA_X) / 2, sea_top + 40)), (30, 60, 90), show_labels * (1 - P(close, 0.6, 0.85)))
    if xi > 300:
        pts = [(xi - 260, FLOOR + 40), (xi - 120, FLOOR + 40)]
        comp(cv, mk(lambda d: arrowhead(d, ppoly(d, pts, 1, 12), 30)), PALE, show_labels * 0.9)

def shot1(t, dur):
    cv = PAPER.copy()
    close = P(t, 0.8, dur - 0.5)
    section(cv, t, close, 0.15 * P(t, 6, dur))
    comp(cv, txt("~50 million years ago", font(52), (110, 100), "lm"), INK, 1, (P(t, 0.2, 1.2), "lr"))
    comp(cv, txt("“like a rug pushed against a wall”", F_IT, (960, 1030)), INK, P(t, 7.5, 8.5))
    return cv, 1.0, 960, 540, 0, 0

def shot2(t, dur):
    cv = PAPER.copy()
    rise = 0.15 + 0.85 * P(t, 0.0, 7.0)
    section(cv, t, 1.0, rise)
    comp(cv, txt("H I M A L A Y A", font(80), (1180, 170)), INK, 1, (P(t, 4.0, 5.6), "lr"))
    k = P(t, 7.6, 8.6)
    if k > 0:
        x0, y0 = 120, 150
        card(cv, (x0, y0, x0 + 560, y0 + 230), k)
        comp(cv, txt("Mount Everest  ·  8,849 m", font(40), (x0 + 280, y0 + 60)), INK, k)
        comp(cv, txt("summit rock: marine limestone", F_IT, (x0 + 280, y0 + 120)), INK, k)
        comp(cv, mk(lambda d: ammonite(d, x0 + 280, y0 + 180, 22)), (120, 80, 40), k)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 520, 0, 0

# ================================================================ S3: answer (Gandaki map + 3-step card)
FL3 = Flat(84.0, 27.6, 70)
BASE3 = map_base(FL3)
GANDAKI = [(29.18, 83.97), (28.78, 83.73), (28.35, 83.57), (27.95, 83.45), (27.75, 84.25), (27.45, 84.05), (26.6, 84.8), (25.68, 85.18)]
GPTS = [FL3.P(lo, la) for la, lo in GANDAKI]
STEPS = [("1", "Ammonites live in the Tethys Sea"), ("2", "India's collision lifts the sea floor"), ("3", "The Kali Gandaki carries fossils down")]
def shot3(t, dur):
    cv = BASE3.copy()
    comp(cv, peaks(FL3, HIM), INK, 0.75)
    comp(cv, mk(lambda d: ppoly(d, GPTS, 1, 9)), RIVER, 0.9)
    comp(cv, txt("Kali Gandaki", F_IT, FL3.P(85.9, 27.1)), RIVER, 1)
    comp(cv, txt("THE ANSWER", font(56), (110, 100), "lm"), RED, 1, (P(t, 0.3, 1.4), "lr"))
    for j in range(6):
        u = ((t * 0.12 + j / 6) % 1.0) * P(t, 9.5, 11)
        if u <= 0: continue
        segs = [math.dist(a, b) for a, b in zip(GPTS, GPTS[1:])]; L = sum(segs) * u; x, y = GPTS[0]
        for (a, b), sg in zip(zip(GPTS, GPTS[1:]), segs):
            if L > sg: L -= sg; x, y = b
            else: x, y = a[0] + (b[0] - a[0]) * L / sg, a[1] + (b[1] - a[1]) * L / sg; break
        comp(cv, mk(lambda d: ammonite(d, x, y, 13)), (120, 80, 40), 0.9)
    x0, y0 = 1180, 300
    k = P(t, 1.0, 2.0)
    card(cv, (x0, y0, x0 + 640, y0 + 420), k)
    for i, (n, s) in enumerate(STEPS):
        ts = (1.6, 4.5, 9.5)[i]
        yy = y0 + 80 + i * 120
        comp(cv, mk(lambda d: d.ellipse([x0 + 30, yy - 30, x0 + 90, yy + 30], fill=255)), RED, P(t, ts, ts + 0.6))
        comp(cv, txt(n, font(36), (x0 + 60, yy)), PALE, P(t, ts, ts + 0.6))
        comp(cv, txt(s, font(31, "serif"), (x0 + 115, yy), "lm"), INK, 1, (P(t, ts + 0.2, ts + 1.2), "lr"))
        if i < 2:
            comp(cv, mk(lambda d: arrowhead(d, ppoly(d, [(x0 + 60, yy + 38), (x0 + 60, yy + 78)], 1, 5), 16)), INK, P(t, ts + 1.2, ts + 1.6))
    return cv, lerp(1.0, 1.04, lin(t, 0, dur)), 1000, 540, 0, 0

# ================================================================ S4: today - still pushing + Nepal 2015
FL4 = Flat(82.0, 25.5, 40)
BASE4 = map_base(FL4)
GORKHA = FL4.P(84.73, 28.23)
def shot4(t, dur):
    cv = BASE4.copy()
    comp(cv, peaks(FL4, HIM, 0.8), INK, 0.7)
    comp(cv, txt("TODAY", font(56), (110, 100), "lm"), INK, 1, (P(t, 0.2, 1.2), "lr"))
    pa = P(t, 1.0, 3.0)
    if pa > 0:
        pts = bez(FL4.P(78, 15), FL4.P(79.5, 20), FL4.P(80.5, 25.5), 30)
        comp(cv, mk(lambda d: arrowhead(d, ppoly(d, pts, pa, 34), 70)), RED, 0.85)
    label_box(cv, "India moves north ~4-5 cm / year", F_IT, *FL4.P(70.5, 17.5), P(t, 2.5, 3.4), fg=RED)
    label_box(cv, "Himalaya still rising", F_IT, *FL4.P(90.5, 33.5), P(t, 5.0, 5.8))
    qk = P(t, 8.5, 9.2)
    if qk > 0:
        for ph in (0, 0.33, 0.66):
            pu = (t * 0.9 + ph) % 1.0; rr = 16 + 140 * pu
            comp(cv, mk(lambda d: d.ellipse([GORKHA[0] - rr, GORKHA[1] - rr, GORKHA[0] + rr, GORKHA[1] + rr], outline=255, width=5)), RED, qk * (1 - pu))
        comp(cv, mk(lambda d: d.ellipse([GORKHA[0] - 14, GORKHA[1] - 14, GORKHA[0] + 14, GORKHA[1] + 14], fill=255)), RED, qk)
        label_box(cv, "Nepal earthquake  ·  25 April 2015  ·  M 7.8", F_IT, GORKHA[0] + 40, GORKHA[1] - 120, P(t, 9.4, 10.2))
    sh = 7 * (1 - P(t, 8.5, 10.0)) if 8.5 < t < 10.0 else 0
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 980, 520, sh * math.sin(t * 90), sh * math.cos(t * 75)

# ================================================================ S5: monsoon + rivers + plains
FL5 = Flat(82.0, 25.0, 36)
BASE5 = map_base(FL5)
INDUS = [(31.1, 81.3), (32.5, 79.5), (34.15, 77.58), (35.5, 75.0), (34.6, 73.2), (33.9, 72.2), (30.4, 71.0), (27.7, 68.9), (24.7, 67.9), (24.0, 67.4)]
GANGA = [(30.99, 78.94), (29.95, 78.16), (28.0, 79.6), (26.45, 80.33), (25.43, 81.85), (25.32, 83.0), (25.6, 85.1), (25.25, 87.0), (24.8, 87.9), (23.8, 89.4), (22.6, 90.5)]
BRAHMA = [(30.4, 82.0), (29.3, 88.9), (29.4, 92.5), (29.6, 94.5), (28.0, 95.3), (27.5, 94.6), (26.2, 91.7), (25.2, 89.7), (23.8, 89.7), (22.6, 90.5)]
PLAIN = [(32.8, 72.5), (32.0, 75.5), (30.5, 77.5), (29.0, 80.0), (27.8, 83.5), (26.7, 88.0), (26.5, 90.5), (25.0, 89.5), (23.0, 88.8),
         (22.2, 88.0), (24.0, 86.0), (25.0, 84.0), (25.0, 82.0), (26.0, 80.0), (27.0, 78.0), (28.0, 76.0), (29.0, 73.5), (27.5, 71.0),
         (25.5, 69.3), (24.5, 68.6), (26.0, 68.0), (28.5, 68.8), (30.5, 70.6), (31.8, 71.5)]
PLAIN_L = mk(lambda d: d.polygon([FL5.P(lo, la) for la, lo in PLAIN], fill=255))
RIVERS = [(INDUS, "Indus", (69.2, 29.5)), (GANGA, "Ganga", (80.3, 25.2)), (BRAHMA, "Brahmaputra", (91.5, 27.0))]
def shot5(t, dur):
    cv = BASE5.copy()
    comp(cv, peaks(FL5, HIM, 0.7), INK, 0.7)
    mk_ = P(t, 0.8, 4.5)
    if mk_ > 0:
        for j, (a, b, c) in enumerate([((62, 12), (70, 18), (76, 26)), ((86, 12), (89, 19), (85, 26))]):
            pts = bez(FL5.P(*a), FL5.P(*b), FL5.P(*c), 30)
            comp(cv, mk(lambda d: arrowhead(d, ppoly(d, pts, mk_, 22), 50)), (70, 120, 170), 0.75)
        rng = random.Random(int(t * 10))
        def rain(d):
            for _ in range(70):
                lo, la = rng.uniform(73, 92), rng.uniform(22, 30); x, y = FL5.P(lo, la)
                d.line([(x, y), (x - 6, y + 22)], fill=255, width=2)
        comp(cv, mk(rain), (70, 120, 170), 0.4 * P(t, 2.5, 3.5) * (1 - P(t, 6, 7)))
        label_box(cv, "monsoon", F_IT, *FL5.P(66.5, 15.5), P(t, 1.5, 2.3) * (1 - P(t, 7, 8)), fg=(40, 80, 120))
    for i, (pts, name, lp) in enumerate(RIVERS):
        pr = P(t, 4.6 + i * 1.3, 6.6 + i * 1.3)
        if pr > 0:
            comp(cv, mk(lambda d: ppoly(d, [FL5.P(lo, la) for la, lo in pts], pr, 7)), RIVER, 0.95)
            comp(cv, txt(name, F_IT, FL5.P(*lp)), RIVER, P(t, 5.6 + i * 1.3, 6.4 + i * 1.3))
    comp(cv, PLAIN_L, (110, 150, 70), 0.45, (P(t, 9.5, 12.0), "lr"))
    label_box(cv, "fertile plains", F_IT, *FL5.P(79.0, 27.6), P(t, 11.0, 11.8), fg=(60, 100, 40))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 980, 520, 0, 0

# ================================================================ S6: teaser + end card
FL6 = Flat(55, 12, 13)
BASE6 = map_base(FL6)
def shot6(t, dur):
    cv = BASE6.copy()
    pa = P(t, 0.5, 4.5)
    if pa > 0:
        pts = bez(FL6.P(36, 2), FL6.P(50, 20), FL6.P(78, 20), 40)
        def dashed(d):
            o = ppoly(d, pts, pa, 1)
            if o:
                for j in range(0, len(o) - 1, 2): d.line([o[j], o[j + 1]], fill=255, width=10)
                arrowhead(d, o, 34)
        comp(cv, mk(dashed), RED, 0.9)
    k = P(t, 2.5, 3.5)
    if k > 0:
        x, y = FL6.P(78, 20)
        def human(d):
            d.ellipse([x - 16, y - 120, x + 16, y - 88], fill=255)
            d.line([(x, y - 88), (x + 4, y - 30)], fill=255, width=16)
            d.line([(x + 4, y - 30), (x - 14, y + 20)], fill=255, width=12); d.line([(x + 4, y - 30), (x + 22, y + 20)], fill=255, width=12)
            d.line([(x + 2, y - 76), (x + 30, y - 40)], fill=255, width=9); d.line([(x + 30, y - 40), (x + 40, y - 130)], fill=255, width=5)
        comp(cv, mk(human), INK, k)
    comp(cv, txt("NEXT  ·  Episode 2: The First Indians", font(50), (960, 150)), INK, 1, (P(t, 3.2, 4.4), "lr"))
    comp(cv, txt("THE STORY OF BHARAT", F_TT, (960, 930)), INK, 1, (P(t, 5.0, 6.2), "lr"))
    comp(cv, txt("Episode 1  ·  Part 3  ·  The Collision", F_IT, (960, 1000)), INK, 0.9, (P(t, 5.8, 6.8), "lr"))
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.04, lin(t, 0, dur)), 960, 540, 0, 0

FILM = Film([shot0, shot1, shot2, shot3, shot4, shot5, shot6], DUR)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts
    m.pad([0, 3, S[1], S[2] + 6, S[3], S[5], S[6] + 3, FILM.total], [0, 0.04, 0.05, 0.075, 0.05, 0.05, 0.07, 0])
    m.tanpura(0.5, FILM.total, 0.035)
    m.add(m.boom(11, 4.0), S[0] + 6.0, 0.6)
    m.add(m.lpn(FILM.durs[1] + FILM.durs[2], 110, 3) * 0.8, S[1] + 0.5, 0.25)
    for k in range(5): m.add(m.crack(40 + k), S[1] + 2 + k * 1.8, 0.15)
    m.add(m.chime(550), S[2] + 4.0, 0.12)
    for i, ts in enumerate((1.6, 4.5, 9.5)): m.add(m.chime(660 + i * 110, 1.8), S[3] + ts, 0.1)
    m.add(m.boom(21, 3.5), S[4] + 8.5, 0.6); m.add(m.lpn(2.5, 200, 22) * np.linspace(1, 0, int(2.5 * SR)), S[4] + 8.6, 0.3)
    rain = m.lpn(6.0, 5000, 77, hp=1500) * np.concatenate([np.linspace(0, 1, SR), np.ones(SR * 4), np.linspace(1, 0, SR)])
    m.add(rain, S[5] + 1.5, 0.12)
    m.add(m.boom(99, 4.0), S[6] + 5.0, 0.35)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview3.png")); sys.exit()
    music(os.path.join(out, "music3.wav"))
    FILM.write_video(os.path.join(out, "video3.mp4"))
    final = os.path.join(out, "EP01_Part3_The_Collision.mp4")
    FILM.mux(os.path.join(out, "video3.mp4"), os.path.join(out, "music3.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
