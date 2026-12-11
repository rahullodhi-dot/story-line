"""Silhouettes/illustrations + SFX for The Spice Saga."""
import math, random
import numpy as np
from core import *  # noqa

GOLD = (222, 176, 70); PEPPER = (46, 34, 28)

def caravel(d, x, y, s, fill=255, cross=True):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-150, -10), S(150, -10), S(175, -45), S(120, 40), S(-120, 40), S(-170, -50)], fill=fill)   # hull
    d.polygon([S(-170, -50), S(-120, -55), S(-110, -10), S(-160, -10)], fill=fill)                           # stern castle
    for mx, h, w in ((-60, 230, 70), (30, 270, 85), (115, 190, 55)):
        d.line([S(mx, -10), S(mx, -10 - h)], fill=fill, width=max(2, int(6 * s)))
        top, bot = -10 - h + 20, -40
        d.polygon([S(mx - w, top), S(mx + w, top), S(mx + w * 0.9, bot), S(mx - w * 0.9, bot)], fill=fill)
        if cross:
            cy = (top + bot) / 2; c = 0
            d.rectangle([*S(mx - 8, cy - 40), *S(mx + 8, cy + 40)], fill=c); d.rectangle([*S(mx - 34, cy - 8), *S(mx + 34, cy + 8)], fill=c)
    d.polygon([S(30, -280), S(80, -270), S(30, -258)], fill=fill)

def dhow(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-130, -5), S(130, -15), S(100, 30), S(-100, 30)], fill=fill)
    d.line([S(-10, -5), S(10, -200)], fill=fill, width=max(2, int(5 * s)))
    d.polygon([S(-120, -40), S(60, -230), S(40, -20)], fill=fill)

def galley(d, x, y, s, fill=255, ph=0.0):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-170, -20), S(150, -20), S(200, -60), S(170, 10), S(-140, 25), S(-190, -40)], fill=fill)
    d.line([S(0, -20), S(0, -230)], fill=fill, width=max(2, int(6 * s)))
    d.polygon([S(-90, -220), S(90, -220), S(80, -60), S(-80, -60)], fill=fill)
    for k in range(-120, 130, 28):
        a = math.sin(ph + k * 0.05) * 18
        d.line([S(k, 0), S(k - 20 + a, 70)], fill=fill, width=max(1, int(3 * s)))

def palm(d, x, y, s, lean=0.15, fill=255, t=0.0):
    S = lambda a, b: (x + a * s, y + b * s)
    pts = [S(lean * 300 * (u ** 1.5), -380 * u) for u in (i / 12 for i in range(13))]
    d.line(pts, fill=fill, width=max(3, int(14 * s)), joint="curve")
    tx, ty = pts[-1]
    for i in range(7):
        a = math.radians(-180 + i * 30 + math.sin(t * 1.5 + i) * 4)
        d.line([(tx, ty)] + [(tx + math.cos(a) * 150 * s * u, ty + math.sin(a) * 150 * s * u + 60 * s * u * u) for u in (0.3, 0.6, 1.0)],
               fill=fill, width=max(2, int(9 * s)), joint="curve")

def waves(cv, t, y0, col, amp=10, alpha=1.0, speed=1.0, n=3):
    for j in range(n):
        yb = y0 + j * 40
        pts = [(0, H)] + [(x, yb + math.sin(x / (90 + 20 * j) + t * speed * (1.4 + 0.3 * j)) * amp) for x in range(0, W + 1, 20)] + [(W, H)]
        c = tuple(max(0, v - j * 14) for v in col)
        comp(cv, mk(lambda d, pts=pts: d.polygon(pts, fill=255)), c, alpha)

def peppercorn(d, x, y, r, fill=255):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

