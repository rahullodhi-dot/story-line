"""Animated maps for the Thali topic (Reel 11, Reel 12, documentary).

Uses the Reel 06 map engine: one land fill, no country borders, so no disputed
border line is ever drawn. India close-ups fade to dark above 31.5N and never
fill Jammu and Kashmir or Ladakh (feedback-india-map). Call set_size(w, h) for
16:9 documentary frames; default is the 1080x1920 reel frame.
"""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reel06_chai_samosa"))
import maps as cm  # noqa: E402
from maps import Base, view, ease, path_pts, overlay, label, dot, route, rings, GOLD, RED  # noqa: E402

NE = os.path.join(HERE, "..", "maps", "ne")
CHILLI = (214, 40, 30)
GREEN = (70, 150, 70)
CREAM = (250, 240, 220)
SKIP = {"Jammu and Kashmir", "Ladakh"}
_B, _ST = {}, []


def set_size(w, h):
    cm.W, cm.H = w, h


def _portrait():
    return cm.H > cm.W


def _base(key, *args):
    if key not in _B:
        _B[key] = Base(*args)
    return _B[key]


def _states():
    if not _ST:
        _ST.extend(json.load(open(os.path.join(NE, "india_states.geojson"), encoding="utf-8"))["features"])
    return _ST


def north_fade(fr, y31):
    """Fade the frame to dark above latitude 31.5N (frame row y31)."""
    h = fr.shape[0]
    ys = np.arange(h, dtype=np.float32)[:, None, None]
    k = np.clip((y31 + 40 - ys) / 160.0, 0, 1)
    dark = np.array([14, 18, 22], np.float32)
    return (fr.astype(np.float32) * (1 - k) + dark * k).astype(np.uint8)


def _india(t, cx, cy, z0, z1, fill=None, fill_a=0.0):
    """India view (base k9-style), optional fill of all states (except J&K/Ladakh), north faded."""
    b = _base("india", "thali_india", 34, 128, -14, 50, 80, 20)
    e = ease(t)
    zf = 1.0 if _portrait() else 1.35
    (x0, y0), (x1, y1) = b.xy(*cx), b.xy(*cy)
    fr, P = view(b, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, (z0 + (z1 - z0) * e) * zf)
    if fill is not None and fill_a > 0:
        def drf(d):
            for f in _states():
                if f["properties"].get("name") in SKIP:
                    continue
                for r in rings(f["geometry"]):
                    d.polygon([P(*b.xy(*p)) for p in r], fill=fill + (int(215 * fill_a),), outline=(90, 20, 10, int(160 * fill_a)))
        fr = overlay(fr, drf)
    fr = north_fade(fr, P(*b.xy(80, 31.5))[1])
    return fr, P, b


# ------------------------------------------------------------- Reel 11
def m_india_chilli(t):
    """India south of 31.5N fills chilli red; label INDIA."""
    a = ease((t - 0.1) / 0.35)
    fr, P, b = _india(t, (79, 21), (79, 20.5), 0.46, 0.52, CHILLI, a)

    def dr(d):
        x, y = P(*b.xy(78.5, 19.5))
        label(d, x, y, "INDIA", 80, CREAM, a)
    return overlay(fr, dr)


def _world():
    return _base("world", "thali_world", -130, 110, -45, 62, 9, 10)


def band_view(b, cx, cy, z):
    """Like maps.view, but a map band shorter than the frame sits on plain dark sea
    (no smeared border pixels), with soft fades at the band's top and bottom."""
    W, H = cm.W, cm.H
    bh, bw = b.img.shape[:2]
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), bw - hw) if bw > 2 * hw else bw / 2
    cy = min(max(cy, hh), bh - hh) if bh > 2 * hh else bh / 2
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    sea = (40, 28, 12)
    fr = cv2.warpAffine(b.img, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=sea)
    top, bot = H / 2 - cy * z, H / 2 + (bh - cy) * z
    ys = np.arange(H, dtype=np.float32)[:, None, None]
    k = np.clip(np.minimum(ys - top, bot - ys) / 90.0, 0, 1)
    fr = (fr.astype(np.float32) * k + np.array(sea, np.float32) * (1 - k)).astype(np.uint8)
    return fr, (lambda x, y: (W / 2 + (x - cx) * z, H / 2 + (y - cy) * z))


