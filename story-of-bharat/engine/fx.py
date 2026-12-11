"""Punchy hook effects + new silhouettes for Hindi episodes."""
import math, random
from functools import lru_cache
import numpy as np
from core import *  # noqa

@lru_cache(maxsize=256)
def _f(size, kind):
    return font(size, kind)

def punch(cv, text, xy, t, t0, size=110, col=PALE, kind="hi_b", dur=None, shadow=True):
    """text pops in (scale 1.35 -> 1.0) at t0; optional fade-out after dur"""
    if t < t0: return
    k = ease((t - t0) / 0.25)
    a = k if dur is None else k * (1 - ease((t - t0 - dur) / 0.3))
    if a <= 0.01: return
    s = int(size * (1.35 - 0.35 * k))
    lay = txt(text, _f(s, kind), xy)
    if shadow: comp(cv, lay, (8, 6, 4), 0.6 * a, dx=5, dy=6)
    comp(cv, lay, col, a)

def flash(cv, t, t0, d=0.18, col=(255, 245, 225)):
    if t0 <= t < t0 + d:
        a = 1 - (t - t0) / d
        cv *= 1 - 0.85 * a; cv += np.asarray(col, np.float32) * 0.85 * a

def dna(d, cx, cy, h, w, ph):
    """vertical double helix, returns nothing; draws strands+rungs onto L-mask d"""
    n = 60; s1, s2 = [], []
    for i in range(n + 1):
        y = cy - h / 2 + h * i / n; a = ph + i / n * 4 * math.pi
        s1.append((cx + math.sin(a) * w, y)); s2.append((cx - math.sin(a) * w, y))
        if i % 3 == 0: d.line([s1[-1], s2[-1]], fill=150, width=4)
    d.line(s1, fill=255, width=10, joint="curve"); d.line(s2, fill=255, width=10, joint="curve")

def human(d, x, y, s, ph=0.0, stoop=0.0, spear=True, fill=255):
    """walking hominin silhouette facing right; y = ground"""
    S = lambda px, py: (x + px * s, y + py * s)
    sw = math.sin(ph) * 22
    lean = stoop * 18
    d.line([S(0, -95), S(-sw, 0)], fill=fill, width=int(17 * s)); d.line([S(0, -95), S(sw, 0)], fill=fill, width=int(17 * s))
    d.polygon([S(-17, -100), S(17, -100), S(14 + lean, -175), S(-12 + lean, -178)], fill=fill)
    hx = lean + 6
    d.ellipse([*S(hx - 16, -212), *S(hx + 16, -176)], fill=fill)
    if stoop > 0: d.polygon([S(hx + 4, -204), S(hx + 22, -200), S(hx + 14, -194)], fill=fill)  # heavy brow
    d.line([S(lean, -165), S(lean + 30 - sw * 0.4, -125)], fill=fill, width=int(11 * s))
    if spear:
        d.line([S(lean + 26, -128), S(lean + 70, -250)], fill=fill, width=int(5 * s))
        d.polygon([S(lean + 66, -244), S(lean + 80, -276), S(lean + 74, -240)], fill=fill)

def handaxe(d, cx, cy, s, fill=255, facet=0):
    pts = [(cx, cy - 120 * s), (cx + 42 * s, cy - 50 * s), (cx + 62 * s, cy + 40 * s), (cx + 40 * s, cy + 100 * s),
           (cx, cy + 115 * s), (cx - 40 * s, cy + 100 * s), (cx - 62 * s, cy + 40 * s), (cx - 42 * s, cy - 50 * s)]
    d.polygon(pts, fill=fill)
    if facet:
        for (a, b) in [((0, -100), (30, -20)), ((0, -100), (-30, -20)), ((-50, 30), (0, 60)), ((50, 30), (0, 60)), ((0, 60), (0, 105))]:
            d.line([(cx + a[0] * s, cy + a[1] * s), (cx + b[0] * s, cy + b[1] * s)], fill=facet, width=max(2, int(4 * s)))

def skullcap(d, cx, cy, s, fill=255):
    pts = []
    for i in range(41):
        a = math.pi + math.pi * i / 40
        pts.append((cx + 150 * s * math.cos(a), cy + 95 * s * math.sin(a)))
    pts += [(cx + 150 * s, cy + 6 * s), (cx + 120 * s, cy + 22 * s), (cx + 60 * s, cy + 16 * s), (cx - 40 * s, cy + 20 * s), (cx - 150 * s, cy + 8 * s)]
    d.polygon(pts, fill=fill)
    d.polygon([(cx + 118 * s, cy - 6 * s), (cx + 172 * s, cy + 4 * s), (cx + 150 * s, cy + 24 * s), (cx + 110 * s, cy + 18 * s)], fill=fill)  # brow ridge

def footprints(d, pts, n, s=1.0, fill=255):
    for i in range(n):
        if i >= len(pts) - 1: break
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        a = math.atan2(y1 - y0, x1 - x0); side = 1 if i % 2 else -1
        ox, oy = -math.sin(a) * 9 * side * s, math.cos(a) * 9 * side * s
        cx, cy = x0 + ox, y0 + oy
        d.ellipse([cx - 7 * s, cy - 5 * s, cx + 7 * s, cy + 5 * s], fill=fill)
