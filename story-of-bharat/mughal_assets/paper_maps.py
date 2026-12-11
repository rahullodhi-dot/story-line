"""School-atlas style paper maps for the Mughal documentary (16:9).

Look: cream paper, light blue sea, pastel Indian states with thin dark state
borders and state names, neighbouring lands in grey-beige, blue rivers, city dots.

India map rules (feedback-india-map):
- India views fade to dark above 31.5N, and J&K / Ladakh are never filled or stroked.
- The Kashmir zone (J&K, Ladakh, the KAS polygon, Northern Areas, Azad Kashmir) is
  painted plain land with no internal lines on every base, so no disputed line is drawn.
"""
import json, math, os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
NE = os.path.join(HERE, "..", "maps", "ne")
CACHE = os.path.join(HERE, "build"); os.makedirs(CACHE, exist_ok=True)
W, H = 1920, 1080

SEA = (178, 212, 228)
NEIGH = (226, 219, 198)
NEIGH_LINE = (150, 138, 118)
STATE_LINE = (95, 82, 70)
RIVER = (70, 130, 190)
INK = (60, 42, 30)
PASTEL = [(244, 214, 160), (206, 226, 170), (240, 190, 170), (226, 206, 236), (236, 222, 150),
          (222, 196, 226), (190, 222, 206), (246, 200, 200)]
ZONE = {("IND", "Jammu and Kashmir"), ("IND", "Ladakh"), ("KAS", None), ("PAK", "Northern Areas"),
        ("PAK", "Azad Kashmir")}
STROKE_NEIGH = {"PAK", "AFG", "UZB", "TJK", "TKM", "KGZ", "NPL", "BGD", "BTN", "LKA", "MMR", "IRN"}
F_SERIF = "C:/Windows/Fonts/georgia.ttf"; F_SERIF_B = "C:/Windows/Fonts/georgiab.ttf"
F_ITAL = "C:/Windows/Fonts/georgiai.ttf"


def font(sz, bold=False, ital=False):
    return ImageFont.truetype(F_ITAL if ital else (F_SERIF_B if bold else F_SERIF), int(sz))


def rings(g):
    if g["type"] == "Polygon":
        return [g["coordinates"][0]]
    return [p[0] for p in g["coordinates"]]


_ADM = []


def admin1():
    if not _ADM:
        _ADM.extend(json.load(open(os.path.join(NE, "ne_10m_admin1.geojson"), encoding="utf-8"))["features"])
    return _ADM


def in_zone(p):
    a3, nm = p.get("adm0_a3"), p.get("name")
    return (a3, nm) in ZONE or (a3, None) in ZONE


