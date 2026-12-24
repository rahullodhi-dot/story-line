"""Paper-atlas maps for the opium documentary, built on mughal_assets/paper_maps.py.
python opium_maps.py [name ...] -> build/map_<name>.jpg (last frame) for checking.
India detail uses the 'india' base; India-to-China maps use an Asia base; the Pearl River uses a delta base.
Everything north of 31.5 N fades out (no Kashmir)."""
import os, sys
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mughal_assets'))
import paper_maps as pm
from paper_maps import base, view, ease, north_fade, frame_decor, draw, city, route, interp, title_box, region_label

_B = {}


class DeltaBase(pm.Base):
    def _rivers(self, d, lon0, lon1, lat0, lat1):          # thin rivers at this big scale
        k = self.k; self.k = 150
        try: super()._rivers(d, lon0, lon1, lat0, lat1)
        finally: self.k = k


def B(key):
    if key not in _B:
        if key == 'asia': _B[key] = pm.Base('asia_opium_v1', 66, 124, -3, 34, 46)
        elif key == 'delta': _B[key] = DeltaBase('delta_opium_v2', 112.6, 115.0, 21.6, 23.6, 820, state_labels=False)
        else: _B[key] = base('india')
    return _B[key]


PATNA, GHAZ, CAL, BOM, MAD, MALWA = (85.14, 25.61), (83.58, 25.58), (88.36, 22.57), (72.88, 19.07), (80.27, 13.08), (75.86, 22.72)
VILL = (85.55, 25.95)
MALACCA, SING = (102.25, 2.19), (103.8, 1.35)
CANTON, LINTIN, HUMEN, HK, MACAU = (113.26, 23.13), (113.80, 22.42), (113.67, 22.81), (114.17, 22.28), (113.54, 22.19)
AMOY, FOOCHOW, NINGPO, SHANGHAI = (118.09, 24.48), (119.30, 26.08), (121.55, 29.87), (121.47, 31.23)
# sea lane: Calcutta down the Bay, round Sumatra's tip, up the Strait, across the South China Sea
LANE = [CAL, (89.0, 20.5), (91.5, 15.0), (95.0, 8.0), (98.0, 5.0), (100.5, 3.4), MALACCA, (103.9, 1.6), (105.5, 4.5),
        (109.0, 11.0), (112.0, 17.5), (113.6, 21.6), LINTIN]
RED, SILVER, INK = (190, 40, 30), (110, 120, 135), (60, 42, 30)


def _m(key, t, c0, c1, z0, z1, fn, title, fade=31.5):
    b = B(key); k = ease(t)
    fr, P = view(b, c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k, z0 + (z1 - z0) * k)
    if key != 'delta': fr = north_fade(fr, P, fade)

    def dr(d):
        fn(d, P, t)
        if title: title_box(d, title, ease(t / 0.15))
    return frame_decor(draw(fr, dr))


def pin(d, P, c, name, a, **k):
    if a > 0: city(d, *P(*c), name, a, **k)


def labels_asia(d, P, t, a=1.0):
    for lo, la, s in ((79.5, 21.5, 'INDIA'), (104.0, 27.5, 'CHINA'), (88.5, 15.5, 'Bay of Bengal'),
                      (113.0, 14.0, 'South China Sea'), (75.0, 10.0, 'Arabian Sea')):
        region_label(d, *P(lo, la), s, 40 if s.isupper() else 34, a)


# ---------- the maps
def m_hook(t):
    def fn(d, P, t):
        labels_asia(d, P, t, ease(t / 0.2))
        route(d, interp(P, [PATNA, CAL] + LANE[1:-1] + [HK], 260), ease((t - 0.1) / 0.7), width=9)
        pin(d, P, PATNA, 'BIHAR', ease((t - 0.05) / 0.1), size=44)
        pin(d, P, CAL, 'CALCUTTA', ease((t - 0.25) / 0.1), size=40, dx=130, dy=0)
        pin(d, P, HK, 'HONG KONG', ease((t - 0.8) / 0.1), size=52, big=True, dx=0, dy=-54)
    return _m('asia', t, (95, 15), (98, 15), 0.78, 0.8, fn, '')


def m_patna(t):
    def fn(d, P, t):
        pin(d, P, PATNA, 'PATNA', ease((t - 0.1) / 0.15), size=56, big=True)
    return _m('india', t, (82, 23), (85.0, 25.0), 0.7, 1.35, fn, 'BIHAR, 1830s')


def m_factories(t):
    def fn(d, P, t):
        pin(d, P, PATNA, 'PATNA', ease((t - 0.1) / 0.12), size=56, big=True, dx=40)
        pin(d, P, GHAZ, 'GHAZIPUR', ease((t - 0.45) / 0.12), size=56, big=True, dx=-60)
    return _m('india', t, (84.5, 25.4), (84.4, 25.5), 1.8, 2.0, fn, 'TWO OPIUM FACTORIES')