def pile(d, cx, cy, n, r, seed=1, w=260):
    rng = random.Random(seed)
    for i in range(n):
        u = rng.random(); x = cx + (rng.random() - 0.5) * w * (1 - u * 0.7); y = cy - u * w * 0.5 + rng.uniform(-6, 6)
        peppercorn(d, x, y, r * rng.uniform(0.8, 1.15))

def grinder(d, x, y, s, ang, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-70, 0), S(70, 0), S(60, -120), S(45, -190), S(70, -260), S(55, -330), S(-55, -330), S(-70, -260), S(-45, -190), S(-60, -120)], fill=fill)
    d.ellipse([*S(-22, -372), *S(22, -328)], fill=fill)
    for k in range(4):
        a = ang + k * math.pi / 2; d.line([S(0, -350), S(math.cos(a) * 40, -350 + math.sin(a) * 10)], fill=0, width=max(1, int(4 * s)))

def vine(d, x0, y0, prog, t, s=1.0, fill=255, berry=0):
    n = int(40 * prog); pts = []
    for i in range(n + 1):
        u = i / 40; pts.append((x0 + math.sin(u * 7 + 0.5) * 60 * s, y0 - u * 760 * s))
    if len(pts) > 1: d.line(pts, fill=fill, width=max(2, int(10 * s)), joint="curve")
    for i in range(3, n, 4):
        px, py = pts[i]; side = 1 if (i // 4) % 2 else -1
        lx, ly = px + side * 70 * s, py - 20 * s
        d.polygon([(px, py), (lx - side * 20 * s, ly - 40 * s), (lx + side * 40 * s, ly), (lx - side * 10 * s, ly + 40 * s)], fill=fill)
        if berry and i % 8 == 3:
            for k in range(9):
                d.ellipse([px - side * 30 * s - 7 * s, py + k * 14 * s - 7 * s, px - side * 30 * s + 7 * s, py + k * 14 * s + 7 * s], fill=berry)

def sarcophagus(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-70, -470), S(70, -470), S(150, -330), S(140, -260), S(120, -240), S(110, 0), S(80, 70), S(-80, 70), S(-110, 0), S(-120, -240), S(-140, -260), S(-150, -330)], fill=fill)
    d.polygon([S(-12, -300), S(12, -300), S(18, -150), S(-18, -150)], fill=0)
    for k in range(-80, 81, 32): d.line([S(k, -220), S(k * 0.8, -40)], fill=0, width=max(1, int(3 * s)))

def profile(d, x, y, s, fill=255, band=0):
    S = lambda a, b: (x + a * s, y + b * s)
    pts = [(-260, -300), (-40, -330), (40, -300), (80, -240), (92, -170), (88, -120), (140, -55), (150, -35), (118, -25), (112, 0), (124, 12), (110, 40),
           (112, 70), (92, 92), (70, 100), (60, 150), (50, 260), (-260, 260)]
    d.polygon([S(a, b) for a, b in pts], fill=fill)
    if band is not None:
        for k in range(-280, 260, 34):
            d.line([S(-260, k), S(-30, k + 24)], fill=band, width=max(2, int(5 * s)))
    d.line([S(40, -150), S(78, -148)], fill=band if band is not None else 0, width=max(2, int(5 * s)))
