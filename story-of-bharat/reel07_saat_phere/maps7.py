"""Map for Reel 07: the Ganga plains, where the Grihya Sutras were composed. Reuses reel06 map helpers."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reel06_chai_samosa"))
import maps as m  # noqa: E402

_ST = None
GANGA = {"Uttar Pradesh", "Bihar", "Haryana", "Delhi"}


def m_ganga(t):
    global _ST
    b = m._B.get("g") or m._B.setdefault("g", m.Base("ga", 62, 104, 2, 40, 70, 25))
    if _ST is None:
        _ST = json.load(open(os.path.join(m.NE, "india_states.geojson"), encoding="utf-8"))["features"]
    # stay south of 31.5N and east of 74E: Kashmir never enters the frame
    e = m.ease(t / 0.85)
    cx0, cy0 = b.xy(82, 21); cx1, cy1 = b.xy(82.5, 25.5)
    fr, P = m.view(b, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, 0.85 + 0.25 * e)

    def dr(d):
        for f in _ST:
            for r in m.rings(f["geometry"]):
                if max(p[1] for p in r) > 31.5:
                    continue
                pts = [P(*b.xy(*p)) for p in r]
                if f["properties"]["name"] in GANGA:
                    a = m.ease((t - 0.1) / 0.3)
                    d.polygon(pts, fill=m.GOLD + (int(220 * a),))
                d.line(pts + [pts[0]], fill=(120, 98, 70, 160), width=2)
        a = m.ease((t - 0.3) / 0.2)
        x, y = P(*b.xy(81.5, 26.6))
        m.label(d, x, y - 170, "GANGA PLAINS", 60, m.GOLD, a)
        m.label(d, x, y + 170, "Grihya Sutras, ~500 BCE", 44, (250, 240, 220), a)
    return m.overlay(fr, dr)


if __name__ == "__main__":
    import cv2, numpy as np
    cv2.imwrite(os.path.join(HERE, "map_preview.jpg"), np.hstack([cv2.resize(m_ganga(t), (360, 640)) for t in (0.1, 0.5, 1.0)]))