class Base:
    def __init__(self, name, lon0, lon1, lat0, lat1, k, state_labels=True):
        self.lon0, self.lat1, self.k = lon0, lat1, k
        self.c = math.cos(math.radians((lat0 + lat1) / 2))
        self.w, self.h = int((lon1 - lon0) * self.c * k), int((lat1 - lat0) * k)
        path = os.path.join(CACHE, f"paper_{name}.png")
        if os.path.exists(path):
            self.img = cv2.imread(path); return
        im = Image.new("RGB", (self.w, self.h), SEA)
        d = ImageDraw.Draw(im)
        land = Image.new("L", im.size, 0); ld = ImageDraw.Draw(land)
        feats = [f for f in admin1() if self._near(f["geometry"], lon0, lon1, lat0, lat1)]
        # land mask -> soft coastal ripple lines in the sea (school atlas look)
        for f in feats:
            for r in rings(f["geometry"]):
                ld.polygon([self.xy(*p) for p in r], fill=255)
        for rad, a in ((14, 70), (34, 40)):
            ring = land.filter(ImageFilter.MaxFilter(rad | 1)).filter(ImageFilter.FIND_EDGES)
            im.paste((120, 170, 200), mask=ring.point(lambda v: a if v > 0 else 0))
        ind = [f for f in feats if f["properties"].get("adm0_a3") == "IND" and not in_zone(f["properties"])]
        from shapely.geometry import shape
        from shapely.ops import unary_union
        by_c = {}
        for f in feats:                                   # neighbours: plain fill, no province lines
            p = f["properties"]
            if p.get("adm0_a3") == "IND" and not in_zone(p):
                continue
            for r in rings(f["geometry"]):
                d.polygon([self.xy(*q) for q in r], fill=NEIGH)
            if p.get("adm0_a3") in STROKE_NEIGH and not in_zone(p):
                by_c.setdefault(p["adm0_a3"], []).append(shape(f["geometry"]).buffer(0))
        for geoms in by_c.values():                       # country outline only
            u = unary_union(geoms)
            for poly in (u.geoms if hasattr(u, "geoms") else [u]):
                if poly.area < 0.05:
                    continue
                d.line([self.xy(*q) for q in poly.exterior.coords], fill=NEIGH_LINE, width=3)
        for f in feats:                                   # repaint the Kashmir zone, erasing any edge line
            if in_zone(f["properties"]):
                for r in rings(f["geometry"]):
                    d.polygon([self.xy(*q) for q in r], fill=NEIGH, outline=NEIGH, width=6)
        ind.sort(key=lambda f: f["properties"]["name"])
        shp = [shape(f["geometry"]).buffer(0.02) for f in ind]
        cidx = []
        for i in range(len(ind)):                         # greedy colouring: neighbours never share a colour
            used = {cidx[j] for j in range(i) if shp[i].intersects(shp[j])}
            cidx.append(next(c for c in range(len(PASTEL)) if c not in used) if len(used) < len(PASTEL) else i % len(PASTEL))
        for i, f in enumerate(ind):                       # Indian states, pastel + border
            col = PASTEL[cidx[i]]
            for r in rings(f["geometry"]):
                d.polygon([self.xy(*q) for q in r], fill=col, outline=STATE_LINE, width=3)
        self._rivers(d, lon0, lon1, lat0, lat1)
        if state_labels:
            for f in ind:
                nm = f["properties"]["name"]
                if nm in LABEL_SKIP:
                    continue
                lo, la = LABEL_AT.get(nm) or self._centroid(f["geometry"])
                x, y = self.xy(lo, la)
                txt = LABEL_NAME.get(nm, nm).upper()
                sz = 0.24 * k if len(txt) < 12 else 0.2 * k
                d.text((x, y), txt.replace(" ", "\n") if len(txt) > 13 else txt, font=font(sz), fill=(110, 90, 70),
                       anchor="mm", align="center")
        a = np.asarray(im).astype(np.float32)
        rng = np.random.default_rng(7)
        a += rng.normal(0, 4, a.shape[:2])[..., None]                 # paper grain
        self.img = cv2.cvtColor(a.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        cv2.imwrite(path, self.img)

    def xy(self, lon, lat):
        return ((lon - self.lon0) * self.c * self.k, (self.lat1 - lat) * self.k)

    @staticmethod
    def _near(g, lon0, lon1, lat0, lat1):
        for r in rings(g):
            lo = [p[0] for p in r]; la = [p[1] for p in r]
            if not (max(lo) < lon0 - 1 or min(lo) > lon1 + 1 or max(la) < lat0 - 1 or min(la) > lat1 + 1):
                return True
        return False

    @staticmethod
    def _centroid(g):
        r = max(rings(g), key=len)
        return sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)

    def _rivers(self, d, lon0, lon1, lat0, lat1):
        rv = json.load(open(os.path.join(NE, "ne_10m_rivers.geojson"), encoding="utf-8"))["features"]
        for f in rv:
            g = f["geometry"]
            if not g:
                continue
            sr = f["properties"].get("scalerank", 9) or 9
            if sr > 7:
                continue
            ls = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
            for l in ls:
                if not any(lon0 < x < lon1 and lat0 < y < lat1 for x, y in l):
                    continue
                if any(in_zone_pt(x, y) for x, y in l[:1]):
                    pass
                d.line([self.xy(x, y) for x, y in l], fill=RIVER, width=int(max(2, int(self.k / 30) - int(sr) // 3)), joint="curve")


def in_zone_pt(x, y):
    return False


LABEL_SKIP = {"Delhi", "Chandigarh", "Puducherry", "Lakshadweep", "Dadra and Nagar Haveli and Daman and Diu",
              "Goa", "Sikkim", "Tripura", "Mizoram", "Manipur", "Nagaland", "Meghalaya", "Andaman and Nicobar",
              "Haryana", "Punjab", "Himachal Pradesh", "Uttarakhand"}
LABEL_NAME = {"Andhra Pradesh": "Andhra Pradesh", "Arunachal Pradesh": "Arunachal"}
LABEL_AT = {"Uttar Pradesh": (80.6, 26.9), "Maharashtra": (75.8, 19.3), "Madhya Pradesh": (78.2, 23.4),
            "Rajasthan": (73.6, 26.6), "Gujarat": (71.6, 22.8), "Karnataka": (75.9, 14.6), "Tamil Nadu": (78.4, 11.0),
            "Kerala": (76.4, 10.3), "Telangana": (79.0, 17.9), "Andhra Pradesh": (79.4, 15.6), "Odisha": (84.4, 20.4),
            "Chhattisgarh": (82.0, 21.4), "Jharkhand": (85.4, 23.6), "Bihar": (85.6, 25.7), "West Bengal": (87.9, 23.2),
            "Assam": (92.6, 26.3), "Arunachal Pradesh": (94.5, 28.1)}

_B = {}


def base(key):
    if key not in _B:
        if key == "india":
            _B[key] = Base("india_v4", 64, 99, 5, 38, 110)
        else:
            _B[key] = Base("north_v4", 58, 92, 22, 43, 120, state_labels=True)
    return _B[key]


def ease(k):
    k = min(max(k, 0.0), 1.0)
    return k * k * (3 - 2 * k)


def view(b, lon, lat, z):
    cx, cy = b.xy(lon, lat)
    bh, bw = b.img.shape[:2]
    z = max(z, W / bw * 1.01, H / bh * 1.01)          # never show past the base edge
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), bw - hw); cy = min(max(cy, hh), bh - hh)
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    fr = cv2.warpAffine(b.img, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
    return fr, (lambda lo, la: (W / 2 + (b.xy(lo, la)[0] - cx) * z, H / 2 + (b.xy(lo, la)[1] - cy) * z))


def north_fade(fr, P, lat=31.5):
    y31 = P(80, lat)[1]
    ys = np.arange(H, dtype=np.float32)[:, None, None]
    k = np.clip((y31 + 30 - ys) / 140.0, 0, 1)
    paper = np.array([200, 222, 232], np.float32)[::-1] * 0 + np.array([188, 206, 214], np.float32)
    return (fr.astype(np.float32) * (1 - k) + paper * k).astype(np.uint8)


def frame_decor(fr):
    """Thin double border like an atlas plate + soft vignette."""
    im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, W - 19, H - 19], outline=(80, 60, 40), width=4)
    d.rectangle([30, 30, W - 31, H - 31], outline=(80, 60, 40), width=1)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def draw(fr, fn):
    im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov))
    return cv2.cvtColor(np.asarray(Image.alpha_composite(im, ov).convert("RGB")), cv2.COLOR_RGB2BGR)


