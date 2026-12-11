"""Reusable scene pieces: map bases, space background, noise, globe painter, date counter, silhouettes."""
import math, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from core import *  # noqa
from geo import Globe, colorize, centroid, raster_live, polys_live, unwrap

SEA_TINT = np.array([0.74, 0.82, 0.86], np.float32)
RIVER = (60, 100, 130)
PAL = {0: (36, 68, 96), 1: (208, 86, 52), 2: (196, 170, 120), 3: (150, 136, 110)}

def map_base(fl, t=0):
    land = fl.land(t)
    m = np.zeros((H, W), np.float32)
    m[land.y:land.y + land.a.shape[0], land.x:land.x + land.a.shape[1]] = land.a / 255
    base = PAPER * SEA_TINT * (1 - m[..., None]) + PAPER * m[..., None]
    L = Image.fromarray((m * 255).astype(np.uint8))
    edge = np.asarray(ImageChops.subtract(L.filter(ImageFilter.MaxFilter(5)), L), np.float32) / 255
    comp_a(base, edge * 0.85, 0, 0, INK)
    return base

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

_rs = random.Random(5)
STARS = [(_rs.uniform(0, W), _rs.uniform(0, H), _rs.random()) for _ in range(160)]
def space(t):
    cv = SPACE.copy()
    for x, y, r in STARS:
        tw = 0.45 + 0.35 * math.sin(t * 2 + r * 30)
        comp_a(cv, np.full((2 + int(r * 2), 2 + int(r * 2)), tw, np.float32), int(x), int(y), PALE)
    return cv

def paint_globe(cv, G, Ma, lat0, lon0, india_glow=0.0, coast_glow=0.0):
    """globe with live reconstruction at time Ma (quantised to 0.25 Myr)"""
    tq = int(round(Ma * 4)); R = raster_live(tq)
    lat, lon = G.view(lat0, lon0)
    cls = G.sample(R, lat, lon)
    rgb = colorize(cls, PAL)
    rgb += (G.sample(NOISE, lat, lon)[..., None] - 0.5) * 16
    if india_glow > 0:
        rgb[cls == 1] = rgb[cls == 1] * (1 - india_glow) + np.array([255, 120, 70], np.float32) * india_glow
    if coast_glow > 0:
        land = (cls > 0).astype(np.uint8) * 255
        L = Image.fromarray(land)
        e = np.asarray(ImageChops.subtract(L.filter(ImageFilter.MaxFilter(7)), L.filter(ImageFilter.MinFilter(3))), np.float32) / 255
        e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
        rgb = rgb * (1 - e[..., None] * coast_glow) + np.array([255, 90, 40], np.float32) * (e[..., None] * coast_glow)
    blob(cv, G.cx, G.cy, 560, (120, 170, 220), 0.28)
    G.render(cv, rgb)
    return tq

def place(G, Ma, pid, lat0, lon0, dx=0, dy=0):
    c = centroid(0, pid, polys_live(int(round(Ma * 4))))
    if not c: return None
    p = G.project(c[0], c[1], lat0, lon0)
    return (p[0] + dx, p[1] + dy) if p else None

def outline(G, Ma, pid, lat0, lon0, width=4):
    def f(d):
        for p in polys_live(int(round(Ma * 4))):
            if p["pid"] != pid or len(p["pts"]) < 40: continue
            pts = [G.project(la, lo, lat0, lon0) for lo, la in unwrap(p["pts"])]
            pts = [q for q in pts if q]
            if len(pts) > 2: d.line(pts + [pts[0]], fill=255, width=width, joint="curve")
    return mk(f)

@lru_cache(maxsize=512)
def _date_lay(n, size, unit):
    return txt(f"{n} {unit}", font(size), (110, 100), "lm")
def date_counter(cv, Ma, alpha=1.0, col=PALE, size=56):
    n = int(round(Ma))
    comp(cv, _date_lay(n, size, "million years ago"), col, alpha)

def pulse_ring(cv, xy, t, col, k, r0=20):
    if k <= 0: return
    comp(cv, mk(lambda d: d.ellipse([xy[0] - r0, xy[1] - r0, xy[0] + r0, xy[1] + r0], fill=255)), col, k * 0.85)
    for ph in (0, 0.5):
        pu = (t * 0.8 + ph) % 1.0; rr = r0 + 70 * pu
        comp(cv, mk(lambda d: d.ellipse([xy[0] - rr, xy[1] - rr, xy[0] + rr, xy[1] + rr], outline=255, width=4)), col, k * (1 - pu))

def card(cv, box, k, bg=(240, 228, 198)):
    c = mk(lambda d: d.rectangle(box, fill=255))
    comp(cv, c, (40, 28, 18), 0.28 * k, dx=9, dy=10)
    comp(cv, c, bg, k)
    comp(cv, mk(lambda d: d.rectangle(box, outline=255, width=3)), INK, 0.8 * k)

# ---------------------------------------------------------------- silhouettes (facing right, origin = ground under hips)
def theropod(d, x, y, s, fill=255, ph=0.0):
    S = lambda px, py: (x + px * s, y + py * s)
    body = [(-260, -120), (-150, -150), (-60, -175), (20, -185), (70, -200), (110, -230), (150, -250), (175, -262),
            (190, -282), (205, -268), (250, -258), (262, -240), (226, -228), (250, -218), (246, -206), (200, -210),
            (165, -205), (125, -175), (95, -150), (60, -128), (10, -112), (-60, -112), (-150, -118)]
    d.polygon([S(*p) for p in body], fill=fill)
    sw = math.sin(ph) * 18
    for off, k in ((0, 1), (25, -1)):
        hip = (off - 10, -130); knee = (off + 20 + k * sw, -70); foot = (off + 0 + k * sw * 1.4, 0)
        d.line([S(*hip), S(*knee), S(*foot)], fill=fill, width=int(30 * s), joint="curve")
        d.polygon([S(foot[0] - 10, -6), S(foot[0] + 45, -4), S(foot[0] + 45, 4), S(foot[0] - 10, 4)], fill=fill)
    d.line([S(120, -170), S(148, -150), S(160, -158)], fill=fill, width=int(10 * s))

def sauropod(d, x, y, s, fill=255):
    S = lambda px, py: (x + px * s, y + py * s)
    d.ellipse([*S(-150, -230), *S(150, -90)], fill=fill)
    neck = [(90, -200), (160, -300), (210, -390), (240, -440), (275, -455), (300, -448), (296, -432), (262, -428),
            (232, -380), (190, -290), (150, -170)]
    d.polygon([S(*p) for p in neck], fill=fill)
    tail = [(-140, -190), (-260, -170), (-360, -130), (-420, -100), (-360, -115), (-250, -135), (-140, -120)]
    d.polygon([S(*p) for p in tail], fill=fill)
    for lx in (-110, -60, 70, 115):
        d.rectangle([*S(lx - 20, -140), *S(lx + 20, 0)], fill=fill)

def eggs(d, x, y, s, n=7, fill=255, seed=1):
    rng = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * i / n; ex, ey = x + math.cos(a) * 40 * s, y + math.sin(a) * 22 * s
        d.ellipse([ex - 15 * s, ey - 12 * s, ex + 15 * s, ey + 12 * s], fill=fill)
