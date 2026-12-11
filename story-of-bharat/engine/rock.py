"""Procedural sandstone rock wall + Bhimbetka-style ochre paintings (bison, tiger, deer, elephant, hunters, dancers)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from core import *  # noqa

OCHRE = (168, 52, 30); WHITE_P = (232, 222, 200)

def _up(a, w, h):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255

def make_rock(w=2400, h=1400, seed=3):
    rng = np.random.default_rng(seed)
    base = np.array([186, 124, 80], np.float32)
    t = 0.3 * _up(rng.random((8, 14)), w, h) + 0.35 * _up(rng.random((40, 70)), w, h) + 0.35 * _up(rng.random((300, 520)), w, h)
    strata = 0.5 + 0.5 * np.sin(np.linspace(0, 38, h)[:, None] + 3 * _up(rng.random((6, 10)), w, h))
    img = base * (0.62 + 0.5 * t[..., None]) * (0.9 + 0.12 * strata[..., None])
    img += rng.normal(0, 7, (h, w, 1))
    dark = _up(rng.random((12, 20)), w, h) ** 3
    img *= (1 - 0.2 * dark)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    r = random.Random(seed)
    for _ in range(9):
        x, y = r.uniform(0, w), r.uniform(0, h); pts = [(x, y)]
        for _ in range(r.randint(8, 30)):
            x += r.uniform(-30, 30); y += r.uniform(5, 40); pts.append((x, y))
        d.line(pts, fill=(96, 62, 42), width=r.randint(2, 4))
    return np.asarray(im, np.float32)

ERO = None
def erosion():
    global ERO
    if ERO is None:
        rng = np.random.default_rng(9)
        e = 0.6 * _up(rng.random((60, 106)), W, H) + 0.4 * _up(rng.random((240, 426)), W, H)
        ERO = np.clip((e - 0.25) * 1.6, 0.15, 1.0).astype(np.float32)
    return ERO

def paint(cv, lay, color, alpha=0.9):
    """comp painting layer with weathering noise"""
    if lay is None or alpha <= 0.01: return
    from PIL import ImageFilter
    lay = Lay(np.asarray(Image.fromarray(lay.a).filter(ImageFilter.MaxFilter(5))), lay.x, lay.y)
    e = erosion()[lay.y:lay.y + lay.a.shape[0], lay.x:lay.x + lay.a.shape[1]]
    a = lay.a.astype(np.float32) / 255 * alpha
    a = a[:e.shape[0], :e.shape[1]] * e
    comp_a(cv, a, lay.x, lay.y, color)

def torch(cv, cx, cy, r, t, strength=1.0):
    """warm flickering torch light; darkens outside radius"""
    yy, xx = np.ogrid[0:H, 0:W]
    fl = 1 + 0.05 * math.sin(t * 13) + 0.03 * math.sin(t * 29)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (r * fl)
    light = np.clip(1.2 - d ** 2.2, 0.08, 1.2).astype(np.float32)
    lt = 1 - strength + strength * light
    cv *= lt[..., None] * np.array([1.0, 0.92, 0.8], np.float32)[None, None, :] ** (strength * (1 - np.clip(lt, 0, 1)[..., None]))

# ---------------------------------------------------------------- figures (draw into L masks, facing right)
def bison(d, x, y, s, hatch=True):
    S = lambda a, b: (x + a * s, y + b * s)
    body = [S(-110, -10), S(-90, -60), S(-30, -95), S(30, -90), S(80, -70), S(110, -40), S(118, 0), S(90, 20), S(-90, 20)]
    d.line(body + [body[0]], fill=255, width=int(8 * s), joint="curve")
    d.polygon([S(95, -60), S(140, -55), S(150, -20), S(120, 0)], fill=255)          # head
    d.line([S(132, -58), S(150, -88), S(165, -80)], fill=255, width=int(7 * s))      # horn
    for lx in (-80, -50, 50, 85):
        d.line([S(lx, 15), S(lx + 4, 75)], fill=255, width=int(9 * s))
    d.line([S(-110, -10), S(-140, 10), S(-135, 40)], fill=255, width=int(5 * s))     # tail
    if hatch:
        for k in range(-90, 100, 18):
            d.line([S(k, -75), S(k + 30, 10)], fill=255, width=int(3 * s))

def deer(d, x, y, s):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-70, -40), S(50, -48), S(70, -20), S(40, 0), S(-70, -2)], fill=255)
    d.line([S(55, -40), S(85, -95)], fill=255, width=int(10 * s)); d.ellipse([*S(78, -110), *S(108, -90)], fill=255)
    for a in ((90, -108, 70, -150), (90, -108, 110, -150), (80, -130, 60, -140), (100, -130, 120, -140)):
        d.line([S(a[0], a[1]), S(a[2], a[3])], fill=255, width=int(4 * s))
    for lx in (-55, -35, 30, 45):
        d.line([S(lx, -5), S(lx + 6, 60)], fill=255, width=int(6 * s))

def tiger(d, x, y, s):
    S = lambda a, b: (x + a * s, y + b * s)
    body = [S(-120, -30), S(80, -40), S(115, -20), S(100, 10), S(-120, 10)]
    d.line(body + [body[0]], fill=255, width=int(7 * s))
    d.ellipse([*S(95, -60), *S(145, -10)], fill=255)
    for k in range(-100, 80, 22):
        d.line([S(k, -36), S(k + 8, 8)], fill=255, width=int(6 * s))
    for lx in (-100, -70, 50, 80):
        d.line([S(lx, 8), S(lx + 4, 60)], fill=255, width=int(8 * s))
    d.line([S(-120, -25), S(-170, -60), S(-185, -40)], fill=255, width=int(6 * s))

def elephant(d, x, y, s):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse([*S(-110, -110), *S(100, 10)], outline=255, width=int(8 * s))
    d.ellipse([*S(70, -120), *S(150, -40)], outline=255, width=int(8 * s))
    d.line([S(140, -70), S(170, -10), S(160, 40)], fill=255, width=int(10 * s), joint="curve")
    for lx in (-80, -40, 30, 70):
        d.line([S(lx, 0), S(lx, 70)], fill=255, width=int(16 * s))
    for k in range(-90, 90, 20):
        d.line([S(k, -95), S(k, -5)], fill=255, width=int(3 * s))

def hunter(d, x, y, s, ph=0.0, bow=True):
    S = lambda a, b: (x + a * s, y + b * s)
    sw = math.sin(ph) * 22
    d.ellipse([*S(-10, -130), *S(10, -110)], fill=255)
    d.line([S(0, -110), S(0, -55)], fill=255, width=int(6 * s))
    d.line([S(0, -55), S(-18 - sw, 0)], fill=255, width=int(6 * s)); d.line([S(0, -55), S(18 + sw, 0)], fill=255, width=int(6 * s))
    if bow:
        d.arc([*S(22, -125), *S(52, -55)], 270, 90, fill=255, width=int(4 * s))
        d.line([S(0, -95), S(36, -92)], fill=255, width=int(5 * s)); d.line([S(-20, -92), S(70, -92)], fill=255, width=int(3 * s))
    else:
        d.line([S(0, -95), S(30, -80)], fill=255, width=int(5 * s)); d.line([S(-30, -60), S(80, -120)], fill=255, width=int(4 * s))

def dancers(d, x, y, n, s, ph):
    pts = []
    for i in range(n):
        cx = x + i * 60 * s; cy = y + math.sin(ph + i * 0.9) * 8 * s
        S = lambda a, b, cx=cx, cy=cy: (cx + a * s, cy + b * s)
        lift = math.sin(ph * 2 + i) * 15
        d.ellipse([*S(-10, -130), *S(10, -110)], fill=255)
        d.line([S(0, -110), S(0, -55)], fill=255, width=int(6 * s))
        d.line([S(0, -55), S(-16, 0)], fill=255, width=int(6 * s)); d.line([S(0, -55), S(16, -lift * 0.5)], fill=255, width=int(6 * s))
        pts.append((S(0, -92), S(-30, -80 - lift), S(30, -80 + lift)))
    for i in range(n):
        d.line([pts[i][0], pts[i][1]], fill=255, width=int(5 * s)); d.line([pts[i][0], pts[i][2]], fill=255, width=int(5 * s))

def handprint(d, x, y, s):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse([*S(-38, -30), *S(38, 50)], fill=255)
    for ang, ln in ((-60, 70), (-25, 85), (0, 90), (25, 82), (65, 55)):
        a = math.radians(ang - 90); bx, by = 0, -20
        d.line([S(bx, by), S(bx + math.cos(a) * ln, by + math.sin(a) * ln)], fill=255, width=int(16 * s))
