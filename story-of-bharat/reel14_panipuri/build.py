"""Reel 14 - the pani puri seller and the forty lakh notice (9:16, under 55 s). Script: SCRIPT.md (locked 2026-12-15).
    python build.py            (AUDIO_ONLY=1 voice and timing; SHEET=1 stills of the drawn scenes)
Drawn scenes are laid out natively at 1080x1920: big text sits at y 380, captions at y 1480, so content stays in y 540-1360."""
import os, sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "..", "panipuri_assets")
sys.path[:0] = [os.path.join(HERE, "..", "engine"), A, os.path.join(HERE, "..", "mughal_assets")]
import reelkit  # noqa: E402
from reelkit import V, M  # noqa: E402
import gfx as g  # noqa: E402
import paper_maps as pm  # noqa: E402
import panipuri_maps as pp  # noqa: E402
W, H = 1080, 1920
g.W, g.H = W, H; pm.W, pm.H = W, H
e, T = g.e, g.T


def photo(name, xc, label=True):
    """Gemini still, filled to 9:16 with a slow push; the small corner mark is painted out as in build_doc.py."""
    a = cv2.imread(os.path.join(A, "gemini", name + ".png")); h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (int(.91 * w), int(.84 * h)), int(.032 * w), 255, -1); a = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)

    def f(t):
        s = H / h * (1 + .12 * e(t)); cx = min(max(xc * w, W / 2 / s), w - W / 2 / s)
        fr = cv2.warpAffine(a, np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - h / 2 * s]]), (W, H), flags=cv2.INTER_CUBIC)
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); d = g.ImageDraw.Draw(im, "RGBA")
        if label: T(d, 44, 110, "Illustration", 34, g.CREAM, .9, "reg", "lm", halo=g.DK)
        return g.out(im)
    return f


def notice(t):
    im, d = g.scene("dark"); k = min(1, t / .16); k = k * k                       # falls fast, then a small shake
    sh = 16 * np.sin(t * 90) * np.exp(-max(0, t - .16) * 14) if t > .16 else 0
    g.draw_notice(im, 540 + sh, 960 - (1 - k) * 1200, 800 * (1.5 - .5 * k), -3 + 16 * (1 - k), 4011019); return g.out(im)


def phone(t):
    im, d = g.scene("dark"); d.rounded_rectangle([170, 560, 910, 2000], 70, fill=(24, 24, 28), outline=(120, 120, 128), width=9)
    d.rounded_rectangle([205, 600, 875, 2000], 44, fill=(248, 248, 250)); n = t * 18
    for j in range(8):
        y = 880 + (j + n % 1) * 118; i = int(n) - j
        if i < 0: continue
        v = (20, 40, 20, 60, 20, 40, 80)[i % 7]; d.rounded_rectangle([235, y, 845, y + 102], 22, fill=(228, 244, 232))
        T(d, 265, y + 51, "Payment received", 40, g.INK, f="reg", anchor="lm"); T(d, 818, y + 51, f"+₹{v}", 48, g.GREEN, anchor="rm")
    d.rectangle([212, 640, 868, 872], fill=(248, 248, 250))
    T(d, 540, 680, "This year", 50, (110, 110, 120), f="reg"); T(d, 540, 785, "₹" + g.inr(4011019 * e(t, 0, .8)), 106, g.GREEN, f="black")
    T(d, 44, 110, "Illustration", 34, g.CREAM, .9, "reg", "lm"); return g.out(im)


HS, LIM = [.3, .48, .22, .62, .4], 820
def bars(stage):
    def f(t):
        im, d = g.scene("paper"); base = 1330
        for j, h in enumerate(HS + [.92]):
            k = e(t, .04 * j, .04 * j + .35) if stage == 0 else 1
            if j == 5: k = .62 if stage == 1 and t < .15 else (.62 * k if stage == 0 else .62 + .38 * e(t, .15, .5))
            top = base - 700 * h * k; hot = j == 5 and top < LIM; x = 110 + j * 150
            d.rectangle([x, top, x + 108, base], fill=(g.RED if hot else (86, 120, 150)) + (255,))
            if hot: T(d, x + 54, top - 62, "!", 120, g.RED, f="black")
        d.line([80, base, 1000, base], fill=g.INK, width=7); d.line([80, LIM, 80 + 920 * (e(t, .3, .6) if stage == 0 else 1), LIM], fill=g.RED, width=9)
        T(d, 90, LIM - 58, "₹40 lakh a year", 62, g.RED, e(t, .45, .6) if stage == 0 else 1, anchor="lm")
        T(d, 540, 1385, "Illustration, not real accounts", 34, (120, 100, 85), f="reg"); return g.out(im)
    return f


