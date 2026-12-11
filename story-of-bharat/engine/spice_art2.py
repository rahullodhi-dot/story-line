"""More Spice Saga illustrations (Part 2+) and SFX."""
import math, random
import numpy as np
from core import *  # noqa

TURM = (232, 160, 24); GINGER = (206, 170, 110); AUBER = (90, 40, 110); LEAF = (70, 120, 50); CLAY = (160, 82, 48)

def pot(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.chord([*S(-190, -170), *S(190, 170)], 0, 180, fill=fill)
    d.polygon([S(-190, 0), S(-150, -60), S(150, -60), S(190, 0)], fill=fill)
    d.rectangle([*S(-150, -90), *S(150, -60)], fill=fill)

def flames(d, x, y, s, t, fill=255):
    rng = random.Random(int(t * 12))
    for i in range(9):
        fx = x + (i - 4) * 38 * s; h = rng.uniform(90, 170) * s
        d.polygon([(fx - 26 * s, y), (fx + rng.uniform(-14, 14) * s, y - h), (fx + 26 * s, y)], fill=fill)

def steam(cv, x, y, t, k=1.0):
    for j in range(6):
        u = (t * 0.4 + j / 6) % 1.0
        blob(cv, x + math.sin(u * 6 + j) * 40, y - u * 300, lerp(30, 90, u), (235, 230, 220), 0.35 * (1 - u) * k)

def eggplant(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse([*S(-70, -40), *S(110, 90)], fill=fill); d.ellipse([*S(-110, -90), *S(10, 20)], fill=fill)

def eggplant_cap(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-140, -120), S(-60, -60), S(-90, -20), S(-120, -60), S(-170, -40)], fill=fill)
    d.line([S(-150, -110), S(-190, -150)], fill=fill, width=int(12 * s))

def ginger_root(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    for bx, by, rx, ry in ((-80, 0, 70, 40), (10, -10, 80, 45), (90, 15, 60, 38), (-30, -55, 40, 55), (60, -60, 35, 50), (130, -30, 35, 45)):
        d.ellipse([*S(bx - rx, by - ry), *S(bx + rx, by + ry)], fill=fill)

def turmeric_plant(d, x, y, s, prog=1.0, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    for i, a in enumerate((-110, -80, -60, -100, -70)):
        if i / 5 > prog: break
        r = math.radians(a); ln = 300 + i * 30
        tip = S(math.cos(r) * ln * (1 if i % 2 else -0.6), math.sin(r) * ln)
        mid = ((x + tip[0]) / 2 + (40 if i % 2 else -40) * s, (y + tip[1]) / 2)
        d.polygon([(x, y), (mid[0] - 40 * s, mid[1]), tip, (mid[0] + 40 * s, mid[1])], fill=fill)

def microscope_lens(cv, cx, cy, r, t, k=1.0):
    yy, xx = np.ogrid[0:H, 0:W]
    m = ((xx - cx) ** 2 + (yy - cy) ** 2) > r * r
    cv[m] *= 1 - 0.85 * k
    rng = random.Random(4)
    for i in range(60):
        a = rng.uniform(0, 6.28); rr = rng.uniform(0, r * 0.9); x = cx + math.cos(a) * rr + math.sin(t + i) * 6; y = cy + math.sin(a) * rr
        col = TURM if i % 3 == 0 else ((230, 210, 160) if i % 3 == 1 else (170, 130, 190))
        comp(cv, mk(lambda d, x=x, y=y, i=i: d.ellipse([x - 9 - i % 5, y - 7, x + 9 + i % 5, y + 7], fill=255)), col, 0.85 * k)
    comp(cv, mk(lambda d: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=14)), (30, 30, 34), k)

def pie(d, cx, cy, r, frac, fill=255):
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * frac, fill=fill)

