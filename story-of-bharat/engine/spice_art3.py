"""Spice Saga Part 3+ illustrations."""
import math, random
import numpy as np
from core import *  # noqa

POD = (120, 160, 70); SEED = (30, 24, 20); CHAI = (170, 110, 60); CHILLI = (196, 30, 24)

def forest(cv, t, layers=((90, (70, 92, 80)), (60, (52, 72, 60)), (30, (34, 50, 40)))):
    for j, (n, col) in enumerate(layers):
        rng = random.Random(j + 3)
        def f(d, rng=rng, n=n, j=j):
            for i in range(n // 6):
                x = rng.uniform(-50, W + 50); top = rng.uniform(150, 450) + j * 90; w = rng.uniform(14, 30) * (1 + j * 0.5)
                d.rectangle([x - w / 2, top, x + w / 2, H], fill=255)
                for k in range(4):
                    cx, cy = x + rng.uniform(-90, 90) * (1 + j * 0.4), top + rng.uniform(-40, 60); r = rng.uniform(60, 120) * (1 + j * 0.4)
                    d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=255)
        comp(cv, mk(f), col, 1)
        for k in range(5):
            blob(cv, (k * 470 + t * 30 * (j + 1)) % (W + 400) - 200, 700 - j * 80, 260, (200, 210, 205), 0.18)

def longship(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-230, -60), S(-200, 0), S(200, 0), S(240, -70), S(260, -150), S(230, -120), S(190, -30), S(-190, -30), S(-240, -130), S(-260, -110)], fill=fill)
    d.line([S(0, -30), S(0, -300)], fill=fill, width=int(8 * s)); d.rectangle([*S(-110, -280), *S(110, -120)], fill=fill)
    for k in range(-160, 170, 40): d.ellipse([*S(k - 16, -46), *S(k + 16, -14)], fill=0)

def dallah(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-90, 0), S(90, 0), S(70, -110), S(30, -150), S(40, -220), S(60, -250), S(-60, -250), S(-40, -220), S(-30, -150), S(-70, -110)], fill=fill)
    d.polygon([S(70, -110), S(180, -230), S(200, -220), S(90, -80)], fill=fill)
    d.arc([*S(-150, -200), *S(-40, -40)], 90, 270, fill=fill, width=int(16 * s))
    d.polygon([S(-20, -250), S(20, -250), S(0, -300)], fill=fill)

def cup(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-80, -140), S(80, -140), S(60, 0), S(-60, 0)], fill=fill)
    d.arc([*S(50, -120), *S(130, -30)], 270, 90, fill=fill, width=int(16 * s))
    d.ellipse([*S(-110, -10), *S(110, 20)], fill=fill)

def crown(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-110, 0), S(110, 0), S(130, -120), S(65, -60), S(0, -150), S(-65, -60), S(-130, -120)], fill=fill)
    for px, py in ((-130, -120), (0, -150), (130, -120)): d.ellipse([*S(px - 14, py - 14), *S(px + 14, py + 14)], fill=fill)

def pod_open(d, x, y, s, k, part="shell"):
    S = lambda a, b: (x + a * s, y + b * s)
    if part == "shell":
        for side in (-1, 1):
            off = side * 70 * k
            pts = [S(math.cos(a) * 150, side * math.sin(a) * 62 + off) for a in np.linspace(0, math.pi, 28)]
            pts += [S(-150, off), S(150, off)][::-1]
            d.polygon(pts, fill=255)
    else:
        rng = random.Random(2)
        for i in range(18):
            px, py = rng.uniform(-110, 110), rng.uniform(-28, 28); d.ellipse([*S(px - 14, py - 12), *S(px + 14, py + 12)], fill=255)

def amphora(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.polygon([S(-40, -320), S(40, -320), S(45, -260), S(120, -180), S(110, -40), S(30, 60), S(0, 120), S(-30, 60), S(-110, -40), S(-120, -180), S(-45, -260)], fill=fill)
    for sd in (-1, 1): d.arc([*S(sd * 40 - 70, -320), *S(sd * 40 + 70, -200)], 270 if sd > 0 else 90, 90 if sd > 0 else 270, fill=fill, width=int(14 * s))

def bun(d, x, y, s, fill=255, line=0):
    d.ellipse([x - 90 * s, y - 60 * s, x + 90 * s, y + 60 * s], fill=fill)
    d.arc([x - 60 * s, y - 40 * s, x + 60 * s, y + 40 * s], 0, 300, fill=line, width=max(2, int(8 * s)))
    d.arc([x - 30 * s, y - 20 * s, x + 30 * s, y + 20 * s], 60, 360, fill=line, width=max(2, int(8 * s)))

def bowl(d, x, y, s, fill=255):
    d.chord([x - 200 * s, y - 150 * s, x + 200 * s, y + 150 * s], 0, 180, fill=fill)

def handi(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse([*S(-200, -160), *S(200, 160)], fill=fill); d.rectangle([*S(-120, -210), *S(120, -130)], fill=fill)
    d.ellipse([*S(-150, -240), *S(150, -190)], fill=fill)

def chilli(d, x, y, s, ang=0.0, fill=255):
    c, sn = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(24):
        u = i / 23; px = -160 + 320 * u; w = 40 * math.sin(math.pi * min(1, u * 1.3)) * (1 - 0.6 * u)
        pts.append((px, -w + 40 * u * u))
    pts += [(px, -yy + 2 * (40 * ((px + 160) / 320) ** 2)) for px, yy in reversed(pts)]
    d.polygon([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts], fill=fill)

def chilli_stem(d, x, y, s, ang=0.0, fill=255):
    c, sn = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    d.line([P(-160, 0), P(-200, -30), P(-215, -70)], fill=fill, width=max(2, int(14 * s)))
    d.polygon([P(-170, -25), P(-150, 25), P(-185, 15)], fill=fill)

def bars(d, x0, y0, items, maxh, k, w=120, gap=80):
    for i, v in enumerate(items):
        x = x0 + i * (w + gap); h = maxh * v * k
        d.rectangle([x, y0 - h, x + w, y0], fill=255)