def sign(t):
    im, d = g.scene("dark"); sp, q = g.sprite(1100, 900); q.rectangle([10, 90, 1090, 890], fill=(186, 142, 92))
    for y in range(110, 890, 26): q.line([10, y, 1090, y], fill=(174, 130, 82), width=3)
    q.line([300, 92, 550, 4, 800, 92], fill=(220, 210, 190), width=7)
    T(q, 550, 280, "UPI", 260, (40, 30, 28), f="hand"); T(q, 550, 530, "NOT", 170, g.RED, f="hand"); T(q, 550, 735, "ACCEPTED", 170, g.RED, f="hand")
    k = e(t, 0, .22); g.paste(im, sp, 540, 960 - (1 - k) * 1100, 940, 1, 6 * np.sin(t * 8) * np.exp(-t * 2))
    T(d, 540, 1385, "Illustration", 34, (150, 136, 120), f="reg"); return g.out(im)


def ledger(t):
    im, d = g.scene("ledger"); x0, x1 = 300, 1010
    for j, (a, b) in enumerate((("Sales, one day", "about ₹1,000"), ("Ingredients", "about ₹270"))):
        k = e(t, .03 + .14 * j, .12 + .14 * j); y = 620 + j * 190
        T(d, x0, y, a, 56, g.INK, k, "hand", "lm"); T(d, x1, y + 82, b, 72, (g.GREEN, g.RED)[j], k, "hand", "rm")
    d.line([x0, 1000, x0 + 710 * e(t, .3, .42), 1000], fill=g.INK, width=6); p = g.pop(t, .42, .1)
    if p:
        T(d, 655, 1135, "₹22,500", 124 * p, g.RED, f="hand"); T(d, 655, 1238, "a month, on paper", 56, g.INK, e(t, .52, .6), "hand")
        d.arc([275, 1025, 1035, 1350], -90, -90 + 360 * e(t, .55, .8), fill=g.RED, width=10)
    return g.out(im)


def karnataka(t):
    title, pp.title_box = pp.title_box, lambda *a: None
    try: return np.asarray(pp.MAPS["karnataka"](t))[..., :3]
    finally: pp.title_box = title


MAPS = {"notice": notice, "seller": photo("G1", .44), "cart": photo("G1", .74), "phone": phone, "bars0": bars(0), "bars1": bars(1), "sign": sign, "ledger": ledger,
        "karnataka": karnataka, "nobody": photo("G2", .5)}
U, GS = "U P I", "G S T"
LINES = [  # caption, spoken (None = same), big text, visuals, optional text size
    ("A forty lakh tax notice. For a pani puri seller.", None, "₹40 LAKH TAX NOTICE", [M("notice", .52), M("seller", .48)], 84, 205),
    ("Want to know why? Forty lakh wasn't the tax. Reportedly, it's what customers paid him online, in just one year.", None, "PAYMENTS,\\NNOT TAX", [M("cart", .26), M("phone", .74)], 130),
    ("Every time you scan and pay, it leaves a record.", None, "", [V("36147818", 1, .2)]),
    ("Cash leaves no trail. UPI does.", f"Cash leaves no trail. {U} does.", "", [V("17060680", 1, .55, w=.55), V("5226464", 0, .62, w=.45)]),
    ("Sell goods worth over forty lakh a year, and you usually have to register for GST.", f"Sell goods worth over forty lakh a year, and you usually have to register for {GS}.", "GST LINE", [M("bars0")]),
    ("The tax office reportedly saw he'd crossed that line.", None, "CROSSED", [M("bars1")]),
    ("But payments are not profit.", None, "NOT PROFIT", [V("30505187", 1, .5)]),
    ("And he wasn't alone. In July 2025, thousands of small traders in Karnataka got notices too.", None, "KARNATAKA\\NJULY 2025", [M("karnataka")], 120),
    ("Some put up signs: UPI not accepted.", f"Some put up signs: {U} not accepted.", "", [M("sign")]),
    ("So what does one cart really make?", None, "", [V("31852375", 2, .5)]),
    ("At one stall in Bengaluru, about twenty-two thousand five hundred rupees a month, on paper.", None, "ONE STALL, 2022", [M("ledger")], 100),
    ("But who gets to keep it?", None, "WHO KEEPS IT?", [M("nobody")]),
]


def snd(kind):
    x = np.arange(12000 if kind == "thud" else 8400) / 24000
    if kind == "thud": return .55 * np.sin(2 * np.pi * (75 - 40 * x) * x) * np.exp(-x * 13)
    return .09 * (np.sin(2 * np.pi * 1320 * x) + .6 * np.sin(2 * np.pi * 1980 * x)) * np.exp(-x * 16)


SFX = [(1, .09, snd("thud"))] + [(2, k, snd("ping")) for k in (.3, .42, .54, .66, .78)] + [(6, .45, snd("thud"))]
if __name__ == "__main__":
    if os.environ.get("SHEET"):
        fs = [cv2.resize(MAPS[n](t), (270, 480), interpolation=cv2.INTER_AREA) for n in MAPS for t in (.35, .95)]
        fs += [fs[0] * 0] * (-len(fs) % 9)
        cv2.imwrite(os.path.join(HERE, "sheet.jpg"), np.vstack([np.hstack(fs[i:i + 9]) for i in range(0, len(fs), 9)])); sys.exit()
    os.environ.setdefault("TAIL", "0.4")
    reelkit.build(HERE, LINES, MAPS, "REEL14_Panipuri_Notice.mp4", os.path.join(A, "stock"), os.path.join(A, "hist"), SFX)