def diya(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.chord([*S(-120, -60), *S(120, 60)], 0, 180, fill=fill); d.polygon([S(80, 0), S(160, -20), S(110, 15)], fill=fill)

def flame_small(d, x, y, s, t, fill=255):
    h = (60 + 8 * math.sin(t * 11)) * s
    d.polygon([(x - 18 * s, y), (x + 4 * math.sin(t * 7) * s, y - h), (x + 18 * s, y)], fill=fill)

def hands(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    for side in (-1, 1):
        cx = side * 110
        d.ellipse([*S(cx - 70, -40), *S(cx + 70, 120)], fill=fill)
        for k, ln in enumerate((150, 175, 170, 140)):
            fx = cx - 51 + k * 34
            d.rounded_rectangle([*S(fx - 14, -40 - ln), *S(fx + 14, 0)], radius=int(12 * s), fill=fill)
        d.rounded_rectangle([*S(cx - side * 90 - 14, -40), *S(cx - side * 70 + 14, 60)], radius=int(12 * s), fill=fill)

def mortar(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.chord([*S(-130, -100), *S(130, 140)], 0, 180, fill=fill); d.rectangle([*S(-130, 0), *S(130, 20)], fill=fill)
    d.line([S(40, 0), S(150, -160)], fill=fill, width=int(34 * s))

def patent_doc(d, x, y, s, fill=255):
    d.rectangle([x, y, x + 560 * s, y + 740 * s], fill=fill)

def palm_leaves(d, x, y, s, fill=255):
    for i in range(5):
        yy = y + i * 70 * s; d.rounded_rectangle([x, yy, x + 640 * s, yy + 52 * s], radius=int(24 * s), fill=fill)

def stamp(d, cx, cy, w, h, ang, fill=255):
    c, sn = math.cos(ang), math.sin(ang)
    pts = [(cx + px * c - py * sn, cy + px * sn + py * c) for px, py in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    d.polygon(pts, outline=fill, width=12)

def gingerbread(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse([*S(-55, -230), *S(55, -120)], fill=fill)
    d.rounded_rectangle([*S(-75, -130), *S(75, 40)], radius=int(40 * s), fill=fill)
    for a, b in (((-75, -100), (-160, -40)), ((75, -100), (160, -40)), ((-40, 30), (-80, 150)), ((40, 30), (80, 150))):
        d.line([S(*a), S(*b)], fill=fill, width=int(56 * s))

def cardamom(d, x, y, s, ang=0.0, fill=255):
    c, sn = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(30):
        a = 2 * math.pi * i / 30; px, py = 70 * math.cos(a) * s, 32 * math.sin(a) * s * (1 - 0.25 * math.cos(a))
        pts.append((x + px * c - py * sn, y + px * sn + py * c))
    d.polygon(pts, fill=fill)

# ---------------------------------------------------------------- SFX
def sfx_sizzle(m, t0, d, gain=0.12):
    n = m.lpn(d, 9000, 61, hp=2500); rng = np.random.default_rng(3)
    crack = (rng.random(len(n)) > 0.9985).astype(np.float32) * rng.uniform(0.5, 1, len(n))
    T = np.arange(len(n)) / SR; env = np.clip(T / 0.5, 0, 1) * np.clip((d - T) / 0.6, 0, 1)
    m.add((n * 0.5 + np.convolve(crack, np.exp(-np.arange(200) / 30), "same")) * env, t0, gain)
def sfx_shehnai(m, t0, d=2.6, gain=0.1, f0=440.0):
    t = Mixer.tt(d); notes = [f0, f0 * 9 / 8, f0 * 5 / 4, f0 * 9 / 8]
    f = np.repeat(notes, len(t) // len(notes) + 1)[:len(t)] * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k ** 0.7 for k in range(1, 9))
    env = np.clip(t / 0.3, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    m.add(m.norm(s * env), t0, gain)
def sfx_dholak(m, t0, d=2.6, gain=0.25):
    t = Mixer.tt(0.4); lo = m.norm(np.sin(2 * np.pi * np.cumsum(80 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 9))
    hi = m.norm(np.sin(2 * np.pi * 320 * t) * np.exp(-t * 25) + 0.3 * m.lpn(0.4, 5000, 4) * np.exp(-t * 40))
    pat = [lo, hi, hi, lo, hi, 0, hi, hi]; k = 0; tt = t0
    while tt < t0 + d:
        if not isinstance(pat[k % 8], int): m.add(pat[k % 8], tt, gain)
        tt += 0.17; k += 1
def sfx_stamp(m, t0, gain=0.6):
    t = Mixer.tt(0.8); m.add(m.norm(np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) + 0.6 * m.lpn(0.8, 1200, 8) * np.exp(-t * 20)), t0, gain)
def sfx_triumph(m, t0, gain=0.2):
    for i, f in enumerate((261.6, 329.6, 392.0, 523.3)):
        t = Mixer.tt(3.0); s = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3)) * np.exp(-t * 0.9) * np.clip(t / 0.05, 0, 1)
        m.add(m.norm(s), t0 + i * 0.12, gain)
