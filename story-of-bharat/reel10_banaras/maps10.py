"""Animated map for Reel 10 / Banaras: Germany lights up (hook comparison).

Uses the Reel 06 map engine (one land fill, no country borders). Only
Germany's own outline is drawn, filled gold. No India border is shown.
"""
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reel06_chai_samosa"))
import maps as cm  # noqa: E402
from maps import Base, view, ease, overlay, label, GOLD, admin1, rings  # noqa: E402

_B = {}
_MASK = {}


def _base():
    if "eu" not in _B:
        _B["eu"] = Base("k10_europe", -12, 32, 34, 62, 60, 50)
    return _B["eu"]


def _germany_mask(b):
    if "de" not in _MASK:
        m = Image.new("L", (b.w, b.h), 0)
        d = ImageDraw.Draw(m)
        for f in admin1():
            if f["properties"].get("admin") != "Germany":
                continue
            for r in rings(f["geometry"]):
                d.polygon([b.xy(*p) for p in r], fill=255)
        _MASK["de"] = np.asarray(m, np.float32) / 255
    return _MASK["de"]


def m_germany(t):
    """Europe, slow push into Germany; Germany fills gold, then the label pops."""
    b = _base()
    cx, cy = b.xy(10.4, 51.1)
    z = 0.95 + 0.25 * ease(t)
    mask = _germany_mask(b)
    a = ease(t / 0.35)
    img = b.img.astype(np.float32)
    gold = np.array(GOLD[::-1], np.float32)
    lit = img * (1 - 0.85 * a * mask[..., None]) + gold * (0.85 * a * mask[..., None])
    base_img = b.img
    b.img = lit.astype(np.uint8)
    fr, P = view(b, cx, cy, z)
    b.img = base_img

    def dr(d):
        k = ease((t - 0.25) / 0.25)
        x, y = P(cx, cy)
        label(d, x, y + 300, "GERMANY", 84, (250, 240, 220), k)
        label(d, x, y + 410, "8.4 CRORE PEOPLE", 64, GOLD, k)
    return overlay(fr, dr)


MAPS = {"germany": m_germany}

if __name__ == "__main__":
    for t in (0.0, 0.5, 1.0):
        cv2.imwrite(os.path.join(HERE, f"map_test_{int(t * 10)}.jpg"), m_germany(t))