def m_to_patna(t):
    def fn(d, P, t):
        pin(d, P, GHAZ, 'GHAZIPUR', 1, size=48)
        pin(d, P, PATNA, 'PATNA', 1, size=56, big=True, dx=40)
        route(d, interp(P, [VILL, (85.4, 25.8), PATNA], 40), ease((t - 0.1) / 0.6), width=8)
        pin(d, P, VILL, "RAMDIN'S VILLAGE", ease(t / 0.1), size=38, dx=60, dy=-40)
    return _m('india', t, (84.6, 25.4), (84.9, 25.5), 1.4, 1.55, fn, '')


def m_river(t):
    def fn(d, P, t):
        route(d, interp(P, [PATNA, (86.5, 25.3), (87.8, 25.0), (88.2, 24.0), CAL], 120), ease((t - 0.05) / 0.8), width=9)
        pin(d, P, PATNA, 'PATNA', 1, size=48)
        pin(d, P, CAL, 'CALCUTTA', ease((t - 0.75) / 0.12), size=56, big=True, dx=40)
    return _m('india', t, (86.3, 24.3), (86.8, 24.0), 1.05, 1.15, fn, 'DOWN THE GANGA')


def _silver(back):
    def f(t):
        def fn(d, P, t):
            labels_asia(d, P, t)
            pin(d, P, CANTON, 'CANTON', 1, size=50, big=True, dx=0, dy=-50)
            for j, y in enumerate((9, 13, 17)):
                pts = [(67, y), (88, y - 6), (105, y - 2), CANTON]
                if back: pts = pts[::-1]
                route(d, interp(P, pts, 200), ease((t - 0.1 - 0.12 * j) / 0.6), col=SILVER if not back else RED, width=7)
            region_label(d, *P(77, 3.5), 'SILVER, OUT OF BRITAIN' if not back else 'SILVER, BACK OUT OF CHINA', 40,
                         ease((t - 0.3) / 0.2), (80, 80, 90) if not back else RED)
        return _m('asia', t, (95, 14), (95, 14), 0.76, 0.78, fn, 'SILVER FOR TEA' if not back else 'OPIUM FOR SILVER')
    return f


def m_route(t):
    def fn(d, P, t):
        labels_asia(d, P, t)
        route(d, interp(P, LANE, 300), ease((t - 0.05) / 0.85), width=9)
        pin(d, P, CAL, 'CALCUTTA', ease(t / 0.1), size=46, dx=150, dy=0)
        pin(d, P, MALACCA, 'STRAITS OF MALACCA', ease((t - 0.45) / 0.1), size=40, dx=-250, dy=0)
        pin(d, P, CANTON, 'CANTON', ease((t - 0.85) / 0.1), size=46, dy=-48)
    return _m('asia', t, (96, 13), (100, 12), 0.8, 0.84, fn, 'THE OPIUM ROUTE, 1830s')


def m_sources(t):
    def fn(d, P, t):
        pin(d, P, PATNA, 'PATNA', ease((t - 0.05) / 0.1), size=46)
        pin(d, P, GHAZ, 'GHAZIPUR', ease((t - 0.12) / 0.1), size=46, dy=40)
        pin(d, P, MALWA, 'MALWA', ease((t - 0.4) / 0.1), size=50, big=True)
        route(d, interp(P, [MALWA, (74.5, 21.0), BOM], 60), ease((t - 0.5) / 0.35), width=8)
        pin(d, P, BOM, 'BOMBAY', ease((t - 0.8) / 0.1), size=50, big=True, dx=-150, dy=0)
    return _m('india', t, (80, 22.5), (80, 22.3), 0.62, 0.66, fn, 'WHERE THE OPIUM CAME FROM')


def _delta(hl=None, title='THE PEARL RIVER, 1830s', hk_at=0.75):
    def f(t):
        def fn(d, P, t):
            for j, (c, n) in enumerate(((CANTON, 'CANTON'), (HUMEN, 'HUMEN'), (LINTIN, 'LINTIN'), (MACAU, 'MACAU'))):
                big = (n == hl)
                pin(d, P, c, n, ease((t - 0.05 - 0.08 * j) / 0.1), size=56 if big else 44, big=big, col=RED if big else INK)
            if hk_at is not None:
                pin(d, P, HK, 'HONG KONG', ease((t - hk_at) / 0.12), size=60, big=True, col=RED, dy=-56)
        c = {'HUMEN': (113.7, 22.8)}.get(hl, (113.75, 22.65))
        return _m('delta', t, c, c, 0.55, 0.62, fn, title)
    return f


def m_troops(t):
    def fn(d, P, t):
        labels_asia(d, P, t)
        route(d, interp(P, [MAD, (84, 10), (95, 6.5)] + LANE[5:-1] + [CANTON], 280), ease((t - 0.1) / 0.8), width=8)
        route(d, interp(P, LANE[:-1] + [CANTON], 280), ease((t - 0.15) / 0.8), width=8, col=(150, 60, 40))
        pin(d, P, MAD, 'MADRAS', ease(t / 0.1), size=46, dx=-130, dy=0)
        pin(d, P, CAL, 'BENGAL', ease((t - 0.05) / 0.1), size=46, dx=120, dy=0)
        pin(d, P, CANTON, 'CHINA COAST', ease((t - 0.85) / 0.1), size=46, dx=-60, dy=50)
    return _m('asia', t, (96, 13), (99, 13), 0.8, 0.82, fn, 'INDIAN SOLDIERS SENT TO CHINA')


