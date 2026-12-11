"""Animated vertical maps for Reel 06 (Chai-Samosa).

Land is drawn as one fill with no country borders, so no disputed border line ever shows.
India state lines are drawn only south of 31.5N (see feedback-india-map memory).
"""
import json, math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
NE = os.path.join(HERE, "..", "maps", "ne")
W, H = 1080, 1920
SEA_T, SEA_B = (24, 52, 66), (12, 28, 40)
LAND = (214, 196, 158)
LAND_EDGE = (120, 98, 70)
GOLD = (236, 176, 58)
RED = (214, 64, 44)
INK = (40, 28, 20)
F = "C:/Windows/Fonts/"


def font(size, bold=True):
    return ImageFont.truetype(F + ("georgiab.ttf" if bold else "georgia.ttf"), size)


_ADM = None


def admin1():
    global _ADM
    if _ADM is None:
        _ADM = json.load(open(os.path.join(NE, "ne_10m_admin1.geojson"), encoding="utf-8"))["features"]
    return _ADM


def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [p[0] for p in geom["coordinates"]]
    return []


class Base:
    """Pre-rendered big map in a scaled equirectangular projection."""

    def __init__(self, name, lon0, lon1, lat0, lat1, k, latc):
        self.lon0, self.lat1, self.k, self.c = lon0, lat1, k, math.cos(math.radians(latc))
        self.w = int((lon1 - lon0) * self.c * k)
        self.h = int((lat1 - lat0) * k)
        cache = os.path.join(HERE, "build", f"map_{name}.png")
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        if os.path.exists(cache):
            self.img = cv2.imread(cache)
            return
        im = Image.new("RGB", (self.w, self.h))
        g = np.linspace(0, 1, self.h)[:, None]
        sea = (np.array(SEA_T) * (1 - g) + np.array(SEA_B) * g)[:, None, :].repeat(self.w, 1)
        im = Image.fromarray(sea.astype(np.uint8))
        mask = Image.new("L", (self.w, self.h), 0)
        md = ImageDraw.Draw(mask)
        for f in admin1():
            for r in rings(f["geometry"]):
                lo = [p[0] for p in r]; la = [p[1] for p in r]
                if max(lo) < lon0 - 1 or min(lo) > lon1 + 1 or max(la) < lat0 - 1 or min(la) > lat1 + 1:
                    continue
                md.polygon([self.xy(*p) for p in r], fill=255)
        # coast glow + land with paper grain
        glow = mask.filter(ImageFilter.GaussianBlur(10))
        im = Image.composite(Image.new("RGB", im.size, (70, 110, 120)), im, glow.point(lambda v: int(v * 0.45)))
        rng = np.random.default_rng(4)
        grain = (rng.normal(0, 6, (self.h, self.w, 1)) + np.array(LAND)).clip(0, 255).astype(np.uint8)
        im = Image.composite(Image.fromarray(grain), im, mask)
        edge = mask.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
        im = Image.composite(Image.new("RGB", im.size, LAND_EDGE), im, edge)
        self.img = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        cv2.imwrite(cache, self.img)

    def xy(self, lon, lat):
        return ((lon - self.lon0) * self.c * self.k, (self.lat1 - lat) * self.k)


def view(base, cx, cy, z):
    """Crop the base around base-pixel (cx, cy) with zoom z (1 = base pixels)."""
    hw, hh = W / 2 / z, H / 2 / z
    bh, bw = base.img.shape[:2]
    cx = min(max(cx, hw), bw - hw) if bw > 2 * hw else bw / 2
    cy = min(max(cy, hh), bh - hh) if bh > 2 * hh else bh / 2
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    fr = cv2.warpAffine(base.img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return fr, (lambda x, y: (W / 2 + (x - cx) * z, H / 2 + (y - cy) * z))


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def path_pts(base, ll, n=400):
    """Smooth path through lon/lat waypoints (Catmull-Rom) in base pixels."""
    P = np.array([base.xy(*p) for p in ll], float)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n // (len(P) - 3), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def overlay(fr, draw_fn):
    im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im, "RGBA")
    draw_fn(d)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def label(d, x, y, text, size=54, fg=(250, 240, 220), a=1.0, box=True):
    f = font(size)
    l, t, r, b = d.textbbox((x, y), text, font=f, anchor="mm")
    if box:
        d.rounded_rectangle([l - 18, t - 12, r + 18, b + 12], 12, fill=(20, 14, 10, int(190 * a)))
    d.text((x, y), text, font=f, anchor="mm", fill=fg + (int(255 * a),))


def dot(d, x, y, r, col, a=1.0):
    d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=(255, 255, 255, int(200 * a)))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(255 * a),))


def route(d, pts, k, col=RED, width=12):
    n = max(2, int(len(pts) * k))
    seg = [tuple(p) for p in pts[:n]]
    d.line(seg, fill=(255, 255, 255, 140), width=width + 8, joint="curve")
    d.line(seg, fill=col + (255,), width=width, joint="curve")
    if n >= 2:
        (x0, y0), (x1, y1) = seg[-2], seg[-1]
        ang = math.atan2(y1 - y0, x1 - x0); s = 34
        tri = [(x1 + s * math.cos(ang), y1 + s * math.sin(ang)),
               (x1 + s * 0.8 * math.cos(ang + 2.4), y1 + s * 0.8 * math.sin(ang + 2.4)),
               (x1 + s * 0.8 * math.cos(ang - 2.4), y1 + s * 0.8 * math.sin(ang - 2.4))]
        d.polygon(tri, fill=col + (255,))


