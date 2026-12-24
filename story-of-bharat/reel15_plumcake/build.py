"""Reel 15 - India's first Christmas cake, Thalassery 1883 (9:16, under 55 s). Script: SCRIPT.md (2026-12-23).
    python build.py            (AUDIO_ONLY=1 voice and timing; SHEET=1 stills of every scene)
New here: punch-in and screen shake on key words (reelkit fx), and a GeoHistory-style date plate and icon disk
(idea taken from the explainer-video repo) on the paper map."""
import os, sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets"); GM = os.path.join(A, "gemini")
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "panipuri_assets"), os.path.join(HERE, "..", "mughal_assets")]
import reelkit  # noqa: E402
from reelkit import M  # noqa: E402
import gfx as g  # noqa: E402
import paper_maps as pm  # noqa: E402
W, H = 1080, 1920
g.W, g.H = W, H; pm.W, pm.H = W, H
e, T = g.e, g.T
THAL, ANJ = (75.49, 11.75), (75.53, 11.86)
CHAR, YEL = (38, 38, 42), (255, 222, 20)


def photo(name, xc=.5, move="push", label=True):
    """Gemini still, filled to 9:16 with a slow push or pull; the small corner mark is painted out."""
    C = {}

    def f(t):
        if "a" not in C:
            a = cv2.imread(os.path.join(GM, name + ".png")); hh, ww = a.shape[:2]; m = np.zeros((hh, ww), np.uint8)
            cv2.circle(m, (int(.841 * ww), int(.911 * hh)), int(.042 * ww), 255, -1); C["a"] = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
        a = C["a"]; h, w = a.shape[:2]
        z = 1 + .12 * (e(t) if move == "push" else 1 - e(t))
        s = max(H / h, W / w) * z; cx = min(max(xc * w, W / 2 / s), w - W / 2 / s)
        fr = cv2.warpAffine(a, np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - h / 2 * s]]), (W, H), flags=cv2.INTER_CUBIC)
        if not label: return fr
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = g.ImageDraw.Draw(im, "RGBA")
        T(d, 44, 110, "Illustration", 34, g.CREAM, .9, "reg", "lm", halo=g.DK)
        return g.out(im)
    return f


def plate(d, x, y, text, size, a=1.0):
    """GeoHistory-style label: white type on a translucent charcoal plate."""
    if a <= 0: return
    w = g.F("bold", size).getlength(text) / 2 + 30
    d.rectangle([x - w, y - size * .8, x + w, y + size * .8], fill=CHAR + (int(215 * a),))
    T(d, x, y, text, size, (255, 255, 255), a)


def disk(d, x, y, r, a, icon):
    """Yellow pictogram disk with a black ring."""
    if a <= 0: return
    A_ = int(255 * a); r = r * (0.6 + 0.4 * a)
    d.ellipse([x - r, y - r, x + r, y + r], fill=YEL + (A_,), outline=(20, 20, 20, A_), width=7)
    if icon == "cake":
        d.rectangle([x - r * .55, y - r * .05, x + r * .55, y + r * .45], fill=(110, 60, 30, A_))
        d.rectangle([x - r * .55, y - r * .2, x + r * .55, y - r * .02], fill=(250, 245, 235, A_))
        for k in (-.3, 0, .3): d.ellipse([x + r * k - 8, y + r * .1 - 8, x + r * k + 8, y + r * .1 + 8], fill=(170, 30, 40, A_))
    else:   # cinnamon sticks
        for k in (-.25, .1): d.rounded_rectangle([x - r * .6, y + r * k - 16, x + r * .6, y + r * k + 16], 14, fill=(150, 80, 35, A_), outline=(90, 45, 20, A_), width=4)


def m_thal(t):
    b = pm.base("india"); k = e(t, 0, .8)
    lon, lat, z = 78.5 + (75.9 - 78.5) * k, 20 + (11.9 - 20) * k, .5 + (2.4 - .5) * k
    fr, P = pm.view(b, lon, lat, z); fr = pm.north_fade(fr, P)

    def dr(d):
        x, y = P(*THAL); a = e(t, .55, .7)
        if a > 0:
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(200, 40, 40, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=5)
            plate(d, x + 210, y + 4, "Thalassery", 54, a)
        xa, ya = P(*ANJ); b_ = e(t, .7, .82)
        if b_ > 0:
            d.line([xa, ya, xa + 40, ya - 160], fill=(30, 30, 30, int(230 * b_)), width=5)
            d.ellipse([xa - 12, ya - 12, xa + 12, ya + 12], fill=(30, 30, 30, int(255 * b_)), outline=(255, 255, 255, int(255 * b_)), width=4)
        disk(d, xa + 40, ya - 230, 78, e(t, .7, .82), "cinnamon")
        plate(d, xa + 300, ya - 230, "Cinnamon estate", 44, e(t, .75, .85))
        plate(d, 540, 300, "Kerala's spice coast", 56, e(t, 0, .12)); plate(d, 540, 400, "December 1883", 64, e(t, .05, .18))
    return pm.frame_decor(pm.draw(fr, dr))


