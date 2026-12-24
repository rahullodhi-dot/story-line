"""Paper-atlas maps for the Damascus steel documentary (16:9), built on mughal_assets/paper_maps.py.

Bases: "india" (from paper_maps), "west" (South India to Syria), "eurasia" (India to London), "usa".
India rule (feedback-india-map): Kashmir zone stays plain land on every base; India-only views fade above 31.5N.
python damascus_maps.py [name ...]  -> paper_<name>.jpg previews (last frame)
"""
import os, sys
import cv2
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mughal_assets"))
import paper_maps as pm
from paper_maps import (Base, base, view, ease, north_fade, frame_decor, draw, city, region_label, route,
                        interp, title_box, _india_pins, W, H, INK)

pm.CACHE = os.path.join(HERE, "build"); os.makedirs(pm.CACHE, exist_ok=True)
_X = {}


def xbase(key):
    if key not in _X:
        if key == "west":
            _X[key] = Base("dm_west_v2", 22, 84, 4, 40, 52, state_labels=False)
        elif key == "eurasia":
            _X[key] = Base("dm_eurasia_v1", -12, 92, 2, 58, 30, state_labels=False)
        else:
            _X[key] = Base("dm_usa_v1", -106, -72, 22, 48, 60, state_labels=False)
    return _X[key]


def _pan(b, t, c0, c1, z0, z1):
    e = ease(t)
    return view(b, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e, z0 + (z1 - z0) * e)


KODU = (77.51, 11.11)
KONA = (78.35, 18.85)


def m_kodumanal(t):
    return _india_pins(t, (79, 20), (77.8, 11.6), 0.45, 1.3, [(*KODU, "KODUMANAL", {"big": True})],
                       "KODUMANAL, TAMIL NADU")


def m_konasamudram(t):
    return _india_pins(t, (78, 13), (78.5, 18.3), 0.9, 1.1,
                       [(*KODU, "KODUMANAL", {"size": 36}), (*KONA, "KONASAMUDRAM", {"big": True, "dx": 60})],
                       "TELANGANA: 60 STEEL CAKES")


def m_srilanka(t):
    return _india_pins(t, (78.5, 13), (80.2, 9.5), 0.8, 1.0,
                       [(*KODU, "KODUMANAL", {"size": 36}), (80.7, 7.6, "SRI LANKA", {"big": True, "dy": 0, "dx": 190})],
                       "SRI LANKA TOO")


SEA_WPS = [(76.0, 10.6), (72.5, 12.5), (64.0, 19.5), (58.0, 23.6), (56.4, 26.4), (54.0, 26.8), (51.0, 28.6),
           (51.67, 32.65), (47.0, 33.4), (44.4, 33.3), (40.0, 34.4), (36.3, 33.5)]
WEST_REG = [(46.0, 23.5, "ARABIA", 52), (55.5, 31.5, "PERSIA", 56), (38.6, 36.0, "SYRIA", 40),
            (65.5, 14.0, "Arabian Sea", 40), (78.0, 15.0, "INDIA", 56)]