# ------------------------------------------------------------------ map 1: Central Asia -> Delhi
_B = {}


def m_central_asia(t):
    """t in 0..1 over the shot."""
    b = _B.get(1) or _B.setdefault(1, Base("ca2", 36, 104, -6, 66, 48, 30))
    pts = path_pts(b, [(66.96, 39.65), (69.17, 34.53), (71.6, 34.0), (74.34, 31.55), (77.21, 28.61)])
    cx0, cy0 = b.xy(66, 34); cx1, cy1 = b.xy(71, 31)
    e = ease(t)
    fr, P = view(b, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, 0.62 + 0.18 * e)
    rk = ease((t - 0.08) / 0.7)

    def dr(d):
        label(d, *P(*b.xy(55, 32.5)), "PERSIA", 50, a=ease(t / 0.15))
        label(d, *P(*b.xy(64, 42.5)), "CENTRAL ASIA", 50, a=ease(t / 0.15))
        route(d, [P(*p) for p in pts], rk)
        label(d, *P(*b.xy(79, 21)), "INDIA", 50, a=ease(t / 0.15))
        dot(d, *P(*b.xy(66.96, 39.65)), 12, GOLD)
        if rk > 0.98:
            a = ease((t - 0.78) / 0.12)
            dot(d, *P(*b.xy(77.21, 28.61)), 16, GOLD, a)
            label(d, P(*b.xy(77.21, 28.61))[0], P(*b.xy(77.21, 28.61))[1] + 80, "DELHI COURT", 56, GOLD, a)
    return overlay(fr, dr)


# ------------------------------------------------------------------ map 2: Portugal -> Goa
def m_portugal(t):
    b = _B.get(2) or _B.setdefault(2, Base("pt2", -40, 100, -60, 80, 16, 0))
    wps = [(-9.14, 38.72), (-17, 28), (-20, 10), (-12, -10), (4, -30), (18.5, -35.5), (32, -30), (42, -15),
           (50, 0), (62, 10), (73.8, 15.5)]
    pts = path_pts(b, wps, 600)
    rk = ease((t - 0.05) / 0.8)
    i = min(len(pts) - 1, int(len(pts) * rk))
    hx, hy = pts[i]
    cx0, cy0 = b.xy(35, 5)
    fr, P = view(b, cx0 * 0.5 + hx * 0.5, cy0 * 0.5 + hy * 0.5, 0.95)

    def dr(d):
        label(d, *P(*b.xy(-9.14, 44)), "PORTUGAL", 46, a=ease(t / 0.12))
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=10)
        dot(d, *P(*b.xy(-9.14, 38.72)), 11, GOLD)
        if rk > 0.98:
            a = ease((t - 0.85) / 0.1)
            dot(d, *P(*b.xy(73.8, 15.5)), 15, GOLD, a)
            label(d, P(*b.xy(73.8, 15.5))[0], P(*b.xy(73.8, 15.5))[1] + 75, "GOA", 56, GOLD, a)
    return overlay(fr, dr)


# ------------------------------------------------------------------ map 3: Assam
_ST = None


def m_assam(t):
    global _ST
    b = _B.get(3) or _B.setdefault(3, Base("as", 74, 104, 4, 40, 70, 25))
    if _ST is None:
        _ST = json.load(open(os.path.join(NE, "india_states.geojson"), encoding="utf-8"))["features"]
    e = ease(t / 0.8)
    cx0, cy0 = b.xy(85, 22); cx1, cy1 = b.xy(92.9, 26.2)
    fr, P = view(b, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, 0.9 + 0.75 * e)

    def dr(d):
        for f in _ST:
            for r in rings(f["geometry"]):
                if max(p[1] for p in r) > 31.5:
                    continue
                pts = [P(*b.xy(*p)) for p in r]
                if f["properties"]["name"] == "Assam":
                    a = ease((t - 0.15) / 0.3)
                    d.polygon(pts, fill=GOLD + (int(230 * a),), outline=(120, 60, 10, 255))
                else:
                    d.line(pts + [pts[0]], fill=(120, 98, 70, 150), width=2)
        a = ease((t - 0.35) / 0.2)
        x, y = P(*b.xy(92.9, 26.2))
        label(d, x, y - 150, "ASSAM", 70, GOLD, a)
        label(d, x, y + 140, "wild tea grew here", 44, (250, 240, 220), a)
    return overlay(fr, dr)


MAPS = {"central_asia": m_central_asia, "portugal": m_portugal, "assam": m_assam}

if __name__ == "__main__":
    import sys
    out = os.path.join(HERE, "build"); os.makedirs(out, exist_ok=True)
    tiles = []
    for name, fn in MAPS.items():
        for t in (0.1, 0.5, 1.0):
            tiles.append(cv2.resize(fn(t), (270, 480)))
    rows = [np.hstack(tiles[i:i + 3]) for i in range(0, 9, 3)]
    cv2.imwrite(os.path.join(HERE, "maps_preview.jpg"), np.hstack(rows))
    print("ok")
