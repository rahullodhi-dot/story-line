"""Story of Bharat - Ep1 Part1: The Sea at the Top of the World."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *          # noqa
from geo import Flat, Globe, raster, colorize, centroid, polys, unwrap

AUD = os.path.join(HERE, "part1_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part1_lines.json"), encoding="utf-8"))

F_LBL, F_LBL_S, F_BIG, F_MID, F_IT = font(46), font(34, "serif"), font(84), font(64), font(30, "serif_i")
LAND_TINT = np.array([1.0, 1.0, 1.0], np.float32); SEA_TINT = np.array([0.74, 0.82, 0.86], np.float32)
RIVER = (60, 100, 130)

def map_base(fl, t=0):
    land = fl.land(t)
    base = PAPER * SEA_TINT
    m = np.zeros((H, W), np.float32)
    m[land.y:land.y + land.a.shape[0], land.x:land.x + land.a.shape[1]] = land.a / 255
    base = base * (1 - m[..., None]) + PAPER * m[..., None]
    from PIL import ImageFilter
    L = Image.fromarray((m * 255).astype(np.uint8))
    edge = np.asarray(ImageChops.subtract(L.filter(ImageFilter.MaxFilter(5)), L), np.float32) / 255
    comp_a(base, edge * 0.85, 0, 0, INK)
    return base

def ammonite(d, cx, cy, r, fill=255, width=None):
    b = 0.19; pts = []
    for i in range(400):
        th = i / 400 * 4.2 * math.pi
        rr = r * math.exp(b * (th - 4.2 * math.pi))
        pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    w = width or max(3, int(r * 0.07))
    d.line(pts, fill=fill, width=w, joint="curve")
    for i in range(40, 400, 9):
        th = i / 400 * 4.2 * math.pi
        r1 = r * math.exp(b * (th - 4.2 * math.pi)); r0 = r1 * math.exp(-b * 2 * math.pi)
        d.line([(cx + r0 * math.cos(th), cy + r0 * math.sin(th)), (cx + r1 * math.cos(th), cy + r1 * math.sin(th))],
               fill=fill, width=max(2, w // 2))

def mountains(fl, pts, seed=4):
    rng = random.Random(seed)
    def f(d):
        for (la, lo), (la2, lo2) in zip(pts, pts[1:]):
            for k in range(4):
                u = k / 4; lat = la + (la2 - la) * u + rng.uniform(-0.4, 0.6); lon = lo + (lo2 - lo) * u + rng.uniform(-0.3, 0.3)
                x, y = fl.P(lon, lat); s = rng.uniform(16, 30)
                d.polygon([(x - s, y), (x, y - s * 1.2), (x + s, y)], fill=255)
    return mk(f)

# ================================================================ SHOT 0: Gandaki map + Shaligram
FL0 = Flat(84.0, 27.6, 70)
BASE0 = map_base(FL0)
HIM_PTS = [(35.5, 74.5), (34, 77), (32.6, 78.6), (31.1, 79.6), (30.1, 81.0), (29.2, 83.0), (28.4, 85.0), (28.0, 87.0),
           (27.9, 89.0), (28.0, 91.0), (28.2, 93.0), (28.6, 95.0), (28.8, 97.0)]
MTN0 = mountains(FL0, HIM_PTS)
GANDAKI = [(29.18, 83.97), (28.78, 83.73), (28.35, 83.57), (27.95, 83.45), (27.75, 84.25), (27.45, 84.05), (26.6, 84.8), (25.68, 85.18)]
GANGA = [(30.99, 78.94), (29.95, 78.16), (28.0, 79.6), (26.45, 80.33), (25.43, 81.85), (25.32, 83.0), (25.6, 85.1),
         (25.25, 87.0), (24.8, 87.9), (23.5, 88.3), (22.57, 88.36), (21.6, 88.2)]
GANGA_L = FL0.line(GANGA, 6)
T0_HIM = txt("H I M A L A Y A S", F_LBL, FL0.P(84.5, 31.6))
T0_NEP = txt("NEPAL", F_LBL_S, FL0.P(82.2, 28.35))
T0_GAN = txt("Gandaki River", F_IT, FL0.P(85.9, 27.1))
T0_GANGA = txt("Ganga", F_IT, FL0.P(81.4, 25.0))
PIN = FL0.P(83.87, 28.82)

CARD = (1240, 210, 1830, 880)
SC = (1535, 480); SRX, SRY = 150, 120
def _stone_halves():
    full = Image.new("L", (W, H), 0); ImageDraw.Draw(full).ellipse([SC[0] - SRX, SC[1] - SRY, SC[0] + SRX, SC[1] + SRY], fill=255)
    rng = random.Random(7)
    crack = [(SC[0] + rng.uniform(-18, 18), SC[1] - SRY - 10 + i * (2 * SRY + 20) / 10) for i in range(11)]
    left = Image.new("L", (W, H), 0); ImageDraw.Draw(left).polygon([(0, 0)] + [(crack[0][0], 0)] + crack + [(crack[-1][0], H), (0, H)], fill=255)
    L = ImageChops.multiply(full, left); R = ImageChops.subtract(full, L)
    lays = []
    for im in (L, R):
        b = im.getbbox(); lays.append(Lay(np.asarray(im.crop(b)), b[0], b[1]))
    return lays, crack
(STONE_L, STONE_R), CRACK = _stone_halves()
INNER = mk(lambda d: d.ellipse([SC[0] - SRX + 26, SC[1] - SRY + 22, SC[0] + SRX - 26, SC[1] + SRY - 22], fill=255))
AMMO = mk(lambda d: ammonite(d, SC[0], SC[1], 92))
T0_C1 = txt("Shaligram", font(54), (SC[0], 700))
T0_C2 = txt("an ammonite fossil", F_IT, (SC[0], 765))
T0_C3 = txt("~150 million years old", F_IT, (SC[0], 810))
CRACK_T = 9.0

def shot0(t, dur):
    cv = BASE0.copy()
    comp(cv, MTN0, INK, 0.75, (P(t, 0.0, 2.0), "lr"))
    comp(cv, GANGA_L, RIVER, 0.6 * P(t, 0.5, 1.5))
    comp(cv, T0_GANGA, RIVER, 0.8 * P(t, 1.0, 1.8))
    comp(cv, T0_HIM, INK, 1, (P(t, 1.0, 2.4), "lr"))
    comp(cv, T0_NEP, INK, 0.8 * P(t, 1.8, 2.6))
    pg = P(t, 2.2, 4.6)
    if pg > 0:
        comp(cv, mk(lambda d: ppoly(d, [FL0.P(lo, la) for la, lo in GANDAKI], pg, 9)), RIVER)
    comp(cv, T0_GAN, RIVER, 1, (P(t, 3.6, 4.6), "lr"))
    if t > 4.6:
        k = P(t, 4.6, 5.2); pulse = (t * 1.2) % 1.0
        comp(cv, mk(lambda d: d.ellipse([PIN[0] - 14, PIN[1] - 14, PIN[0] + 14, PIN[1] + 14], fill=255)), RED, k)
        rr = 14 + 50 * pulse
        comp(cv, mk(lambda d: d.ellipse([PIN[0] - rr, PIN[1] - rr, PIN[0] + rr, PIN[1] + rr], outline=255, width=4)), RED, k * (1 - pulse))
        label_box(cv, "Shaligram stones are found here", F_IT, PIN[0] - 40, PIN[1] - 75, P(t, 5.0, 5.8))
    kc = P(t, 6.4, 7.2)
    if kc > 0:
        card = mk(lambda d: d.rectangle(CARD, fill=255))
        comp(cv, card, (40, 28, 18), 0.3 * kc, dx=10, dy=12)
        comp(cv, card, (240, 228, 198), kc)
        comp(cv, mk(lambda d: d.rectangle(CARD, outline=255, width=4)), INK, kc * 0.8)
        sep = 85 * P(t, CRACK_T + 0.15, CRACK_T + 1.2)
        rev = P(t, CRACK_T + 0.1, CRACK_T + 0.8)
        comp(cv, INNER, (112, 92, 66), rev * kc)
        comp(cv, AMMO, (196, 160, 104), rev * kc)
        comp(cv, AMMO, (60, 42, 26), rev * kc * 0.5, dx=3, dy=3)
        comp(cv, AMMO, (214, 180, 120), rev * kc)
        shake = 3 * math.sin(t * 60) if CRACK_T - 0.6 < t < CRACK_T else 0
        for lay, sgn in ((STONE_L, -1), (STONE_R, 1)):
            comp(cv, lay, (34, 33, 32), kc, dx=sgn * sep + shake)
        if t < CRACK_T + 0.2 and t > CRACK_T - 0.5:
            comp(cv, mk(lambda d: ppoly(d, CRACK, P(t, CRACK_T - 0.5, CRACK_T), 4)), (200, 190, 170), kc)
        blob(cv, SC[0] - 60 - sep, SC[1] - 60, 54, (120, 118, 112), 0.25 * kc)
        comp(cv, T0_C1, INK, 1, (P(t, 11.0, 12.0), "lr"))
        comp(cv, T0_C2, INK, 0.9, (P(t, 12.0, 13.0), "lr"))
        comp(cv, T0_C3, RED, 0.9, (P(t, 12.8, 13.8), "lr"))
    z = lerp(1.0, 1.05, lin(t, 0, dur))
    return cv, z, lerp(960, 1060, P(t, 6, 8)), 540, 0, 0

# ================================================================ SHOT 1: question
def _ridge(d):
    rng = random.Random(3); pts = [(0, H)]
    x = 0
    while x <= W:
        pts.append((x, 880 - abs(math.sin(x / 210)) * 170 - rng.uniform(0, 40))); x += 30
    pts += [(W, H)]; d.polygon(pts, fill=255)
RIDGE = mk(_ridge)
Q1 = txt("How did a creature of the sea", F_MID, (960, 470))
Q2 = txt("reach the roof of the world?", F_BIG, (960, 570))
AMMO_S = mk(lambda d: ammonite(d, 960, 270, 80))
WAVES = mk(lambda d: [d.arc([870 + i * 60 - 30, 345, 870 + i * 60 + 30, 385], 200, 340, fill=255, width=5) for i in range(4)])

def shot1(t, dur):
    cv = PAPER.copy()
    comp(cv, RIDGE, (92, 70, 50), 0.9, (P(t, 0, 1.2), "bt"))
    comp(cv, AMMO_S, (150, 110, 60), P(t, 0.2, 1.0), dy=6 * math.sin(t * 2))
    comp(cv, WAVES, RIVER, 0.7 * P(t, 0.4, 1.2))
    comp(cv, Q1, INK, 1, (P(t, 0.5, 2.0), "lr"))
    comp(cv, Q2, RED, 1, (P(t, 1.8, 3.4), "lr"))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 500, 0, 0

# ================================================================ globe helpers
G = Globe(400)
GB = Globe(440)
def sphere_noise(w, h, seed, terms=48, fmin=1.5, fmax=12):
    rng = np.random.default_rng(seed)
    lat = np.radians(np.linspace(90, -90, h, dtype=np.float32))[:, None]
    lon = np.radians(np.linspace(-180, 180, w, endpoint=False, dtype=np.float32))[None, :]
    x, y, z = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat) * np.ones_like(lon)
    n = np.zeros((h, w), np.float32)
    for _ in range(terms):
        d = rng.normal(size=3); d /= np.linalg.norm(d); f = math.exp(rng.uniform(math.log(fmin), math.log(fmax)))
        n += np.sin(f * (d[0] * x + d[1] * y + d[2] * z) + rng.uniform(0, 6.28)) / f ** 0.9
    n -= n.min(); return n / n.max()
NOISE = sphere_noise(1024, 512, 1)
NOISE2 = sphere_noise(1024, 512, 7, fmin=3, fmax=20)
rs = random.Random(5)
STARS = [(rs.uniform(0, W), rs.uniform(0, H), rs.random()) for _ in range(160)]
def space(t):
    cv = SPACE.copy()
    for x, y, r in STARS:
        tw = 0.45 + 0.35 * math.sin(t * 2 + r * 30)
        comp_a(cv, np.full((2 + int(r * 2), 2 + int(r * 2)), tw, np.float32), int(x), int(y), PALE)
    return cv

def lerp_arr(a, b, k): return a + (b - a) * k
STOPS = np.array([[18, 4, 0], [120, 18, 4], [235, 100, 18], [255, 214, 120]], np.float32)
def molten(s):
    s = np.clip(s, 0, 1) * 3; i = np.clip(s.astype(np.int32), 0, 2); f = (s - i)[..., None]
    return STOPS[i] * (1 - f) + STOPS[i + 1] * f

# ================================================================ SHOT 2: molten earth -> oceans
rs2 = random.Random(9)
ASTEROIDS = [(0.7 + i * 0.55 + rs2.uniform(0, 0.3), rs2.uniform(-0.8, 0.8), rs2.uniform(-0.8, 0.8), rs2.uniform(0, 6.28)) for i in range(9)]
T2_LBL = txt("4.5 billion years ago", font(56), (110, 100), "lm")

def shot2(t, dur):
    cv = space(t)
    lat, lon = G.view(10, (t * 7) % 360 - 180)
    s = G.sample(NOISE, lat, lon); s2 = G.sample(NOISE2, lat, lon)
    heat = 1 - P(t, 5.6, 9.0)
    lava = molten(s2 ** 1.4 * 0.6 + s * 0.5 + 0.25 * heat - 0.25)
    crust = np.stack([s * 60 + 80, s * 50 + 66, s * 40 + 54], -1)
    rgb = lerp_arr(crust, lava, heat)
    ocean_k = P(t, 8.4, 12.5)
    if ocean_k > 0:
        level = 0.2 + 0.36 * ocean_k
        wmask = np.clip((level - s) * 12, 0, 1)[..., None]
        rgb = rgb * (1 - wmask) + np.array([34, 78, 118], np.float32) * wmask
    glow = lerpc((240, 110, 30), (120, 170, 220), P(t, 6, 11))
    blob(cv, G.cx, G.cy, 520, glow, 0.35)
    G.render(cv, rgb)
    for t0, ux, uy, ang in ASTEROIDS:
        dt = t - t0
        if -0.6 < dt < 0:
            k = 1 + dt / 0.6
            sx, sy = G.cx + ux * 400 + math.cos(ang) * 700 * (1 - k), G.cy - uy * 400 + math.sin(ang) * 700 * (1 - k)
            comp(cv, mk(lambda d: d.line([(sx, sy), (sx + math.cos(ang) * 120, sy + math.sin(ang) * 120)], fill=255, width=6)), (255, 220, 160), 0.9)
        elif 0 <= dt < 1.2 and ux * ux + uy * uy < 0.85:
            blob(cv, G.cx + ux * 400, G.cy - uy * 400, lerp(24, 120, dt / 1.2), (255, 200, 120), 0.9 * (1 - dt / 1.2))
    if 7.5 < t < 12.5:
        rk = P(t, 7.5, 8.5) * (1 - P(t, 11.5, 12.5)); rng = random.Random(int(t * 12))
        def rain(d):
            for _ in range(110):
                x, y = rng.uniform(G.cx - 520, G.cx + 520), rng.uniform(G.cy - 520, G.cy + 520)
                d.line([(x, y), (x - 10, y + 38)], fill=255, width=2)
        comp(cv, mk(rain), (170, 200, 230), 0.35 * rk)
    comp(cv, T2_LBL, PALE, 1, (P(t, 0.3, 1.4), "lr"))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ SHOT 3: cratons -> India
INDIA_NOW = [unwrap(p["pts"]) for p in polys(0) if p["pid"] == 501 and len(p["pts"]) > 60]
CRATON_PTS = [(22.5, 85.8, 1.6), (15.2, 76.0, 1.6)] + [(random.Random(i).uniform(-60, 60), random.Random(i + 40).uniform(-180, 180), 1.0) for i in range(30)]
T3_LBL = txt("~4 billion years ago", font(56), (110, 100), "lm")
T3_CR = txt("cratons — the first islands of solid rock", F_IT, (960, 1010))
T3_IN = txt("India today", F_LBL_S, (0, 0))

def shot3(t, dur):
    cv = space(t + 20)
    lat0, lon0 = lerp(0, 18, P(t, 3.5, 6.5)), lerp(40, 80, P(t, 2.5, 6.5))
    lat, lon = G.view(lat0, lon0)
    s = G.sample(NOISE, lat, lon)
    rgb = np.empty(s.shape + (3,), np.float32); rgb[:] = (32, 76, 116)
    rgb += (s[..., None] - 0.5) * 18
    grow = P(t, 0.4, 5.5)
    if grow > 0:
        land = np.zeros_like(s)
        for la, lo, sz in CRATON_PTS:
            dla = lat - la; dlo = (lon - lo + 180) % 360 - 180
            dist = np.sqrt(dla ** 2 + (dlo * np.cos(np.radians(la))) ** 2)
            land = np.maximum(land, np.clip((sz * 4.5 * grow - dist + (s - 0.5) * 4) / 1.5, 0, 1))
        rgb = rgb * (1 - land[..., None]) + np.array([150, 120, 82], np.float32) * land[..., None]
    blob(cv, G.cx, G.cy, 520, (120, 170, 220), 0.3)
    G.render(cv, rgb)
    k = P(t, 6.0, 7.2)
    if k > 0:
        def outline(d):
            for u in INDIA_NOW:
                pts = [G.project(la, lo, lat0, lon0) for lo, la in u]
                pts = [p for p in pts if p]
                if len(pts) > 2: d.line(pts + [pts[0]], fill=255, width=5, joint="curve")
        comp(cv, mk(outline), (255, 214, 140), k * (0.75 + 0.25 * math.sin(t * 5)))
        p = G.project(30, 78, lat0, lon0)
        if p: label_box(cv, "India today", F_LBL_S, p[0] - 120, p[1] - 70, k)
    comp(cv, T3_LBL, PALE, 1, (P(t, 0.3, 1.4), "lr"))
    comp(cv, T3_CR, PALE, 0.9, (P(t, 1.5, 2.8), "lr"))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ SHOT 4: India map, Singhbhum + Dharwar
FL4 = Flat(80.5, 22.0, 34)
BASE4 = map_base(FL4)
SING, DHAR = FL4.P(85.8, 22.4), FL4.P(76.0, 15.2)
T4_LBL = txt("India's oldest rocks", font(56), (110, 100), "lm")

def pulse_ring(cv, xy, t, col, k, r0=20):
    if k <= 0: return
    comp(cv, mk(lambda d: d.ellipse([xy[0] - r0, xy[1] - r0, xy[0] + r0, xy[1] + r0], fill=255)), col, k * 0.85)
    for ph in (0, 0.5):
        pu = (t * 0.8 + ph) % 1.0; rr = r0 + 70 * pu
        comp(cv, mk(lambda d: d.ellipse([xy[0] - rr, xy[1] - rr, xy[0] + rr, xy[1] + rr], outline=255, width=4)), col, k * (1 - pu))

def shot4(t, dur):
    cv = BASE4.copy()
    comp(cv, T4_LBL, INK, 1, (P(t, 0.3, 1.4), "lr"))
    pulse_ring(cv, SING, t, RED, P(t, 0.8, 1.5), 26)
    label_box(cv, "Singhbhum Craton", F_LBL, SING[0] + 270, SING[1] - 60, P(t, 1.2, 2.0))
    label_box(cv, "Jharkhand & Odisha  ·  ~3.5 billion years", F_IT, SING[0] + 270, SING[1] + 15, P(t, 2.6, 3.6))
    pulse_ring(cv, DHAR, t + 0.3, (170, 90, 30), P(t, 4.0, 4.8), 22)
    label_box(cv, "Dharwar Craton  ·  ~3.4 billion years", F_IT, DHAR[0] - 330, DHAR[1] + 40, P(t, 4.4, 5.2))
    k = P(t, 7.0, 8.2)
    if k > 0:
        rise = P(t, 7.5, 12.0)
        x0, y0 = 1250, 690; wdt, hgt = 520, 250
        def box(d):
            d.rectangle([x0, y0, x0 + wdt, y0 + hgt], fill=255)
        comp(cv, mk(box), (40, 28, 18), 0.25 * k, dx=8, dy=9)
        comp(cv, mk(box), (240, 228, 198), k)
        comp(cv, mk(lambda d: d.rectangle([x0, y0 + hgt * 0.55, x0 + wdt, y0 + hgt], fill=255)), (60, 110, 150), 0.8 * k)
        hy = y0 + hgt * 0.55 + 70 - 130 * rise
        comp(cv, mk(lambda d: d.polygon([(x0 + 120, y0 + hgt), (x0 + 200, hy + 20), (x0 + 260, hy), (x0 + 330, hy + 25), (x0 + 400, y0 + hgt)], fill=255)),
             (140, 110, 74), k)
        comp(cv, mk(lambda d: d.rectangle([x0, y0, x0 + wdt, y0 + hgt], outline=255, width=3)), INK, k * 0.8)
        comp(cv, txt("land rises above the sea", F_IT, (x0 + wdt / 2, y0 + 40)), INK, k)
        comp(cv, txt("> 3 billion years ago", font(38), (x0 + wdt / 2, y0 + 85)), RED, P(t, 9.5, 10.5))
    z = lerp(1.0, 1.07, lin(t, 0, dur))
    return cv, z, lerp(1000, 1080, P(t, 6, 9)), lerp(560, 600, P(t, 6, 9)), 0, 0

# ================================================================ SHOT 5/6: Gondwana globe (200 Ma)
R200 = raster(200)
PAL = {0: (36, 68, 96), 1: (208, 86, 52), 2: (196, 170, 120), 3: (150, 136, 110)}
CENT = {name: centroid(200, pid) for name, pid in
        [("Africa", 701), ("Madagascar", 702), ("India", 501), ("Antarctica", 802), ("Australia", 801), ("South America", 201)]}
T5_TOP = txt("~200 million years ago  ·  plate reconstruction", F_IT, (110, 100), "lm")
T5_G = txt("G O N D W A N A", font(96), (960, 1010))

def globe200(cv, t, lat0, lon0, india_glow=0.0):
    lat, lon = GB.view(lat0, lon0)
    cls = GB.sample(R200, lat, lon)
    rgb = colorize(cls, PAL)
    s = GB.sample(NOISE, lat, lon)
    rgb += (s[..., None] - 0.5) * 16
    if india_glow > 0:
        rgb[cls == 1] = rgb[cls == 1] * (1 - india_glow) + np.array([255, 120, 70], np.float32) * india_glow
    blob(cv, GB.cx, GB.cy, 560, (120, 170, 220), 0.28)
    GB.render(cv, rgb)

def place(name, lat0, lon0, dx=0, dy=0):
    c = CENT.get(name)
    if not c: return None
    p = GB.project(c[0], c[1], lat0, lon0)
    return (p[0] + dx, p[1] + dy) if p else None

SEQ = [("Africa", 13.2), ("Madagascar", 14.2), ("Antarctica", 15.2), ("Australia", 16.4), ("India", 11.8)]
def shot5(t, dur):
    cv = space(t + 40)
    lat0, lon0 = -45, lerp(25, 55, lin(t, 0, dur))
    globe200(cv, t, lat0, lon0, 0.25 * P(t, 11.5, 12.5))
    comp(cv, T5_TOP, PALE, 1, (P(t, 0.4, 1.6), "lr"))
    comp(cv, T5_G, PALE, 1, (P(t, 8.6, 10.2), "lr"))
    for name, ts in SEQ:
        p = place(name, lat0, lon0, *((90, 20) if name == "India" else (0, 0)))
        if p:
            col = RED if name == "India" else INK
            label_box(cv, name, F_LBL_S if name != "India" else F_LBL, p[0], p[1], P(t, ts, ts + 0.7), fg=col)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 560, 0, 0

T6_A = txt("THE STORY OF BHARAT", font(78), (960, 930))
T6_B = txt("Part 1  ·  The Sea at the Top of the World", F_IT, (960, 1000))
def shot6(t, dur):
    cv = space(t + 60)
    lat0, lon0 = -45, 55 + 2 * lin(t, 0, dur)
    globe200(cv, t, lat0, lon0, 0.35 + 0.25 * math.sin(t * 4))
    c = CENT["India"]
    a = GB.project(c[0], c[1], lat0, lon0); b = GB.project(c[0] + 26, c[1] + 4, lat0, lon0)
    pa = P(t, 2.6, 5.0)
    if a and b and pa > 0:
        pts = bez(a, ((a[0] + b[0]) / 2 + 40, (a[1] + b[1]) / 2), b, 40)
        comp(cv, mk(lambda d: arrowhead(d, ppoly(d, pts, pa, 16), 40)), (255, 200, 120))
    p = place("India", lat0, lon0, 90, 20)
    if p: label_box(cv, "India", F_LBL, p[0], p[1], 1, fg=RED)
    comp(cv, T6_A, PALE, 1, (P(t, 5.6, 7.0), "lr"))
    comp(cv, T6_B, PALE, 0.9, (P(t, 6.6, 7.6), "lr"))
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 520, 0, 0

FILM = Film([shot0, shot1, shot2, shot3, shot4, shot5, shot6], DUR)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts
    m.pad([0, 3, S[2], S[2] + 6, S[5], S[6] + 4, FILM.total], [0, 0.03, 0.035, 0.06, 0.045, 0.07, 0.0])
    m.tanpura(0.5, FILM.total, 0.035)
    m.add(m.crack(3), S[0] + CRACK_T, 0.5); m.add(m.boom(5, 1.2) * 0.3, S[0] + CRACK_T, 0.4)
    for k, (t0, *_rest) in enumerate(ASTEROIDS): m.add(m.boom(20 + k, 2.0), S[2] + t0, 0.25)
    rain = m.lpn(5.0, 5000, 77, hp=1500) * np.concatenate([np.linspace(0, 1, SR), np.ones(SR * 3), np.linspace(1, 0, SR)])
    m.add(rain, S[2] + 7.5, 0.12)
    m.add(m.chime(660), S[4] + 0.8, 0.12); m.add(m.chime(550), S[4] + 4.0, 0.1)
    m.add(m.chime(440, 4), S[5] + 8.6, 0.15)
    m.add(m.boom(99, 4.0), S[6] + 5.6, 0.35)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview.png")); sys.exit()
    music(os.path.join(out, "music.wav"))
    FILM.write_video(os.path.join(out, "video.mp4"))
    final = os.path.join(out, "EP01_Part1_The_Sea_at_the_Top_of_the_World.mp4")
    FILM.mux(os.path.join(out, "video.mp4"), os.path.join(out, "music.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