def coin(d, x, y, r, fill=255, hole=0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    d.ellipse([x - r * 0.82, y - r * 0.82, x + r * 0.82, y + r * 0.82], outline=hole, width=max(1, int(r * 0.06)))
    d.polygon([(x - r * 0.3, y - r * 0.5), (x + r * 0.15, y - r * 0.55), (x + r * 0.32, y - r * 0.2), (x + r * 0.42, y - r * 0.05), (x + r * 0.25, y + r * 0.05),
               (x + r * 0.28, y + r * 0.35), (x - r * 0.3, y + r * 0.45)], fill=hole)

def rome_walls(d, s=1.0, fill=255):
    d.rectangle([0, 700, W, H], fill=fill)
    x = 0
    while x < W: d.rectangle([x, 660, x + 50, 700], fill=fill); x += 90
    for tx in (220, 820, 1420):
        d.rectangle([tx, 540, tx + 160, 700], fill=fill); xx = tx
        while xx < tx + 160: d.rectangle([xx, 505, xx + 30, 540], fill=fill); xx += 52

def soldier_spear(d, x, y, s, fill=255, ph=0.0):
    S = lambda a, b: (x + a * s, y + b * s)
    sw = math.sin(ph) * 14
    d.ellipse([*S(-12, -150), *S(12, -126)], fill=fill); d.polygon([S(-16, -160), S(16, -160), S(0, -185)], fill=fill)
    d.rectangle([*S(-12, -126), *S(12, -60)], fill=fill)
    d.line([S(0, -60), S(-12 - sw, 0)], fill=fill, width=int(9 * s)); d.line([S(0, -60), S(12 + sw, 0)], fill=fill, width=int(9 * s))
    d.line([S(14, -40), S(30, -230)], fill=fill, width=int(4 * s)); d.polygon([S(26, -230), S(34, -230), S(30, -255)], fill=fill)
    d.ellipse([*S(-40, -120), *S(-4, -64)], fill=fill)

def turmeric(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse([*S(-150, -45), *S(40, 45)], fill=fill)
    for bx, by, a, ln, w in ((-110, -20, -100, 95, 34), (-50, -25, -75, 120, 36), (10, -15, -40, 115, 34), (20, 10, 25, 105, 32), (-80, 25, 110, 80, 30), (-130, 15, 160, 70, 30)):
        r = math.radians(a); X, Y = S(bx, by)
        ex, ey = X + math.cos(r) * ln * s, Y + math.sin(r) * ln * s
        d.line([(X, Y), (ex, ey)], fill=fill, width=int(w * s)); d.ellipse([ex - w * s / 2, ey - w * s / 2, ex + w * s / 2, ey + w * s / 2], fill=fill)
    for k in range(-140, 40, 22): d.line([S(k, -40), S(k + 4, 40)], fill=0, width=max(1, int(3 * s)))
# ---------------------------------------------------------------- SFX
def sfx_waves(m, t0, d, gain=0.12):
    n = m.lpn(d, 700, 31); T = np.arange(len(n)) / SR
    env = (0.55 + 0.45 * np.sin(2 * np.pi * T / 3.2) ** 2) * np.clip(T / 1.0, 0, 1) * np.clip((d - T) / 1.0, 0, 1)
    m.add(n * env, t0, gain)
def sfx_creak(m, t0, gain=0.15, seed=5):
    t = Mixer.tt(0.7); f = 180 + 60 * np.sin(2 * np.pi * 2.5 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 3) * (0.5 + 0.5 * np.random.default_rng(seed).random(len(t)))
    m.add(m.norm(s) * 0.6, t0, gain)
def sfx_grind(m, t0, d=1.8, gain=0.35):
    for k in range(int(d / 0.12)):
        m.add(m.crack(400 + k, 0.08), t0 + k * 0.12 + random.Random(k).uniform(0, 0.03), gain * random.Random(k + 9).uniform(0.6, 1.0))
def sfx_coin(m, t0, gain=0.25):
    t = Mixer.tt(1.4)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (3 + i)) / (1 + i * 0.4) for i, f in enumerate((2093, 2637, 3136, 4186, 5274)))
    m.add(m.norm(s), t0, gain); m.add(m.norm(s), t0 + 0.12, gain * 0.7)
def sfx_drums(m, t0, d, gain=0.35):
    t = Mixer.tt(0.6); f = 50 + 70 * np.exp(-t * 16); dr = m.norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7))
    pat = [1, 0, 0.6, 0, 1, 0.5, 0.7, 0.4]; k = 0; tt = t0
    while tt < t0 + d:
        if pat[k % 8]: m.add(dr, tt, gain * pat[k % 8])
        tt += 0.28; k += 1
