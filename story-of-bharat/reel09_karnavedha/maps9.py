"""Animated maps for Reel 09 / Karnavedha documentary.

Re-uses the Reel 06 map engine (one land fill, no country borders, so no
disputed border line is drawn). India close-ups stop at 31.5N
(feedback-india-map). Call set_size(w, h) for 16:9 documentary frames.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reel06_chai_samosa"))
import maps as cm  # noqa: E402
from maps import Base, view, ease, path_pts, overlay, label, dot, route, GOLD, RED  # noqa: E402

_B = {}


def set_size(w, h):
    cm.W, cm.H = w, h


def _base(key, *args):
    if key not in _B:
        _B[key] = Base(*args)
    return _B[key]


def north_fade(fr, y31):
    """Fade the frame to dark above latitude 31.5N (frame row y31)."""
    import numpy as np
    h = fr.shape[0]
    ys = np.arange(h, dtype=np.float32)[:, None, None]
    k = np.clip((y31 + 40 - ys) / 160.0, 0, 1)      # 0 below the line, 1 well above it
    dark = np.array([14, 18, 22], np.float32)          # BGR, matches the sea's dark end
    return (fr.astype(np.float32) * (1 - k) + dark * k).astype(np.uint8)


def m_kashi(t):
    """India south of 31.5N, slow zoom into Kashi (Varanasi)."""
    b = _base("kashi", "k9_india5", 34, 128, -14, 50, 80, 20)
    e = ease(t / 0.85)
    cx0, cy0 = b.xy(79, 20); cx1, cy1 = b.xy(80.5, 21.5)
    fr, P = view(b, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, (0.46 + 0.12 * e) * _wf())

    fr = north_fade(fr, P(*b.xy(83.0, 31.5))[1])

    def dr(d):
        a = ease((t - 0.05) / 0.15)
        x, y = P(*b.xy(83.0, 25.32))
        dot(d, x, y, 16, GOLD, a)
        label(d, x, y - 120, "KASHI", 72, GOLD, a)
        label(d, x, y + 120, "Sushruta's city", 44, (250, 240, 220), a)
    return overlay(fr, dr)


def m_mysore_pune(t):
    """1792 Seringapatam (Mysore war) -> 1793 Poona."""
    b = _base("deccan", "k9_deccan2", 64, 88, 2, 28, 110, 15)
    sx, sy = 76.69, 12.42
    px, py = 73.86, 18.52
    pts = path_pts(b, [(sx, sy), (75.5, 15.3), (px, py)])
    e = ease(t)
    cx0, cy0 = b.xy(76.0, 13.5); cx1, cy1 = b.xy(74.8, 16.5)
    fr, P = view(b, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, 0.85)
    rk = ease((t - 0.3) / 0.45)

    def dr(d):
        x, y = P(*b.xy(sx, sy))
        dot(d, x, y, 14, RED, ease(t / 0.15))
        label(d, x, y + 110, "1792  MYSORE WAR", 48, (250, 240, 220), ease(t / 0.15))
        route(d, [P(*p) for p in pts], rk, col=GOLD, width=10)
        if rk > 0.98:
            a = ease((t - 0.78) / 0.12)
            x2, y2 = P(*b.xy(px, py))
            dot(d, x2, y2, 16, GOLD, a)
            label(d, x2, y2 - 110, "POONA  1793", 58, GOLD, a)
    return overlay(fr, dr)


def m_pune_london(t):
    """1794: the story sails from Pune/Bombay round Africa to London."""
    b = _base("world", "k9_world3", -60, 130, -82, 86, 13, 15)
    wps = [(73.86, 18.52), (72.8, 18.9), (60, 8), (50, -8), (40, -25), (20, -36), (8, -20),
           (-12, 0), (-20, 20), (-12, 40), (-5, 48), (-0.13, 51.5)]
    pts = path_pts(b, wps, 700)
    rk = ease((t - 0.05) / 0.8)
    i = min(len(pts) - 1, int(len(pts) * rk))
    hx, hy = pts[i]
    cx0, cy0 = b.xy(35, 10)
    fr, P = view(b, cx0 * 0.55 + hx * 0.45, cy0 * 0.55 + hy * 0.45, 0.95)

    def dr(d):
        x, y = P(*b.xy(73.86, 18.52))
        dot(d, x, y, 12, GOLD)
        label(d, x, y + 80, "POONA", 44, (250, 240, 220), ease(t / 0.12))
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=10)
        if rk > 0.98:
            a = ease((t - 0.85) / 0.1)
            x2, y2 = P(*b.xy(-0.13, 51.5))
            dot(d, x2, y2, 15, GOLD, a)
            label(d, x2, y2 - 90, "LONDON  1794", 56, GOLD, a)
    return overlay(fr, dr)


def _wf():
    """Zoom factor: wider 16:9 frames zoom out so all of India fits."""
    return 0.72 if cm.W > cm.H else 1.0


def _point_map(key, lon, lat, title, sub, z0=0.5, z1=0.62, cx=79, cy=21):
    def fn(t):
        b = _base("kashi", "k9_india5", 34, 128, -14, 50, 80, 20)
        e = ease(t / 0.9)
        x0, y0 = b.xy(cx, cy); x1, y1 = b.xy(cx + (lon - cx) * 0.3, cy + (lat - cy) * 0.3)
        fr, P = view(b, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, (z0 + (z1 - z0) * e) * _wf())
        fr = north_fade(fr, P(*b.xy(80, 31.5))[1])

        def dr(d):
            a = ease((t - 0.05) / 0.15)
            x, y = P(*b.xy(lon, lat))
            dot(d, x, y, 16, GOLD, a)
            label(d, x, y - 100, title, 64, GOLD, a)
            if sub:
                label(d, x, y + 95, sub, 40, (250, 240, 220), a)
        return overlay(fr, dr)
    return fn


m_indus = _point_map("indus", 68.14, 27.33, "MOHENJO-DARO", "about 2500 BCE", cx=74, cy=22)
m_deccan = _point_map("deccan", 77.5, 16.5, "SATAVAHANA DECCAN", "about 2,000 years ago")
m_ajanta = _point_map("ajanta", 75.70, 20.55, "AJANTA", "about 1,500 years ago")


def m_kashi_baghdad(t):
    """Kashi -> Baghdad: the book travels west (about 800 CE)."""
    b = _base("world", "k9_world3", -60, 130, -82, 86, 13, 15)
    pts = path_pts(b, [(83.0, 25.3), (75, 30), (62, 32), (52, 33), (44.4, 33.3)], 400)
    rk = ease((t - 0.1) / 0.7)
    cx, cy = b.xy(64, 28)
    fr, P = view(b, cx, cy, 2.2)

    def dr(d):
        x, y = P(*b.xy(83.0, 25.3)); dot(d, x, y, 12, GOLD)
        label(d, x, y + 70, "KASHI", 40, (250, 240, 220))
        route(d, [P(*p) for p in pts], rk, col=(232, 120, 40), width=8)
        if rk > 0.98:
            a = ease((t - 0.82) / 0.1)
            x2, y2 = P(*b.xy(44.4, 33.3)); dot(d, x2, y2, 14, GOLD, a)
            label(d, x2, y2 - 70, "BAGHDAD  ~800 CE", 48, GOLD, a)
    return overlay(fr, dr)


MAPS = {"indus": m_indus, "deccan": m_deccan, "ajanta": m_ajanta, "kashi_baghdad": m_kashi_baghdad,
        "kashi": m_kashi, "mysore_pune": m_mysore_pune, "pune_london": m_pune_london}

if __name__ == "__main__":
    import cv2, numpy as np
    tiles = []
    for name, fn in MAPS.items():
        for t in (0.1, 0.5, 1.0):
            tiles.append(cv2.resize(fn(t), (270, 480)))
    cv2.imwrite(os.path.join(HERE, "maps_preview.jpg"), np.hstack(tiles))
    print("ok")