def m_sea_road(t):
    b = xbase("west"); fr, P = _pan(b, t, (62, 21.5), (57, 24), 0.6, 0.58)
    rk = ease((t - 0.1) / 0.75)

    def dr(d):
        for lo, la, txt, sz in WEST_REG:
            region_label(d, *P(lo, la), txt, sz, ease(t / 0.2))
        route(d, interp(P, SEA_WPS, 300), rk)
        city(d, *P(76.0, 10.9), "SOUTH INDIA", ease(t / 0.12), dx=-190, dy=-10)
        city(d, *P(51.67, 32.65), "ISFAHAN", ease((t - 0.55) / 0.1))
        city(d, *P(36.3, 33.5), "DAMASCUS", ease((t - 0.85) / 0.1), big=True, dx=-40)
        title_box(d, "THE SEA ROAD", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_damascus(t):
    b = xbase("west"); fr, P = _pan(b, t, (42, 30), (37, 32.5), 0.75, 1.0)

    def dr(d):
        region_label(d, *P(39.5, 35.4), "SYRIA", 44, ease(t / 0.2)); region_label(d, *P(44.5, 25.0), "ARABIA", 48, ease(t / 0.2))
        city(d, *P(36.3, 33.5), "DAMASCUS", ease((t - 0.25) / 0.15), big=True)
        title_box(d, "DAMASCUS", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_london(t):
    b = xbase("eurasia"); fr, P = _pan(b, t, (60, 25), (38, 36), 0.62, 0.56)
    rk = ease((t - 0.15) / 0.6)

    def dr(d):
        region_label(d, *P(78.5, 20.5), "INDIA", 50, ease(t / 0.2))
        region_label(d, *P(15.0, 50.0), "EUROPE", 50, ease(t / 0.2))
        route(d, interp(P, [(77.0, 13.0), (65.0, 22.0), (50.0, 32.0), (35.0, 40.0), (15.0, 46.0), (-0.13, 51.5)], 240), rk)
        city(d, *P(-0.13, 51.5), "LONDON", ease((t - 0.75) / 0.12), big=True)
        title_box(d, "INDIAN STEEL REACHES LONDON", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_europe_q(t):
    b = xbase("eurasia"); fr, P = _pan(b, t, (40, 35), (40, 35), 0.55, 0.6)

    def dr(d):
        region_label(d, *P(78.5, 20.5), "INDIA", 50, 1.0)
        region_label(d, *P(15.0, 50.0), "EUROPE", 50, 1.0)
        x, y = P(42, 36)
        d.text((x, y), "?", font=pm.font(170, bold=True), fill=(190, 40, 30, int(255 * ease((t - 0.2) / 0.2))), anchor="mm")
        title_box(d, "WHY NOT MAKE ITS OWN?", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_mysore(t):
    return _india_pins(t, (79, 20), (76.8, 12.6), 0.45, 1.25, [(76.64, 12.30, "MYSORE", {"big": True})],
                       "MYSORE, 1800", [(76.0, 14.2, "Karnataka")])


def m_usa(t):
    b = xbase("usa"); fr, P = _pan(b, t, (-89, 36.5), (-88, 36), 0.42, 0.44)

    def dr(d):
        region_label(d, *P(-93.5, 40.2), "IOWA", 44, ease(t / 0.2))
        region_label(d, *P(-81.4, 27.6), "FLORIDA", 44, ease(t / 0.2))
        city(d, *P(-93.62, 42.03), "IOWA STATE UNIVERSITY", ease((t - 0.25) / 0.15), dy=50)
        city(d, *P(-82.3, 29.4), "A FLORIDA BLACKSMITH", ease((t - 0.5) / 0.15), dy=-50)
        title_box(d, "THE 1990s", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_ore(t):
    b = base("india"); fr, P = _pan(b, t, (79, 17), (78.4, 15.0), 0.7, 0.85)
    fr = north_fade(fr, P)
    g = ease((t - 0.15) / 0.4)

    def dr(d):
        for lo, la, r in [(*KONA, 150), (*KODU, 130), (76.6, 12.3, 110)]:
            x, y = P(lo, la)
            for k in range(6, 0, -1):
                rr = r * k / 6
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(200, 60, 30, int(26 * g)))
                title_box(d, "THE ORE OF INDIAN MINES", ease(t / 0.15))
    return frame_decor(draw(fr, dr))


MAPS = {"kodumanal": m_kodumanal, "konasamudram": m_konasamudram, "srilanka": m_srilanka, "sea_road": m_sea_road,
        "damascus": m_damascus, "london": m_london, "europe_q": m_europe_q, "mysore": m_mysore, "usa": m_usa,
        "ore": m_ore}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(MAPS):
        cv2.imwrite(os.path.join(HERE, "build", f"map_{n}.jpg"), MAPS[n](1.0), [cv2.IMWRITE_JPEG_QUALITY, 82])
        print("ok", n, flush=True)