def city(d, x, y, name, a=1.0, size=46, dx=0, dy=-46, big=False, col=INK):
    if a <= 0:
        return
    r = 13 if big else 10
    d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=(255, 250, 235, int(255 * a)))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(170, 30, 30, int(255 * a)) if big else col + (int(255 * a),))
    f = font(size, bold=True)
    tx, ty = x + dx, y + dy
    for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        d.text((tx + ox, ty + oy), name, font=f, anchor="mm", fill=(255, 250, 235, int(230 * a)))
    d.text((tx, ty), name, font=f, anchor="mm", fill=col + (int(255 * a),))


def region_label(d, x, y, text, size=40, a=1.0, col=(120, 70, 40)):
    f = font(size, ital=True)
    d.text((x, y), " ".join(text.upper()), font=f, anchor="mm", fill=col + (int(210 * a),))


def route(d, pts, k, col=(190, 40, 30), width=8, dash=True):
    n = max(2, int(len(pts) * k))
    seg = pts[:n]
    if dash:
        for i in range(0, len(seg) - 1, 2):
            d.line([seg[i], seg[i + 1]], fill=col + (255,), width=width)
    else:
        d.line(seg, fill=col + (255,), width=width, joint="curve")
    if n >= 3 and k < 0.999:
        (x0, y0), (x1, y1) = seg[-3], seg[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        pts3 = [(x1 + 22 * math.cos(ang), y1 + 22 * math.sin(ang)),
                (x1 + 16 * math.cos(ang + 2.4), y1 + 16 * math.sin(ang + 2.4)),
                (x1 + 16 * math.cos(ang - 2.4), y1 + 16 * math.sin(ang - 2.4))]
        d.polygon(pts3, fill=col + (255,))


def interp(P, wps, n=240):
    """Smooth path through lon/lat waypoints (Catmull-Rom), in frame pixels."""
    ps = [P(*w) for w in wps]
    ps = [ps[0]] + ps + [ps[-1]]
    out = []
    for i in range(1, len(ps) - 2):
        p0, p1, p2, p3 = ps[i - 1], ps[i], ps[i + 1], ps[i + 2]
        for s in np.linspace(0, 1, max(2, n // (len(ps) - 3)), endpoint=False):
            s2, s3 = s * s, s * s * s
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * s + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * s2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * s3) for j in range(2)))
    out.append(ps[-2])
    return out