def _world_view(t, lon, lat, z=1.0):
    b = _world()
    bw = b.img.shape[1]
    zz = cm.W / bw * z
    x, y = b.xy(lon, lat)
    return (*band_view(b, x, y, zz), b)


AMERICA_PTS = {"CHILLI": (-99, 19), "TOMATO": (-89, 13), "POTATO": (-72, -13)}


def m_americas(t):
    """World: the Americas glow, three arcs fly to India with labels."""
    fr, P, b = _world_view(t, -10, 12, 1.0)
    glow = ease(t / 0.25)

    def dr(d):
        # glow on the Americas: soft gold dots over source regions
        for name, (lo, la) in AMERICA_PTS.items():
            x, y = P(*b.xy(lo, la))
            d.ellipse([x - 60, y - 60, x + 60, y + 60], fill=GOLD + (int(70 * glow),))
        label(d, *P(*b.xy(-78, 45)), "THE AMERICAS", 52, GOLD, glow)
        label(d, *P(*b.xy(74, 32)), "INDIA", 52, CREAM, glow)
        for j, (name, (lo, la)) in enumerate(AMERICA_PTS.items()):
            k = ease((t - 0.2 - j * 0.12) / 0.45)
            mid = [(lo, la), (-40, 25 - j * 6), (5, 15 - j * 4), (45, 10), (76, 18)]
            pts = path_pts(b, mid, 300)
            route(d, [P(*p) for p in pts], k, col=(CHILLI, (230, 90, 60), (200, 160, 90))[j], width=7)
            x, y = P(*b.xy(lo, la))
            dot(d, x, y, 9, GOLD, glow)
            label(d, x + 70 * (j == 1), y + (-46 if j == 0 else 46), name, 40, CREAM, ease((t - 0.1 - j * 0.1) / 0.2))
        dot(d, *P(*b.xy(76, 18)), 11, GOLD, ease((t - 0.7) / 0.1))
    return overlay(fr, dr)


def _sea_route(t, end, end_label, ship_label, start_label="PORTUGAL"):
    """Lisbon around Africa to an Indian port."""
    b = _base("pt", "thali_pt", -40, 100, -60, 80, 16, 0)
    wps = [(-9.14, 38.72), (-17, 28), (-20, 10), (-12, -10), (4, -30), (18.5, -35.5), (32, -30), (42, -15),
           (50, 0), (62, 8), end]
    pts = path_pts(b, wps, 600)
    rk = ease((t - 0.05) / 0.75)
    i = min(len(pts) - 1, int(len(pts) * rk))
    hx, hy = pts[i]
    cx0, cy0 = b.xy(35, 5)
    z = 0.95 if _portrait() else 1.1
    fr, P = view(b, cx0 * 0.5 + hx * 0.5, cy0 * 0.5 + hy * 0.5, z)

    def dr(d):
        label(d, *P(*b.xy(-9.14, 44)), start_label, 46, a=ease(t / 0.12))
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=10)
        dot(d, *P(*b.xy(-9.14, 38.72)), 11, GOLD)
        if ship_label and rk < 0.98:
            x, y = P(hx, hy)
            label(d, x, y - 80, ship_label, 40, CREAM, ease(t / 0.15))
        if rk > 0.98:
            a = ease((t - 0.82) / 0.1)
            x, y = P(*b.xy(*end))
            dot(d, x, y, 15, GOLD, a)
            label(d, x, y + 75, end_label, 56, GOLD, a)
    return overlay(fr, dr)


def m_calicut(t):
    return _sea_route(t, (75.78, 11.25), "CALICUT", "PORTUGUESE SHIPS")


def m_portugal_around(t):
    return _sea_route(t, (75.78, 11.25), "INDIA", "", "PORTUGAL")


