"""Paper-atlas maps for the pani puri documentary, built on mughal_assets/paper_maps.py.
python panipuri_maps.py [name ...] -> build/map_<name>.jpg (last frame). Kashmir rules come from paper_maps."""
import os, sys
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mughal_assets'))
from paper_maps import base, view, ease, north_fade, frame_decor, draw, city, route, interp, title_box, font, _india_pins

BLR, VAD, NAINI = (77.59, 12.97), (73.18, 22.31), (81.87, 25.38)
KALI, KOKK, JAL = (78.80, 13.63), (78.0, 14.0), (79.35, 26.15)


def _m(t, c0, c1, z0, z1, fn, title):
    b = base('india'); e = ease(t)
    fr, P = view(b, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e, z0 + (z1 - z0) * e)
    fr = north_fade(fr, P)

    def dr(d):
        fn(d, P, t)
        if title: title_box(d, title, ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def m_bengaluru(t):
    return _india_pins(t, (79, 19), (77.8, 13.2), 0.45, 1.35, [(*BLR, 'BENGALURU', {'big': True, 'size': 60, 'dy': -56})], 'ONE REAL STALL, 2022')


def m_bengaluru2(t):
    return _india_pins(min(1, t * 1.5), (79, 17), (77.7, 13.1), 0.6, 1.7, [(*BLR, 'BENGALURU', {'big': True, 'size': 64, 'dy': -56})], 'BACK TO THE STALL')


def m_vadodara(t):
    return _india_pins(t, (78, 21), (73.6, 22.4), 0.5, 1.2, [(*VAD, 'VADODARA', {'big': True, 'size': 58, 'dy': -54})], 'VADODARA, 2025')


def m_andhra(t):
    return _india_pins(t, (79.5, 17), (79.0, 14.2), 0.55, 1.3, [(*KALI, 'KALIKIRI', {'big': True, 'size': 56, 'dy': -54})], 'ANDHRA PRADESH')


def m_karnataka(t):
    spots = [(75.0, 15.4), (76.4, 15.2), (75.2, 13.4), (76.9, 14.2), (77.6, 13.0), (76.6, 12.3), (74.7, 14.4),
             (76.8, 17.2), (75.7, 16.5), (76.0, 12.9), (77.0, 16.2), (75.9, 14.4)]

    def fn(d, P, t):
        for j, s in enumerate(spots):
            a = ease((t - 0.12 - 0.05 * j) / 0.08)
            if a <= 0: continue
            x, y = P(*s); y -= (1 - a) * 60; w, h = 34, 44; A = int(255 * a)
            d.rectangle([x - w, y - h, x + w, y + h], fill=(255, 253, 245, A), outline=(150, 30, 30, A), width=4)
            for k in range(3): d.line([x - 20, y - 22 + k * 16, x + 20, y - 22 + k * 16], fill=(120, 110, 100, A), width=3)
    return _m(t, (77.5, 16), (76.4, 14.7), 0.7, 1.15, fn, 'KARNATAKA, JULY 2025')


NAMES = [((77.21, 28.63), 'GOLGAPPA', 'Delhi', (0, -64)), ((88.36, 22.57), 'PHUCHKA', 'Kolkata', (30, -64)),
         ((78.47, 17.38), 'GUP CHUP', 'Hyderabad', (0, -64)), ((72.88, 19.07), 'PANI PURI', 'Mumbai', (-40, -64))]


def _names(lo, hi):
    """Names 0..lo-1 are already there, lo..hi-1 appear one after the other."""
    def f(t):
        def fn(d, P, t):
            for j, (c, n, pl, o) in enumerate(NAMES):
                a = 1.0 if j < lo else (ease((t - 0.08 - 0.42 * (j - lo)) / 0.12) if j < hi else 0)
                if a <= 0: continue
                x, y = P(*c); city(d, x, y, n, a, size=64, dx=o[0], dy=o[1], big=True, col=(150, 30, 30))
                d.text((x + o[0], y + 44), pl, font=font(36, ital=True), anchor='mm', fill=(60, 42, 30, int(255 * a)))
        z = 0.5 + 0.01 * lo
        return _m(t, (80, 21.9), (80, 21.9), z, z + 0.02, fn, 'ONE SNACK, MANY NAMES' if lo >= 4 else '')
    return f


def _routes(src, dst, title, c0, c1, z0, z1, names):
    def f(t):
        def fn(d, P, t):
            for j, (c, n) in enumerate(src):
                for dd in dst:
                    route(d, interp(P, [c, ((c[0] + dd[0]) / 2 + 0.9, (c[1] + dd[1]) / 2), dd], 70), ease((t - 0.15 - 0.08 * j) / 0.5), width=7)
                city(d, *P(*c), n, ease((t - 0.05 * j) / 0.12), size=46, dx={'BIHAR': 150, 'UTTAR PRADESH': -90}.get(n, 0), dy=6 if n == 'BIHAR' else -44)
            for dd, n in zip(dst, names): city(d, *P(*dd), n, ease((t - 0.55) / 0.12), size=56, big=True, dx=-230, dy=6)
        return _m(t, c0, c1, z0, z1, fn, title)
    return f


def m_walk(t):
    def fn(d, P, t):
        route(d, interp(P, [KOKK, (78.1, 14.8), (78.2, 15.5)], 40), ease((t - 0.1) / 0.35), width=12)
        if t > 0.5: route(d, interp(P, [(78.2, 15.5), (78.9, 20.5), JAL], 80), ease((t - 0.5) / 0.4), col=(90, 80, 70), width=6)
        city(d, *P(*KOKK), 'ON FOOT: 150+ KM', ease(t / 0.15), size=50, dx=-300, dy=0)
        city(d, *P(*JAL), 'HOME, UTTAR PRADESH', ease((t - 0.8) / 0.12), size=50, big=True, dx=-350, dy=4)
        if t > 0.55: city(d, *P(78.95, 20.6), 'BY TRUCK', ease((t - 0.55) / 0.12), size=42, dx=150, dy=0)
    return _m(t, (79, 17), (79.5, 18.8), 0.6, 0.5, fn, 'THE WALK HOME, MAY 2020')


UP, BIH, ODI, MP = (80.9, 25.9), (85.2, 25.3), (84.8, 20.6), (78.6, 24.0)
MAPS = {'bengaluru': m_bengaluru, 'bengaluru2': m_bengaluru2, 'vadodara': m_vadodara, 'karnataka': m_karnataka,
        'andhra': m_andhra, 'walk': m_walk,
        'names0': _names(0, 0), 'names2': _names(0, 2), 'names4': _names(2, 4), 'names': _names(4, 4),
        'blr_routes': _routes([(UP, 'UTTAR PRADESH'), (BIH, 'BIHAR'), (ODI, 'ODISHA')], [BLR], 'WHO SERVES BENGALURU?',
                              (81, 19.0), (80.8, 19.0), 0.42, 0.44, ['BENGALURU']),
        'cities': _routes([(UP, ''), (BIH, ''), (ODI, ''), (MP, '')], [(72.88, 19.07), BLR], 'LEAVING HOME FOR WORK',
                          (80, 19.0), (80, 19.0), 0.42, 0.44, ['MUMBAI', 'BENGALURU']),
        'ajay': _routes([(NAINI, 'NAINI, UTTAR PRADESH')], [BLR], "AJAY'S JOURNEY", (80.5, 19), (80.2, 18.8), 0.43, 0.46, ['BENGALURU'])}

if __name__ == '__main__':
    for n in sys.argv[1:] or list(MAPS):
        cv2.imwrite(os.path.join(HERE, 'build', f'map_{n}.jpg'), MAPS[n](1.0), [cv2.IMWRITE_JPEG_QUALITY, 82])
