"""Animated maps for the Mughal food documentary (16:9).

India close-ups reuse thali_maps._pin_map (fades to dark above 31.5N, never fills
J&K or Ladakh). Routes that reach north of 31.5N (Ferghana, Kabul, Lahore, Peshawar)
use a plain regional land base: one land fill, no borders at all, no country names
there, so no disputed line is ever drawn (feedback-india-map).
"""
import os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "thali_assets"))
import thali_maps as tm  # noqa: E402
from thali_maps import _pin_map, _base, _india, CREAM, GOLD, CHILLI  # noqa: E402
from maps import view, ease, path_pts, overlay, label, dot  # noqa: E402

ORANGE = (232, 120, 40)


def set_size(w, h):
    tm.set_size(w, h)


def _region(t, c0, c1, z0, z1):
    b = _base("mg_region", "mughal_region2", 56, 96, 14, 46, 80, 30)
    e = ease(t)
    (x0, y0), (x1, y1) = b.xy(*c0), b.xy(*c1)
    fr, P = view(b, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, z0 + (z1 - z0) * e)
    return fr, P, b


def _route_map(t, c0, c1, z0, z1, wps, start, end, mid=None):
    fr, P, b = _region(t, c0, c1, z0, z1)
    pts = path_pts(b, [w[:2] for w in wps], 300)
    rk = ease((t - 0.15) / 0.6)

    def dr(d):
        from maps import route
        route(d, [P(*p) for p in pts], rk, col=ORANGE, width=9)
        x, y = P(*b.xy(*wps[0][:2])); dot(d, x, y, 12, GOLD); label(d, x, y - 70, start, 50, GOLD, ease(t / 0.15))
        if mid:
            lo, la, nm = mid
            a = ease((t - 0.4) / 0.12)
            x, y = P(*b.xy(lo, la)); dot(d, x, y, 10, GOLD, a); label(d, x - 150, y, nm, 42, CREAM, a)
        a = ease((t - 0.75) / 0.12)
        x, y = P(*b.xy(*wps[-1][:2])); dot(d, x, y, 14, GOLD, a); label(d, x + 40, y + 70, end, 54, GOLD, a)
    return overlay(fr, dr)


def m_ferghana_panipat(t):
    return _route_map(t, (73.6, 35.2), (73.8, 34.8), 0.8, 0.86,
                      [(71.8, 40.4), (69.6, 37.0), (69.2, 34.5), (71.6, 34.0), (74.3, 31.5), (76.97, 29.39)],
                      "FERGHANA", "PANIPAT, 1526", (69.2, 34.5, "KABUL"))


def m_peshawar_delhi(t):
    return _route_map(t, (74, 31.5), (75, 30.5), 1.05, 1.2,
                      [(71.57, 34.01), (73.0, 33.0), (74.3, 31.5), (75.9, 30.9), (77.21, 28.63)],
                      "PESHAWAR", "DELHI, 1947")


def m_home(t):
    """Agra -> Kabul and Ferghana: the homeland Babur missed."""
    fr, P, b = _region(t, (74, 33.6), (73.4, 33.8), 0.84, 0.8)
    pts = path_pts(b, [(78.0, 27.18), (74.3, 31.5), (71.6, 34.0), (69.2, 34.5), (69.6, 37.0), (71.8, 40.4)], 300)
    rk = ease((t - 0.1) / 0.6)

    def dr(d):
        from maps import route
        route(d, [P(*p) for p in pts], rk, col=(200, 160, 90), width=7)
        x, y = P(*b.xy(78.0, 27.18)); dot(d, x, y, 12, GOLD); label(d, x, y + 65, "AGRA", 48, CREAM, ease(t / 0.15))
        for j, (lo, la, nm) in enumerate([(69.2, 34.5, "KABUL"), (71.8, 40.4, "FERGHANA")]):
            a = ease((t - 0.45 - 0.15 * j) / 0.15)
            x, y = P(*b.xy(lo, la)); dot(d, x, y, 13, GOLD, a); label(d, x, y - 70, nm, 52, GOLD, a)
        label(d, *P(*b.xy(70.5, 37.6)), "MELONS AND GRAPES", 40, CREAM, ease((t - 0.8) / 0.12))
    return overlay(fr, dr)


