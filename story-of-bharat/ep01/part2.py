"""Story of Bharat - Ep1 Part2: The Great Escape (Gondwana break-up -> India races north -> dinosaurs -> Deccan -> asteroid)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from geo import Flat, Globe
from kit import *   # noqa

AUD = os.path.join(HERE, "part2_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part2_lines.json"), encoding="utf-8"))
F_LBL, F_LBL_S, F_IT, F_TT = font(46), font(34, "serif"), font(30, "serif_i"), font(78)

G = Globe(440)
G3 = Globe(420, cx=720)
NAMES = [(701, "Africa"), (702, "Madagascar"), (802, "Antarctica"), (801, "Australia"), (501, "India")]

def labels(cv, Gl, Ma, lat0, lon0, which, k):
    for pid, name in NAMES:
        if name not in which: continue
        p = place(Gl, Ma, pid, lat0, lon0, *((90, 20) if pid == 501 else (0, 0)))
        if p: label_box(cv, name, F_LBL if pid == 501 else F_LBL_S, p[0], p[1], k * which[name], fg=RED if pid == 501 else INK)

# ================================================================ S0: Gondwana cracks (200 -> 178 Ma)
def shot0(t, dur):
    cv = space(t)
    Ma = lerp(200, 178, lin(t, 0, dur)); lat0, lon0 = -45, 40
    paint_globe(cv, G, Ma, lat0, lon0, coast_glow=0.8 * P(t, 2.5, 6.0) * (0.75 + 0.25 * math.sin(t * 6)))
    date_counter(cv, Ma, P(t, 0.3, 1.2))
    comp(cv, txt("G O N D W A N A   B E G I N S   T O   B R E A K", F_IT, (960, 1010)), PALE, 1, (P(t, 1.0, 2.5), "lr"))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S1: away from Africa, Antarctica (178 -> 130)
def shot1(t, dur):
    cv = space(t + 10)
    Ma = lerp(178, 130, lin(t, 0, dur)); lat0, lon0 = lerp(-45, -40, lin(t, 0, dur)), lerp(40, 55, lin(t, 0, dur))
    paint_globe(cv, G, Ma, lat0, lon0, india_glow=0.25)
    date_counter(cv, Ma)
    labels(cv, G, Ma, lat0, lon0, {"Africa": P(t, 0.8, 1.5), "India": P(t, 0.4, 1.0), "Madagascar": P(t, 1.6, 2.3),
                                    "Antarctica": P(t, 5.6, 6.3), "Australia": P(t, 6.4, 7.1)}, 1)
    return cv, 1.0, 960, 540, 0, 0

# ================================================================ S2: island continent (130 -> 88)
def shot2(t, dur):
    cv = space(t + 20)
    Ma = lerp(130, 88, lin(t, 0, dur)); lat0, lon0 = lerp(-40, -32, lin(t, 0, dur)), lerp(55, 62, lin(t, 0, dur))
    paint_globe(cv, G, Ma, lat0, lon0, india_glow=0.25 + 0.3 * P(t, 7, 9))
    date_counter(cv, Ma)
    labels(cv, G, Ma, lat0, lon0, {"India": 1, "Madagascar": 1, "Africa": 1 - P(t, 6, 7)}, 1)
    k = P(t, 7.5, 8.5)
    if k > 0:
        card(cv, (560, 940, 1360, 1040), k)
        comp(cv, txt("India: an island continent", font(52), (960, 990)), RED, k)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S3: racing north (88 -> 70) + speed card
BARS = [("Fingernails grow", 3.5, (120, 110, 100)), ("Typical plate", 5.0, (120, 110, 100)), ("India", 18.0, RED)]
def shot3(t, dur):
    cv = space(t + 30)
    Ma = lerp(88, 70, lin(t, 0, dur)); lat0, lon0 = lerp(-32, -8, lin(t, 0, dur)), lerp(62, 74, lin(t, 0, dur))
    paint_globe(cv, G3, Ma, lat0, lon0, india_glow=0.4)
    for j, back in enumerate((6, 12, 18)):
        comp(cv, outline(G3, min(Ma + back, 200), 501, lat0, lon0, 3), (255, 200, 140), 0.55 - 0.15 * j)
    p = place(G3, Ma, 501, lat0, lon0, 90, 20)
    if p: label_box(cv, "India", F_LBL, p[0], p[1], 1, fg=RED)
    date_counter(cv, Ma)
    k = P(t, 4.5, 5.5)
    if k > 0:
        x0, y0 = 1230, 300
        card(cv, (x0, y0, x0 + 610, y0 + 420), k)
        comp(cv, txt("speed (cm per year)", F_IT, (x0 + 305, y0 + 45)), INK, k)
        for i, (name, v, col) in enumerate(BARS):
            g = P(t, 5.5 + i * 0.9, 6.6 + i * 0.9) if name != "India" else P(t, 7.5, 9.5)
            yy = y0 + 110 + i * 100
            comp(cv, txt(name, F_LBL_S, (x0 + 30, yy), "lm"), INK, k)
            wbar = 20 + 420 * v / 20 * g
            comp(cv, mk(lambda d: d.rectangle([x0 + 30, yy + 25, x0 + 30 + wbar, yy + 55], fill=255)), col, k * 0.9)
            lbl = "15-20" if name == "India" else f"~{v:g}"
            comp(cv, txt(lbl, font(30), (x0 + 45 + wbar, yy + 40), "lm"), col, k * g)
    return cv, 1.0, 960, 540, 0, 0

# ================================================================ S4: dinosaurs map
FL4 = Flat(86.0, 21.0, 38)
BASE4 = map_base(FL4)
NARMADA = [(22.67, 81.75), (23.15, 80.0), (22.75, 77.7), (22.2, 76.0), (21.9, 74.0), (21.7, 73.0), (21.6, 72.6)]
NARM_L = FL4.line(NARMADA, 6)
RAHIOLI, DHAR = FL4.P(73.3, 23.0), FL4.P(75.3, 22.6)
def shot4(t, dur):
    cv = BASE4.copy()
    comp(cv, txt("Dinosaurs of India  ·  ~70-66 million years ago", font(50), (110, 100), "lm"), INK, 1, (P(t, 0.3, 1.5), "lr"))
    comp(cv, NARM_L, RIVER, 0.8, (P(t, 2.5, 4.0), "rl"))
    comp(cv, txt("Narmada", F_IT, FL4.P(78.5, 22.3)), RIVER, P(t, 3.5, 4.3))
    pulse_ring(cv, RAHIOLI, t, RED, P(t, 1.5, 2.2), 18)
    label_box(cv, "Rajasaurus  ·  Rahioli, Gujarat", F_IT, RAHIOLI[0] - 60, RAHIOLI[1] - 70, P(t, 2.0, 2.8))
    pulse_ring(cv, DHAR, t + 0.4, (170, 90, 30), P(t, 8.5, 9.2), 18)
    label_box(cv, "92 titanosaur nesting sites  ·  Dhar, MP", F_IT, DHAR[0] + 60, DHAR[1] + 80, P(t, 9.0, 9.8))
    k = P(t, 1.0, 2.0)
    x0, y0, x1, y1 = 1230, 230, 1850, 880
    card(cv, (x0, y0, x1, y1), k)
    walk = lerp(-60, 60, lin(t, 1, dur))
    comp(cv, mk(lambda d: sauropod(d, 1640, 520, 0.55)), (120, 100, 80), k * P(t, 7.5, 8.5))
    comp(cv, mk(lambda d: eggs(d, 1720, 545, 0.8)), (200, 180, 150), k * P(t, 9.5, 10.3))
    comp(cv, mk(lambda d: eggs(d, 1720, 545, 0.8)), INK, 0.4 * k * P(t, 9.5, 10.3), dx=2, dy=2)
    comp(cv, mk(lambda d: theropod(d, 1440 + walk, 800, 0.9, ph=t * 5)), INK, k * P(t, 2.5, 3.5))
    comp(cv, txt("Rajasaurus narmadensis", font(36), (1540, 840)), INK, P(t, 3.5, 4.3))
    comp(cv, txt("Titanosaur", F_IT, (1640, 290)), INK, P(t, 8.0, 8.8))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 900, 540, 0, 0

# ================================================================ S5: Deccan traps
FL5 = Flat(76.5, 20.0, 52)
BASE5 = map_base(FL5)
DECCAN = [(23.5, 69.6), (24.3, 72.0), (24.6, 74.5), (24.0, 77.0), (23.6, 79.0), (23.2, 81.0), (22.2, 81.4), (21.0, 80.5), (19.8, 79.6),
          (18.5, 78.6), (17.2, 77.6), (16.0, 76.0), (15.6, 74.8), (16.3, 73.6), (17.5, 73.3), (18.9, 72.9), (20.5, 72.8), (21.5, 72.7), (22.3, 70.2)]
DEC = mk(lambda d: d.polygon([FL5.P(lo, la) for la, lo in DECCAN], fill=255))
_rf = random.Random(3)
FISSURES = [[FL5.P(lo + _rf.uniform(-0.4, 0.4) + k * 0.5, la + k * 0.7) for k in range(5)]
            for la, lo in [(17.5, 74.5), (19.0, 75.5), (20.5, 76.5), (21.5, 74.0), (18.5, 77.0), (22.0, 78.5), (19.5, 73.6)]]
MUMBAI, PUNE = FL5.P(72.88, 19.08), FL5.P(73.86, 18.52)
def shot5(t, dur):
    cv = BASE5.copy()
    date_counter(cv, 66, P(t, 0.2, 1.0), INK)
    fk = P(t, 2.5, 6.0)
    if fk > 0:
        comp(cv, mk(lambda d: [ppoly(d, f, fk, 8) for f in FISSURES]), (230, 70, 20), 1)
    lava = P(t, 5.0, 11.0); cool = P(t, 12.0, 16.0)
    if lava > 0:
        col = lerpc((240, 110, 30), (78, 66, 62), cool)
        comp(cv, DEC, col, 0.85, (lava, "rad", 0.25))
        if cool < 1:
            fl = 0.25 + 0.1 * math.sin(t * 9)
            blob(cv, *FL5.P(76, 20), 380, (255, 120, 40), fl * lava * (1 - cool))
    lp = FL5.P(76.6, 21.0)
    label_box(cv, "D E C C A N   T R A P S", font(54), lp[0], lp[1], P(t, 10.5, 12.0), fg=(120, 40, 20))
    pulse_ring(cv, MUMBAI, t, RED, P(t, 15.5, 16.2), 14)
    label_box(cv, "Mumbai", F_LBL_S, MUMBAI[0] - 120, MUMBAI[1], P(t, 15.8, 16.5))
    pulse_ring(cv, PUNE, t + 0.4, RED, P(t, 16.3, 17.0), 14)
    label_box(cv, "Pune", F_LBL_S, PUNE[0] + 90, PUNE[1] + 30, P(t, 16.6, 17.3))
    k = P(t, 7.5, 8.5)
    if k > 0:
        x0, y0, wd, ht = 1340, 500, 420, 480
        card(cv, (x0, y0, x0 + wd, y0 + ht), k)
        comp(cv, txt("cross-section", F_IT, (x0 + wd / 2, y0 + 40)), INK, k)
        n = int(12 * P(t, 8.5, 14.5))
        for i in range(n):
            yb = y0 + ht - 30 - i * 30
            col = (90 - i % 2 * 12, 76 - i % 2 * 10, 70 - i % 2 * 8)
            comp(cv, mk(lambda d: d.rectangle([x0 + 40, yb - 28, x0 + wd - 120, yb], fill=255)), col, k)
        if n > 0:
            comp(cv, mk(lambda d: (d.line([(x0 + wd - 90, y0 + ht - 30), (x0 + wd - 90, y0 + ht - 30 - n * 30)], fill=255, width=4))), RED, k)
            comp(cv, txt("2+ km", font(36), (x0 + wd - 55, y0 + ht - 30 - n * 15)), RED, P(t, 13.5, 14.5))
    return cv, lerp(1.0, 1.03, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S6: asteroid + India moves on
def shot6(t, dur):
    cv = space(t + 50)
    Ma = lerp(66, 60, P(t, 8.0, 14.0))
    lon0 = lerp(-95, 72, P(t, 7.5, 12.5)); lat0 = lerp(15, 5, P(t, 7.5, 12.5))
    paint_globe(cv, G, Ma, lat0, lon0, india_glow=0.35 * P(t, 11, 12.5))
    hit = G.project(21.3, -89.5, 15, -95) or (G.cx, G.cy)
    hit = (int(hit[0]), int(hit[1]))
    sh = 0.0
    if 0.8 < t < 2.4:
        k = (t - 0.8) / 1.6; ang = math.radians(215)
        sx, sy = hit[0] - math.cos(ang) * 900 * (1 - k), hit[1] - math.sin(ang) * 900 * (1 - k)
        comp(cv, mk(lambda d: d.line([(sx, sy), (sx - math.cos(ang) * -160, sy - math.sin(ang) * -160)], fill=255, width=10)), (255, 230, 170))
        blob(cv, sx, sy, 24, (255, 240, 200), 0.9)
    if 2.4 <= t < 7.0:
        dt = t - 2.4
        blob(cv, *hit, lerp(36, 380, min(dt / 2, 1)), (255, 200, 120), 0.95 * (1 - min(dt / 4.6, 1)))
        rr = 30 + dt * 160
        comp(cv, mk(lambda d: d.ellipse([hit[0] - rr, hit[1] - rr * 0.7, hit[0] + rr, hit[1] + rr * 0.7], outline=255, width=6)), (255, 220, 160), max(0, 1 - dt / 3))
        if dt < 0.8: sh = 10 * (1 - dt / 0.8)
    comp(cv, txt("Chicxulub impact  ·  Mexico  ·  66 million years ago", F_IT, (960, 1010)), PALE, P(t, 2.6, 3.4) * (1 - P(t, 7.0, 7.8)))
    k = P(t, 3.5, 4.3) * (1 - P(t, 7.2, 8.0))
    if k > 0:
        comp(cv, mk(lambda d: theropod(d, 1500, 920, 0.75, ph=0)), (20, 16, 14), k)
        comp(cv, txt("the age of dinosaurs ends", F_IT, (1560, 960)), PALE, k)
    if t > 12.0:
        c = place(G, Ma, 501, lat0, lon0)
        if c:
            label_box(cv, "India", F_LBL, c[0] + 90, c[1] + 20, P(t, 12.0, 12.8), fg=RED)
            pa = P(t, 12.6, 14.6)
            pts = bez((c[0], c[1] - 30), (c[0] + 30, c[1] - 160), (c[0] + 10, c[1] - 280), 40)
            if pa > 0: comp(cv, mk(lambda d: arrowhead(d, ppoly(d, pts, pa, 16), 40)), (255, 200, 120))
            comp(cv, txt("ASIA", F_LBL, (c[0] + 20, c[1] - 340)), PALE, P(t, 14.0, 15.0))
    date_counter(cv, Ma, P(t, 8, 9))
    comp(cv, txt("THE STORY OF BHARAT", F_TT, (960, 930)), PALE, 1, (P(t, 15.2, 16.5), "lr"))
    comp(cv, txt("Part 2  ·  The Great Escape", F_IT, (960, 1000)), PALE, 0.9, (P(t, 16.0, 17.0), "lr"))
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, 1.04, 960, 540, sh * math.sin(t * 90), sh * math.cos(t * 70)

FILM = Film([shot0, shot1, shot2, shot3, shot4, shot5, shot6], DUR)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts
    m.pad([0, 3, S[3], S[5], S[6], S[6] + 3, FILM.total], [0, 0.035, 0.05, 0.065, 0.05, 0.075, 0])
    m.tanpura(0.5, FILM.total, 0.035)
    m.add(m.lpn(6.0, 120, 5) * np.linspace(0, 1, int(6 * SR)) ** 0.5, S[0] + 2.5, 0.25)
    for k in range(4): m.add(m.crack(30 + k), S[0] + 3.0 + k * 0.9, 0.25)
    m.add(m.chime(660), S[2] + 7.5, 0.12)
    for k in range(int(FILM.durs[4] / 0.9)):
        tt = S[4] + 2.6 + k * 0.9
        if tt < S[5]: m.add(m.boom(300 + k, 0.5) * 0.6, tt, 0.12)
    m.add(m.lpn(14.0, 90, 8) * np.concatenate([np.linspace(0, 1, 3 * SR), np.ones(8 * SR), np.linspace(1, 0, 3 * SR)]), S[5] + 2.5, 0.35)
    for k in range(6): m.add(m.boom(400 + k, 2.5), S[5] + 3 + k * 1.3, 0.2)
    m.add(m.boom(999, 5.0), S[6] + 2.4, 0.8)
    m.add(m.lpn(6.0, 300, 9) * np.linspace(1, 0, 6 * SR), S[6] + 2.6, 0.3)
    m.add(m.boom(77, 4.0), S[6] + 15.2, 0.35)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview2.png")); sys.exit()
    music(os.path.join(out, "music2.wav"))
    FILM.write_video(os.path.join(out, "video2.mp4"))
    final = os.path.join(out, "EP01_Part2_The_Great_Escape.mp4")
    FILM.mux(os.path.join(out, "video2.mp4"), os.path.join(out, "music2.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