def title_box(d, text, a=1.0):
    f = font(44, bold=True)
    l, t, r, b = d.textbbox((W - 70, 70), text, font=f, anchor="rt")      # top-right: captions sit at the bottom
    d.rectangle([l - 24, t - 16, r + 24, b + 16], fill=(250, 243, 225, int(235 * a)), outline=(80, 60, 40, int(255 * a)), width=3)
    d.text((W - 70, 70), text, font=f, anchor="rt", fill=INK + (int(255 * a),))


# ---------------------------------------------------------------- maps
def _india_pins(t, c0, c1, z0, z1, pins, title, regions=()):
    b = base("india"); e = ease(t)
    fr, P = view(b, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e, z0 + (z1 - z0) * e)
    fr = north_fade(fr, P)

    def dr(d):
        for (lo, la, txt) in regions:
            region_label(d, *P(lo, la), txt, 38, ease((t - 0.1) / 0.2))
        for j, pin in enumerate(pins):
            lo, la, nm = pin[:3]; kw = pin[3] if len(pin) > 3 else {}
            city(d, *P(lo, la), nm, ease((t - 0.2 - 0.15 * j) / 0.15), **kw)
        title_box(d, title, ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def _north_route(t, c0, c1, z0, z1, wps, stops, title, regions=(), col=(190, 40, 30)):
    b = base("north"); e = ease(t)
    fr, P = view(b, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e, z0 + (z1 - z0) * e)
    rk = ease((t - 0.2) / 0.6)

    def dr(d):
        for (lo, la, txt, sz) in regions:
            region_label(d, *P(lo, la), txt, sz, ease((t - 0.05) / 0.2))
        route(d, interp(P, wps), rk, col)
        for j, s in enumerate(stops):
            lo, la, nm, at = s[:4]; kw = s[4] if len(s) > 4 else {}
            city(d, *P(lo, la), nm, ease((t - at) / 0.12), **kw)
        title_box(d, title, ease(t / 0.15))
    return frame_decor(draw(fr, dr))


NORTH_REGIONS = [(66.5, 39.4, "Transoxiana", 40), (66.0, 33.4, "Kabulistan", 40), (68.0, 30.0, "", 1),
                 (79.5, 26.2, "Hindustan", 58), (73.6, 36.4, "Hindu Kush", 34), (80.5, 33.2, "Himalaya", 40)]


def m_ferghana_panipat(t):
    return _north_route(t, (72.3, 36.0), (73.0, 35.0), 0.55, 0.58,
                        [(71.8, 40.4), (69.6, 37.2), (69.2, 34.5), (71.6, 34.0), (74.3, 31.5), (76.97, 29.39)],
                        [(71.8, 40.4, "FERGHANA", 0.05), (69.2, 34.5, "KABUL", 0.45, {"dx": -110, "dy": 0}),
                         (74.34, 31.55, "LAHORE", 0.6, {"dx": -120, "dy": 0, "size": 38}),
                         (76.97, 29.39, "PANIPAT", 0.8, {"big": True, "dx": -170, "dy": 0})],
                        "BABUR'S ROAD TO PANIPAT, 1526", NORTH_REGIONS)


def m_home(t):
    return _north_route(t, (74.5, 33.0), (72.5, 35.0), 0.7, 0.66,
                        [(78.0, 27.18), (74.3, 31.5), (71.6, 34.0), (69.2, 34.5), (69.6, 37.2), (71.8, 40.4)],
                        [(78.0, 27.18, "AGRA", 0.0, {"big": True, "dy": 50}), (69.2, 34.5, "KABUL", 0.5, {"dx": -110, "dy": 0}),
                         (71.8, 40.4, "FERGHANA", 0.7)],
                        "BABUR'S HOMELAND", NORTH_REGIONS, col=(120, 90, 50))


def m_peshawar_delhi(t):
    return _north_route(t, (74.5, 31.0), (75.5, 30.5), 0.85, 0.95,
                        [(71.57, 34.01), (73.05, 33.6), (74.34, 31.55), (75.85, 30.9), (77.21, 28.63)],
                        [(71.57, 34.01, "PESHAWAR", 0.05), (74.34, 31.55, "LAHORE", 0.45, {"dx": -120, "dy": 0, "size": 38}),
                         (77.21, 28.63, "DELHI", 0.8, {"big": True, "dy": 50})],
                        "PESHAWAR TO DELHI, 1947", [(77.0, 30.2, "Punjab", 42)])


def m_ice(t):
    b = base("north"); e = ease(t)
    fr, P = view(b, 74.8 + 0.3 * e, 32.6, 1.0 + 0.15 * e)
    rk = ease((t - 0.2) / 0.55)

    def dr(d):
        region_label(d, *P(76.2, 34.4), "Himalaya", 46, ease(t / 0.2), (90, 110, 140))
        for (lo, la) in [(73.6, 34.3), (75.2, 34.0), (76.4, 33.3)]:
            route(d, interp(P, [(lo, la), ((lo + 74.34) / 2, (la + 31.55) / 2 + 0.25), (74.34, 31.7)], 60), rk, (60, 120, 190), 6)
        city(d, *P(74.34, 31.55), "LAHORE", ease((t - 0.7) / 0.12), big=True, dy=50)
        title_box(d, "ICE FOR THE EMPEROR, 1580s", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_agra(t):
    return _india_pins(t, (80, 22), (78.0, 26.6), 0.42, 0.9, [(78.0, 27.18, "AGRA", {"big": True})],
                       "AGRA, 1526", [(80.6, 25.6, "Hindustan")])


def m_ganga(t):
    return _india_pins(t, (79.5, 25), (78.5, 28.3), 0.55, 1.25,
                       [(78.0, 27.18, "AGRA", {"big": True, "dy": 50}), (78.75, 27.88, "SORON"), (78.16, 29.95, "HARIDWAR")],
                       "GANGA WATER FOR THE EMPEROR")


def m_goa_agra(t):
    b = base("india"); e = ease(t)
    fr, P = view(b, 76.5, 21.5 + 0.3 * e, 0.5 + 0.06 * e)
    fr = north_fade(fr, P)

    def dr(d):
        route(d, interp(P, [(73.9, 15.4), (74.8, 19.5), (76.5, 23.5), (78.0, 27.18)]), ease((t - 0.15) / 0.6))
        city(d, *P(73.9, 15.4), "GOA (PORTUGUESE)", ease(t / 0.15), dx=-230, dy=0)
        city(d, *P(78.0, 27.18), "AGRA", ease((t - 0.75) / 0.12), big=True, dy=50)
        title_box(d, "A BIRD FROM GOA, 1612", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_gujarat(t):
    return _india_pins(t, (78, 22), (72.0, 22.6), 0.45, 0.9, [(72.58, 23.02, "AHMEDABAD"), (72.62, 22.31, "CAMBAY", {"dy": 46})],
                       "GUJARAT, 1618")


def m_delhi(t):
    return _india_pins(t, (79, 23), (77.2, 28.3), 0.45, 1.1, [(77.21, 28.63, "DELHI", {"big": True})], "DELHI, 1857")


def m_rampur(t):
    return _india_pins(t, (79, 24), (78.2, 28.5), 0.5, 1.3,
                       [(77.21, 28.63, "DELHI", {"dy": 50}), (79.03, 28.8, "RAMPUR", {"big": True})], "AFTER 1857")


MAPS = {"ferghana_panipat": m_ferghana_panipat, "home": m_home, "peshawar_delhi": m_peshawar_delhi, "ice": m_ice,
        "agra": m_agra, "ganga": m_ganga, "goa_agra": m_goa_agra, "gujarat": m_gujarat, "delhi": m_delhi,
        "rampur": m_rampur}

if __name__ == "__main__":
    names = sys.argv[1:] or list(MAPS)
    for n in names:
        cv2.imwrite(os.path.join(HERE, f"paper_{n}.jpg"), MAPS[n](1.0), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("ok")