def m_ice(t):
    """Ice carried down from the northern mountains to Lahore."""
    fr, P, b = _region(t, (75, 32), (74.5, 32.5), 1.0, 1.25)

    def dr(d):
        from maps import route
        k = ease((t - 0.2) / 0.55)
        for j, (lo, la) in enumerate([(74.0, 34.2), (75.4, 33.8), (76.6, 33.2)]):
            pts = path_pts(b, [(lo, la), ((lo + 74.34) / 2, (la + 31.55) / 2 + 0.3), (74.34, 31.7)], 80)
            route(d, [P(*p) for p in pts], k, col=(170, 210, 240), width=6)
        label(d, *P(*b.xy(75.3, 34.6)), "NORTHERN MOUNTAINS", 44, (200, 230, 250), ease(t / 0.2))
        a = ease((t - 0.7) / 0.12)
        x, y = P(*b.xy(74.34, 31.55)); dot(d, x, y, 14, GOLD, a); label(d, x, y + 70, "LAHORE", 54, GOLD, a)
    return overlay(fr, dr)


def m_agra(t):
    return _pin_map(t, (79, 22), (78.0, 27.0), 0.46, 1.1, [(78.0, 27.18, "AGRA, 1526", -80)])


def m_ganga(t):
    return _pin_map(t, (79, 24), (78.4, 28.4), 0.5, 1.35,
                    [(78.0, 27.18, "AGRA", 70), (78.75, 27.88, "SORON", -70), (78.16, 29.95, "HARIDWAR", -70)], size=44)


def m_goa_agra(t):
    fr, P, b = _india(t, (77, 20), (76.5, 21.5), 0.5, 0.62)

    def dr(d):
        from maps import route
        pts = path_pts(b, [(73.9, 15.4), (74.8, 19.5), (76.5, 23.5), (78.0, 27.18)], 200)
        route(d, [P(*p) for p in pts], ease((t - 0.15) / 0.6), col=ORANGE, width=9)
        x, y = P(*b.xy(73.9, 15.4)); dot(d, x, y, 13, GOLD); label(d, x - 230, y, "PORTUGUESE GOA", 46, GOLD, ease(t / 0.15))
        a = ease((t - 0.75) / 0.12)
        x, y = P(*b.xy(78.0, 27.18)); dot(d, x, y, 13, GOLD, a); label(d, x + 150, y, "AGRA", 50, GOLD, a)
    return overlay(fr, dr)


def m_gujarat(t):
    return _pin_map(t, (78, 22), (71.8, 22.6), 0.46, 0.95, [(72.6, 23.0, "GUJARAT", -90)], ["Gujarat"], GOLD)


def m_delhi(t):
    return _pin_map(t, (79, 23), (77.2, 28.4), 0.46, 1.2, [(77.21, 28.63, "DELHI, 1857", -80)])


def m_rampur(t):
    return _pin_map(t, (79, 24), (78.2, 28.6), 0.5, 1.4, [(77.21, 28.63, "DELHI", 70), (79.03, 28.8, "RAMPUR", -70)])


MAPS = {"ferghana_panipat": m_ferghana_panipat, "peshawar_delhi": m_peshawar_delhi, "home": m_home,
        "ice": m_ice, "agra": m_agra, "ganga": m_ganga, "goa_agra": m_goa_agra, "gujarat": m_gujarat,
        "delhi": m_delhi, "rampur": m_rampur}

if __name__ == "__main__":
    set_size(1920, 1080)
    names = sys.argv[1:] or list(MAPS)
    rows = [np.hstack([cv2.resize(MAPS[n](t), (480, 270)) for t in (0.2, 0.6, 1.0)]) for n in names]
    for i in range(0, len(rows), 5):
        cv2.imwrite(os.path.join(HERE, f"maps_preview_{i // 5}.jpg"), np.vstack(rows[i:i + 5]))
    print("ok")