def m_goa(t):
    """India south of 31.5N, zoom into Goa, chilli-red pin."""
    fr, P, b = _india(t, (79, 20), (74.6, 15.6), 0.46, 0.95)

    def dr(d):
        a = ease((t - 0.25) / 0.2)
        x, y = P(*b.xy(73.9, 15.4))
        dot(d, x, y, 18, CHILLI, a)
        label(d, x + (0 if _portrait() else 260), y - 120, "PORTUGUESE GOA", 60, GOLD, a)
    return overlay(fr, dr)


# ------------------------------------------------------------- Reel 12
GHATS = [(73.6, 21.0), (73.5, 19.0), (73.8, 17.0), (74.2, 15.0), (74.9, 13.0), (75.8, 11.5), (76.6, 10.0), (77.2, 8.6)]


def m_ghats(t):
    """Fast pin-drop on India, the Western Ghats glow green."""
    fr, P, b = _india(t, (79, 20), (75.5, 15), 0.46, 0.8)

    def dr(d):
        k = ease((t - 0.1) / 0.45)
        pts = path_pts(b, GHATS, 200)
        n = max(2, int(len(pts) * k))
        seg = [P(*p) for p in pts[:n]]
        d.line(seg, fill=GREEN + (230,), width=26, joint="curve")
        a = ease((t - 0.5) / 0.15)
        x, y = P(*b.xy(76.0, 10.5))
        dot(d, x, y, 15, GOLD, a)
        label(d, *P(*b.xy(79.8, 14.5)), "WESTERN GHATS", 52, GOLD, a)
        label(d, x + 40, y + 90, "MALABAR COAST", 38, CREAM, a)
    return overlay(fr, dr)


def m_world_pepper(t):
    """India glows; arrows to Egypt, Rome and China: the world wanted pepper."""
    fr, P, b = _world_view(t, 66, 25, 1.9)
    src = (76, 10.5)
    dests = [("EGYPT", (31.2, 30.0)), ("ROME", (12.5, 41.9)), ("CHINA", (100, 31))]

    def dr(d):
        a = ease(t / 0.2)
        x, y = P(*b.xy(*src))
        d.ellipse([x - 70, y - 70, x + 70, y + 70], fill=GOLD + (int(80 * a),))
        dot(d, x, y, 12, GOLD, a)
        label(d, x, y + 70, "PEPPER", 40, GOLD, a)
        for j, (nm, p) in enumerate(dests):
            k = ease((t - 0.15 - 0.1 * j) / 0.5)
            mid = ((src[0] + p[0]) / 2, (src[1] + p[1]) / 2 + 8)
            pts = path_pts(b, [src, mid, p], 200)
            route(d, [P(*q) for q in pts], k, col=(232, 120, 40), width=8)
            if k > 0.95:
                label(d, *P(*b.xy(p[0] - (6 if nm == "CHINA" else 0), p[1] + 5)), nm, 38, CREAM, ease((k - 0.95) / 0.05))
    return overlay(fr, dr)


def m_venice_route(t):
    """Malabar -> Aden -> Alexandria -> Venice: the middlemen's route."""
    b = _base("med", "thali_med", -12, 100, -5, 55, 22, 25)
    wps = [(75.8, 11.2), (60, 14), (45, 12.6), (38, 20), (33, 27), (29.9, 31.2), (22, 36), (16, 40), (12.3, 45.4)]
    pts = path_pts(b, wps, 500)
    rk = ease((t - 0.05) / 0.7)
    cx, cy = b.xy(44, 27)
    z = (cm.W / (b.w * 0.74)) if _portrait() else 0.9
    fr, P = band_view(b, cx, cy, z)

    def dr(d):
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=10)
        dot(d, *P(*b.xy(75.8, 11.2)), 11, GOLD)
        label(d, *P(*b.xy(72, 6)), "INDIA", 50, CREAM, ease(t / 0.15))
        a1 = ease((t - 0.3) / 0.15)
        label(d, *P(*b.xy(47, 19)), "ARAB TRADERS", 50, GOLD, a1)
        a2 = ease((t - 0.7) / 0.15)
        x, y = P(*b.xy(12.3, 45.4))
        dot(d, x, y, 14, GOLD, a2)
        label(d, x + 110, y + 60, "VENICE", 60, GOLD, a2)
    return overlay(fr, dr)