def m_ports(t):
    def fn(d, P, t):
        region_label(d, *P(112, 27.5), 'CHINA', 46, 1)
        for j, (c, n, dx) in enumerate(((CANTON, 'CANTON', -150), (AMOY, 'AMOY', 110), (FOOCHOW, 'FOOCHOW', 140),
                                        (NINGPO, 'NINGPO', -140), (SHANGHAI, 'SHANGHAI', -170))):
            pin(d, P, c, n, ease((t - 0.1 - 0.13 * j) / 0.1), size=44, big=True, dx=dx, dy=0)
        pin(d, P, HK, 'HONG KONG', ease((t - 0.8) / 0.1), size=48, big=True, col=RED, dx=40, dy=44)
    return _m('asia', t, (116.5, 26.3), (117, 26.6), 1.45, 1.5, fn, 'TREATY OF NANKING, 1842', fade=32.2)


def m_recap(t):
    def fn(d, P, t):
        labels_asia(d, P, t)
        route(d, interp(P, [PATNA, CAL] + LANE[1:-1] + [HK], 260), ease((t - 0.05) / 0.85), width=9)
        pin(d, P, PATNA, 'GROWN IN BIHAR', ease((t - 0.0) / 0.1), size=36, dx=-240, dy=-30)
        pin(d, P, (85.14, 25.3), 'PACKED IN PATNA', ease((t - 0.25) / 0.1), size=34, dx=-240, dy=30)
        pin(d, P, CAL, 'SHIPPED FROM CALCUTTA', ease((t - 0.5) / 0.1), size=34, dx=280, dy=40)
        pin(d, P, HK, 'HONG KONG', ease((t - 0.88) / 0.1), size=52, big=True, col=RED, dy=-54)
    return _m('asia', t, (98, 15), (98, 15), 0.78, 0.8, fn, '')


def m_sassoon(t):
    def fn(d, P, t):
        labels_asia(d, P, t)
        route(d, interp(P, [BOM, (73, 12), (79, 6.5), (95, 6.5)] + LANE[5:-1] + [HK], 300), ease((t - 0.08) / 0.8), width=8)
        pin(d, P, BOM, 'BOMBAY', ease(t / 0.1), size=48, big=True, dx=150, dy=0)
        pin(d, P, HK, 'CHINA', ease((t - 0.85) / 0.1), size=48, big=True, dy=-50)
        region_label(d, *P(88, 3.5), 'DAVID SASSOON & CO.', 42, ease((t - 0.3) / 0.2), RED)
    return _m('asia', t, (96, 14), (96, 14), 0.76, 0.78, fn, 'BOMBAY TO CHINA, 1860s')


def m_bank(t):
    def fn(d, P, t):
        labels_asia(d, P, t)
        pin(d, P, HK, 'HONG KONG', 1, size=52, big=True, col=RED, dy=-52)
        route(d, interp(P, [HK, (110, 12), (104.5, 3.5), (97, 6), (80, 6), (67, 11)], 260), ease((t - 0.1) / 0.6), width=7, col=(150, 60, 40))
        region_label(d, *P(76, 3.5), 'TO EUROPE', 40, ease((t - 0.6) / 0.2), RED)
        pin(d, P, BOM, 'BOMBAY', ease((t - 0.4) / 0.1), size=44, dx=140, dy=0)
    return _m('asia', t, (95, 14), (95, 14), 0.76, 0.78, fn, 'A BANK FOR ASIA AND EUROPE, 1865')


def m_ghazipur(t):
    def fn(d, P, t):
        a = 0.6 + 0.4 * abs(((t * 3) % 2) - 1)
        pin(d, P, GHAZ, 'GHAZIPUR', a, size=62, big=True, col=RED)
        pin(d, P, PATNA, 'Patna', 0.6, size=40)
    return _m('india', t, (83.8, 25.4), (83.6, 25.5), 1.3, 1.5, fn, 'STILL RUNNING TODAY')


MAPS = {'hook': m_hook, 'patna': m_patna, 'factories': m_factories, 'to_patna': m_to_patna, 'river': m_river,
        'silver_in': _silver(False), 'silver_out': _silver(True), 'route': m_route, 'sources': m_sources,
        'delta': _delta(), 'delta_pre': _delta(hk_at=None), 'humen': _delta('HUMEN', 'HUMEN, JUNE 1839', None),
        'troops': m_troops, 'ports': m_ports, 'recap': m_recap, 'sassoon': m_sassoon, 'bank': m_bank, 'ghazipur': m_ghazipur}

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'build'), exist_ok=True)
    for n in sys.argv[1:] or list(MAPS):
        cv2.imwrite(os.path.join(HERE, 'build', f'map_{n}.jpg'), MAPS[n](1.0), [cv2.IMWRITE_JPEG_QUALITY, 82]); print('ok', n)