ING = ["Flour", "Sugar", "Dried fruit", "French brandy"]
def recipe(stage):
    def f(t):
        im, d = g.scene("ledger"); T(d, 540, 520, "Plum cake", 90, g.RED, 1, "hand")
        for j, s in enumerate(ING):
            a = (e(t, .08 + .17 * j, .16 + .17 * j) if stage == 0 else 1); y = 700 + j * 150
            T(d, 230, y, "• " + s, 76, g.INK, a, "hand", "lm")
        if stage == 1:
            k = e(t, .1, .3); y = 700 + 3 * 150
            d.line([210, y, 210 + 640 * k, y], fill=g.RED, width=14)
            p = g.pop(t, .35, .1)
            if p: T(d, 540, 1300, "not in Thalassery", 72 * p, g.RED, 1, "black")
        return g.out(im)
    return f


MAPS = {"cake": photo("P1", .5), "cake2": photo("P1", .5, "pull"), "map": m_thal, "planter": photo("P2", .5), "ship": photo("P3", .5),
        "bakery": photo("P4", .5), "bakery2": photo("P4", .4, "pull"), "handover": photo("P5", .5), "list0": recipe(0), "list1": recipe(1),
        "brew": photo("P6", .5), "fruit": photo("P7", .5), "taste": photo("P8", .5), "shelf": photo("P9", .5), "shop": photo("P10", .5)}
LINES = [  # caption, spoken (None = same), big text, visuals, size, y, fx
    ("Did you know India's first Christmas cake had no brandy in it?", None, "NO BRANDY?", [M("cake")], 150, 380, {"punch": [.72], "shake": [.72]}),
    ("Want to know why?", None, "", [M("cake2")]),
    ("December 1883. Thalassery, on Kerala's spice coast.", None, "", [M("map")]),
    ("A British planter, Murdoch Brown, runs a cinnamon estate nearby.", None, "", [M("planter")]),
    ("He comes back from England with a plum cake.", None, "", [M("ship")]),
    ("He takes it to a local baker, Mambally Bapu.", None, "MAMBALLY\\NBAPU", [M("bakery")], 120, 380, {"punch": [.6]}),
    ("Bapu bakes bread and biscuits. But never a cake like this.", None, "", [M("bakery2", .5), M("handover", .5)]),
    ("Brown lists what goes in it.", None, "", [M("list0")]),
    ("Flour, sugar, dried fruit... and French brandy.", None, "", [M("list0")], 0, 0, {"punch": [.78]}),
    ("But in Thalassery, there's no French brandy.", None, "", [M("list1")], 0, 0, {"shake": [.32]}),
    ("So Bapu makes his own.", None, "", [M("brew")]),
    ("A brew of cashew fruit and Kerala bananas.", None, "CASHEW +\\NBANANA", [M("fruit")], 120, 380, {"punch": [.3]}),
    ("Brown loves it, and reportedly orders a dozen more.", None, "12 MORE", [M("taste")], 170, 380, {"punch": [.75], "shake": [.75]}),
    ("That's why, it's said, India's first Christmas cake was soaked in a Kerala brew.", None, "A KERALA\\NBREW", [M("cake")], 120),
    ("Today, plum cake sells across India every December.", None, "", [M("shelf")]),
    ("And Bapu's bakery in Thalassery is still open.", None, "STILL OPEN", [M("shop")], 150, 380, {"punch": [.8]}),
]


def snd(kind):
    x = np.arange(12000 if kind == "thud" else 8400) / 24000
    if kind == "thud": return .55 * np.sin(2 * np.pi * (75 - 40 * x) * x) * np.exp(-x * 13)
    return .09 * (np.sin(2 * np.pi * 1320 * x) + .6 * np.sin(2 * np.pi * 1980 * x)) * np.exp(-x * 16)


SFX = [(1, .72, snd("thud")), (10, .32, snd("thud")), (13, .75, snd("ping")), (16, .8, snd("thud"))]
if __name__ == "__main__":
    if os.environ.get("SHEET"):
        fs = [cv2.resize(MAPS[n](t), (270, 480), interpolation=cv2.INTER_AREA) for n in MAPS for t in (.35, .95)]
        fs += [fs[0] * 0] * (-len(fs) % 10)
        cv2.imwrite(os.path.join(HERE, "sheet.jpg"), np.vstack([np.hstack(fs[i:i + 10]) for i in range(0, len(fs), 10)])); sys.exit()
    os.environ.setdefault("TAIL", "0.4")
    reelkit.build(HERE, LINES, MAPS, "REEL15_PlumCake_1883.mp4", os.path.join(A, "stock"), os.path.join(A, "hist"), SFX)