MAPS = {"india_chilli": m_india_chilli, "americas": m_americas, "calicut": m_calicut, "goa": m_goa,
        "ghats": m_ghats, "world_pepper": m_world_pepper, "venice_route": m_venice_route,
        "portugal_around": m_portugal_around}


# ------------------------------------------------------------- documentary
def _pin_map(t, c0, c1, z0, z1, pins, fill_states=None, fill=GOLD, size=50):
    """India view moving c0 -> c1; pins = [(lon, lat, label, dy)]; optional states filled."""
    a = ease((t - 0.15) / 0.3)
    fr, P, b = _india(t, c0, c1, z0, z1)
    if fill_states:
        def drf(d):
            for f in _states():
                if f["properties"].get("name") in fill_states:
                    for r in rings(f["geometry"]):
                        d.polygon([P(*b.xy(*p)) for p in r], fill=fill + (int(200 * a),), outline=(110, 60, 10, int(220 * a)))
        fr = overlay(fr, drf)

    def dr(d):
        for j, (lo, la, nm, dy) in enumerate(pins):
            k = ease((t - 0.2 - 0.12 * j) / 0.2)
            x, y = P(*b.xy(lo, la))
            dot(d, x, y, 14, GOLD, k)
            label(d, x, y + dy, nm, size, CREAM if j else GOLD, k)
    return overlay(fr, dr)


def m_indus(t):
    return _pin_map(t, (76, 24), (72.5, 26.5), 0.46, 0.75,
                    [(68.14, 27.33, "MOHENJO-DARO", 60), (72.86, 30.63, "HARAPPA", 55), (76.25, 29.0, "FARMANA", 60)], size=40)


def m_guntur(t):
    return _pin_map(t, (79, 20), (80.4, 16.5), 0.46, 0.9, [(80.44, 16.31, "GUNTUR", -80)], ["Andhra Pradesh"], CHILLI)


def m_bengal_shimla(t):
    return _pin_map(t, (80, 22), (82, 25), 0.46, 0.6, [(88.36, 22.57, "BENGAL", 80), (77.17, 31.0, "SHIMLA HILLS", 80)])


def m_dadar(t):
    return _pin_map(t, (78, 20), (72.84, 19.02), 0.46, 1.4, [(72.84, 19.02, "DADAR, BOMBAY", -80)])


def m_northeast(t):
    return _pin_map(t, (84, 22), (93.5, 25.6), 0.46, 1.0, [(94.1, 26.0, "BHUT JOLOKIA", -150)],
                    ["Assam", "Nagaland", "Manipur"], CHILLI)


def m_goa_bombay(t):
    fr, P, b = _india(t, (76, 19), (74, 17.3), 0.6, 1.1)

    def dr(d):
        pts = path_pts(b, [(73.85, 15.45), (73.3, 17.0), (72.88, 18.97)], 120)
        route(d, [P(*p) for p in pts], ease((t - 0.2) / 0.6), col=(232, 120, 40), width=10)
        x, y = P(*b.xy(73.85, 15.45)); dot(d, x, y, 14, GOLD); label(d, x + 120, y, "GOA", 54, GOLD, ease(t / 0.15))
        a = ease((t - 0.75) / 0.12)
        x, y = P(*b.xy(72.88, 18.97)); dot(d, x, y, 14, GOLD, a); label(d, x + 160, y, "BOMBAY", 54, GOLD, a)
    return overlay(fr, dr)


def m_chilli_spread(t):
    """Red dots spread inland from Goa and the Malabar coast."""
    fr, P, b = _india(t, (78, 20), (78, 19), 0.46, 0.5)
    rng = np.random.default_rng(7)
    pts = []
    for f in _states():
        if f["properties"].get("name") in SKIP:
            continue
        for r in rings(f["geometry"]):
            if len(r) > 30:
                lo = np.mean([p[0] for p in r]); la = np.mean([p[1] for p in r])
                if la < 29.5 and lo < 88.5:
                    pts.append((lo, la))
    pts += [(rng.uniform(73, 87.5), rng.uniform(9, 26)) for _ in range(40)]
    pts = [p for p in pts if b.img[int(min(b.h - 1, max(0, b.xy(*p)[1]))), int(min(b.w - 1, max(0, b.xy(*p)[0])))][2] > 150]
    src = np.array([73.9, 15.4])

    def dr(d):
        for lo, la in pts:
            dist = np.hypot(lo - src[0], la - src[1]) / 16.0
            k = ease((t - 0.1 - 0.7 * dist) / 0.15)
            if k > 0:
                x, y = P(*b.xy(lo, la)); r = 10 * k
                d.ellipse([x - r, y - r, x + r, y + r], fill=CHILLI + (int(230 * k),))
        x, y = P(*b.xy(73.9, 15.4)); dot(d, x, y, 14, GOLD); label(d, x - 140, y, "GOA", 50, GOLD)
    return overlay(fr, dr)


def m_muziris(t):
    """Red Sea port (Berenike) -> Muziris, on the Kerala coast."""
    b = _base("med", "thali_med", -12, 100, -5, 55, 22, 25)
    wps = [(35.48, 23.91), (38.5, 18), (42.5, 13.2), (45, 12.2), (52, 12.5), (62, 11.5), (70, 10.8), (76.2, 10.17)]
    pts = path_pts(b, wps, 400)
    rk = ease((t - 0.1) / 0.7)
    cx, cy = b.xy(56, 19)
    z = (cm.W / (b.w * 0.74)) if _portrait() else 1.1
    fr, P = band_view(b, cx, cy, z)

    def dr(d):
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=10)
        x, y = P(*b.xy(35.48, 23.91)); dot(d, x, y, 12, GOLD); label(d, x - 40, y - 70, "ROMAN EGYPT", 46, CREAM, ease(t / 0.15))
        a = ease((t - 0.78) / 0.12)
        x, y = P(*b.xy(76.2, 10.17)); dot(d, x, y, 15, GOLD, a); label(d, x, y + 75, "MUZIRIS", 56, GOLD, a)
    return overlay(fr, dr)


def m_columbus(t):
    """Spain -> Caribbean, 1492; he thinks he is in Asia."""
    fr, P, b = _world_view(t, -40, 22, 2.2)
    wps = [(-6.9, 37.2), (-16, 28.1), (-35, 27), (-55, 25.5), (-74.5, 24.0)]
    pts = path_pts(b, wps, 300)
    rk = ease((t - 0.1) / 0.65)

    def dr(d):
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=9)
        x, y = P(*b.xy(-6.9, 37.2)); dot(d, x, y, 12, GOLD); label(d, x, y - 60, "SPAIN", 46, CREAM, ease(t / 0.15))
        a = ease((t - 0.75) / 0.12)
        x, y = P(*b.xy(-74.5, 24.0)); dot(d, x, y, 14, GOLD, a); label(d, x, y + 65, "THE AMERICAS", 50, GOLD, a)
    return overlay(fr, dr)


MAPS.update({"indus": m_indus, "guntur": m_guntur, "bengal_shimla": m_bengal_shimla, "dadar": m_dadar,
             "northeast": m_northeast, "goa_bombay": m_goa_bombay, "chilli_spread": m_chilli_spread,
             "muziris": m_muziris, "columbus": m_columbus})

if __name__ == "__main__":
    if os.environ.get("DOC"):
        set_size(1920, 1080)
    names = sys.argv[1:] or list(MAPS)
    tiles = []
    for nm in names:
        row = [cv2.resize(MAPS[nm](t), (cm.W // 4, cm.H // 4)) for t in (0.15, 0.6, 1.0)]
        tiles.append(np.hstack(row))
    for i in range(0, len(tiles), 4):
        cv2.imwrite(os.path.join(HERE, f"maps_preview_{i // 4}.jpg"), np.hstack(tiles[i:i + 4]))
    print("ok")
