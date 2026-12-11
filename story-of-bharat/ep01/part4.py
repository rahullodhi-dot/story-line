"""Story of Bharat - Ep1 Part4: The Birth of Bharat (recap montage -> shape of the land -> rivers -> Vishnu Purana verse)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from geo import Flat, Globe, centroid, polys_live
from kit import *   # noqa

AUD = os.path.join(HERE, "part4_audio")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part4_lines.json"), encoding="utf-8"))
F_LBL, F_LBL_S, F_IT, F_TT = font(46), font(34, "serif"), font(30, "serif_i"), font(78)
G = Globe(440)
SEA_BLUE = (60, 110, 160)

HIM = [(35.5, 74.5), (34, 77), (32.6, 78.6), (31.1, 79.6), (30.1, 81.0), (29.2, 83.0), (28.4, 85.0), (28.0, 87.0),
       (27.9, 89.0), (28.0, 91.0), (28.2, 93.0), (28.6, 95.0), (28.8, 97.0)]
def peaks(fl, pts, scale=1.0, seed=4):
    rng = random.Random(seed)
    def f(d):
        for (la, lo), (la2, lo2) in zip(pts, pts[1:]):
            for k in range(4):
                u = k / 4; lat = la + (la2 - la) * u + rng.uniform(-0.4, 0.6); lon = lo + (lo2 - lo) * u + rng.uniform(-0.3, 0.3)
                x, y = fl.P(lon, lat); s = rng.uniform(16, 30) * scale
                d.polygon([(x - s, y), (x, y - s * 1.2), (x + s, y)], fill=255)
    return mk(f)

# ================================================================ S0: timeline
NODES = [("4.5 billion", "Earth forms"), ("3.5 billion", "India's oldest rocks"), ("~550 million", "Gondwana"),
         ("~180 million", "Break-up"), ("~66 million", "Deccan Traps"), ("~50 million", "Collision"), ("Today", "Himalaya rising")]
def shot0(t, dur):
    cv = PAPER.copy()
    x0, x1, y = 180, 1740, 560
    comp(cv, mk(lambda d: ppoly(d, [(x0, y), (x1, y)], P(t, 0.2, 2.0), 6)), INK)
    for i, (when, what) in enumerate(NODES):
        x = x0 + (x1 - x0) * i / (len(NODES) - 1); k = P(t, 0.6 + i * 0.6, 1.1 + i * 0.6)
        col = RED if i in (5, 6) else INK
        comp(cv, mk(lambda d: d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=255)), col, k)
        up_ = i % 2 == 0
        comp(cv, txt(when, font(34), (x, y - 70 if up_ else y + 70)), col, k)
        comp(cv, txt(what, F_IT, (x, y - 115 if up_ else y + 115)), INK, k)
    comp(cv, txt("ONE JOURNEY", font(70), (960, 180)), INK, 1, (P(t, 0.3, 1.6), "lr"))
    comp(cv, txt("(not to scale)", font(24, "serif_i"), (1740, 880), "rm"), INK, 0.6 * P(t, 4, 5))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S1: the whole journey on the globe (200 -> 0 Ma)
def ma_at(t):
    if t < 4.5: return 200.0
    if t < 15.0: return lerp(200, 48, (t - 4.5) / 10.5)
    return lerp(48, 0, P(t, 15.0, 17.0))
def shot1(t, dur):
    cv = space(t)
    Ma = ma_at(t); k = (200 - Ma) / 200
    lat0, lon0 = lerp(-40, 18, k ** 0.9), lerp(45, 80, k)
    glow = 0.35 + (0.4 * math.exp(-((Ma - 66) / 4) ** 2))
    paint_globe(cv, G, Ma, lat0, lon0, india_glow=glow)
    for j, back in enumerate((14, 28)):
        if Ma + back <= 200 and Ma < 199:
            comp(cv, outline(G, Ma + back, 501, lat0, lon0, 3), (255, 200, 140), 0.45 - 0.15 * j)
    if abs(Ma - 50) < 3:
        c = place(G, Ma, 501, lat0, lon0)
        if c: blob(cv, c[0], c[1] - 140, 160, (255, 170, 90), 0.7 * (1 - abs(Ma - 50) / 3))
    c = place(G, Ma, 501, lat0, lon0, 90, 20)
    if c: label_box(cv, "India", F_LBL, c[0], c[1], P(t, 0.3, 1.0), fg=RED)
    date_counter(cv, Ma)
    return cv, 1.02, 960, 540, 0, 0

# ================================================================ S2: shape of the land
FL = Flat(80.5, 22.5, 30)
BASE = map_base(FL)
_land = FL.land(0); LANDM = np.zeros((H, W), np.float32)
LANDM[_land.y:_land.y + _land.a.shape[0], _land.x:_land.x + _land.a.shape[1]] = _land.a / 255
OCEANM = 1 - LANDM
PEAKS = peaks(FL, HIM, 0.75)
DECCAN = mk(lambda d: d.polygon([FL.P(lo, la) for la, lo in [(22.5, 74), (22.5, 82), (20, 83.5), (17, 81.5), (14, 79.5), (12.5, 77.8),
                                                            (12.8, 75.8), (15.5, 74.6), (18.5, 73.9), (21, 73.9)]], fill=255))
WGHATS = [(21.0, 73.8), (19.5, 73.6), (18.0, 73.6), (16.5, 74.0), (15.0, 74.3), (13.5, 75.0), (12.0, 75.7), (10.5, 76.8), (8.5, 77.2)]
EGHATS = [(21.5, 85.5), (19.5, 84.5), (18.0, 83.0), (16.5, 81.0), (15.0, 79.5), (13.5, 79.0), (12.0, 78.5), (11.0, 78.0)]
THAR = mk(lambda d: d.polygon([FL.P(lo, la) for la, lo in [(29.5, 70.5), (29.8, 73.5), (28.2, 75.0), (26.5, 74.0), (24.8, 72.5), (24.5, 70.5),
                                                          (26.0, 69.5), (28.0, 69.8)]], fill=255))
def _dots():
    rng = random.Random(2)
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for _ in range(700):
        lo, la = rng.uniform(69.0, 75.5), rng.uniform(24.0, 30.0); x, y = FL.P(lo, la); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=255)
    m = np.zeros((H, W), np.float32); m[THAR.y:THAR.y + THAR.a.shape[0], THAR.x:THAR.x + THAR.a.shape[1]] = THAR.a / 255
    a = np.asarray(im, np.float32) * m
    ys, xs = np.nonzero(a)
    return Lay(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8), int(xs.min()), int(ys.min()))
from PIL import Image, ImageDraw
DOTS = _dots()
def physical(cv, t, ks):
    comp(cv, PEAKS, INK, 0.8, (ks["him"], "lr"))
    comp(cv, DECCAN, (150, 110, 70), 0.3 * ks["dec"])
    for pts in (WGHATS, EGHATS):
        comp(cv, mk(lambda d: ppoly(d, [FL.P(lo, la) for la, lo in pts], ks["ghat"], 10)), (110, 80, 50), 0.8)
    comp(cv, THAR, (220, 190, 120), 0.5 * ks["thar"]); comp(cv, DOTS, (160, 120, 60), 0.6 * ks["thar"])

def shot2(t, dur):
    cv = BASE.copy()
    ks = {"him": P(t, 0.8, 2.8), "dec": P(t, 10.0, 11.0), "ghat": P(t, 11.5, 13.8), "thar": P(t, 15.5, 16.5)}
    physical(cv, t, ks)
    label_box(cv, "HIMALAYA", F_LBL, *FL.P(84, 33.5), P(t, 2.0, 2.8))
    for name, lo, la, ts in (("Arabian Sea", 64, 16, 5.5), ("Bay of Bengal", 88.5, 15, 7.0), ("Indian Ocean", 79, 6.5, 8.5)):
        comp(cv, txt(name, font(38, "serif_i"), FL.P(lo, la)), (40, 80, 120), P(t, ts, ts + 0.8))
    if 4.5 < t < 10:
        comp_a(cv, OCEANM * 0.18 * P(t, 4.5, 5.5) * (1 - P(t, 9, 10)), 0, 0, SEA_BLUE)
    label_box(cv, "Deccan Plateau", F_LBL_S, *FL.P(78.5, 18), P(t, 10.4, 11.2))
    comp(cv, txt("Western Ghats", F_IT, FL.P(71.2, 13.5)), (110, 80, 50), P(t, 12.6, 13.4))
    comp(cv, txt("Eastern Ghats", F_IT, FL.P(84.5, 13.0)), (110, 80, 50), P(t, 13.4, 14.2))
    label_box(cv, "Thar Desert", F_LBL_S, *FL.P(67.0, 28.0), P(t, 16.0, 16.8), fg=(140, 90, 30))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S3: monsoon + rivers
RIV = [
    ("Indus", [(31.1, 81.3), (32.5, 79.5), (34.15, 77.58), (35.5, 75.0), (34.6, 73.2), (33.9, 72.2), (30.4, 71.0), (27.7, 68.9), (24.7, 67.9), (24.0, 67.4)], (66.0, 30.0)),
    ("Ganga", [(30.99, 78.94), (29.95, 78.16), (28.0, 79.6), (26.45, 80.33), (25.43, 81.85), (25.32, 83.0), (25.6, 85.1), (25.25, 87.0), (24.8, 87.9), (23.8, 89.4), (22.6, 90.5)], (83.5, 24.2)),
    ("Godavari", [(19.93, 73.53), (19.0, 75.5), (18.9, 78.0), (18.0, 80.5), (17.0, 81.8), (16.6, 82.3)], (78.5, 20.0)),
    ("Krishna", [(17.92, 73.66), (16.7, 74.6), (16.4, 76.5), (16.2, 78.2), (16.5, 80.0), (15.8, 81.0)], (77.5, 15.3)),
    ("Kaveri", [(12.4, 75.5), (12.4, 76.6), (12.0, 77.8), (11.1, 78.2), (10.9, 79.1), (11.1, 79.8)], (77.0, 10.3)),
]
def shot3(t, dur):
    cv = BASE.copy()
    physical(cv, t, {"him": 1, "dec": 1, "ghat": 1, "thar": 1})
    mk_ = P(t, 0.5, 3.5)
    if mk_ > 0:
        for a, b, c in [((58, 8), (66, 14), (74, 22)), ((86, 8), (90, 16), (88, 24))]:
            pts = bez(FL.P(*a), FL.P(*b), FL.P(*c), 30)
            comp(cv, mk(lambda d: arrowhead(d, ppoly(d, pts, mk_, 24), 54)), SEA_BLUE, 0.7 * (1 - P(t, 5, 6.5)))
        label_box(cv, "monsoon winds", F_IT, *FL.P(60, 6), P(t, 1.2, 2.0) * (1 - P(t, 5, 6.5)), fg=(40, 80, 120))
    for i, (name, pts, lp) in enumerate(RIV):
        ts = 4.0 + i * 1.4
        pr = P(t, ts, ts + 1.6)
        if pr > 0:
            comp(cv, mk(lambda d: ppoly(d, [FL.P(lo, la) for la, lo in pts], pr, 6)), RIVER, 0.95)
            comp(cv, txt(name, font(30, "serif_i"), FL.P(*lp)), RIVER, P(t, ts + 0.8, ts + 1.4))
    g = P(t, 11.0, 14.0)
    if g > 0: comp_a(cv, LANDM * 0.22 * g, 0, 0, (90, 140, 60))
    return cv, lerp(1.0, 1.04, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S4: Vishnu Purana verse
V1 = "उत्तरं यत्समुद्रस्य हिमाद्रेश्चैव दक्षिणम् ।"
V2 = "वर्षं तद् भारतं नाम भारती यत्र संततिः ॥"
E1 = "The land that lies north of the ocean,"
E2 = "and south of the snowy mountains,"
E3 = "is called Bharat; its people are the descendants of Bharata."
def shot4(t, dur):
    cv = BASE.copy()
    physical(cv, t, {"him": 1, "dec": 1, "ghat": 1, "thar": 1})
    comp_a(cv, OCEANM * 0.35 * P(t, 8.5, 9.5) * (0.8 + 0.2 * math.sin(t * 3)), 0, 0, SEA_BLUE)
    comp(cv, PEAKS, (250, 250, 250), P(t, 10.5, 11.5) * (0.8 + 0.2 * math.sin(t * 3)))
    k = P(t, 0.8, 1.8)
    box = (330, 600, 1590, 1030)
    card(cv, box, k)
    comp(cv, txt(V1, font(46, "hi_b"), (960, 660)), RED, 1, (P(t, 1.5, 3.5), "lr"))
    comp(cv, txt(V2, font(46, "hi_b"), (960, 730)), RED, 1, (P(t, 3.0, 5.0), "lr"))
    comp(cv, txt("Vishnu Purana 2.3.1", font(26, "serif_i"), (1560, 1005), "rm"), INK, 0.7 * P(t, 4.5, 5.5))
    comp(cv, txt(E1, font(34, "serif_i"), (960, 820)), INK, 1, (P(t, 8.4, 9.6), "lr"))
    comp(cv, txt(E2, font(34, "serif_i"), (960, 870)), INK, 1, (P(t, 10.4, 11.6), "lr"))
    comp(cv, txt(E3, font(34, "serif_i"), (960, 930)), INK, 1, (P(t, 12.2, 14.0), "lr"))
    return cv, 1.0, 960, 540, 0, 0

# ================================================================ S5: Bharat is born
def shot5(t, dur):
    cv = BASE.copy()
    physical(cv, t, {"him": 1, "dec": 1, "ghat": 1, "thar": 1})
    comp_a(cv, LANDM * 0.25 * P(t, 0.5, 3.0) * (0.85 + 0.15 * math.sin(t * 2.5)), 0, 0, (230, 150, 60))
    cv *= 1 - 0.35 * P(t, 5.0, 7.0)
    card(cv, (470, 360, 1450, 650), P(t, 5.0, 5.8))
    comp(cv, txt("B H A R A T", font(150), (960, 470)), (120, 30, 20), 1, (P(t, 5.5, 7.5), "lr"))
    comp(cv, txt("This is how Bharat was born.", font(40, "serif_i"), (960, 590)), INK, 1, (P(t, 6.8, 8.0), "lr"))
    card(cv, (520, 900, 1400, 1035), P(t, 8.3, 9.0))
    comp(cv, txt("THE STORY OF BHARAT  ·  Episode 1  ·  Part 4", font(36), (960, 940)), INK, P(t, 8.5, 9.5))
    comp(cv, txt("Next: Episode 2  ·  The First Indians", font(32, "serif_i"), (960, 995)), RED, P(t, 9.3, 10.3))
    fo = P(t, dur - 1.2, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 520, 0, 0

FILM = Film([shot0, shot1, shot2, shot3, shot4, shot5], DUR, last_tail=4.5)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts
    m.pad([0, 2, S[1], S[2], S[4], S[5] + 5, FILM.total], [0, 0.045, 0.06, 0.05, 0.055, 0.085, 0])
    m.tanpura(0.3, FILM.total, 0.04)
    for i in range(len(NODES)): m.add(m.chime(440 + i * 66, 1.6), S[0] + 0.6 + i * 0.6, 0.07)
    m.add(m.boom(5, 3.0), S[1] + 12.3, 0.3); m.add(m.boom(6, 3.5), S[1] + 14.7, 0.45)
    m.add(m.chime(550, 3), S[4] + 1.5, 0.12); m.add(m.chime(660, 3), S[4] + 12.2, 0.12)
    m.add(m.boom(99, 5.0), S[5] + 5.5, 0.4)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview4.png")); sys.exit()
    music(os.path.join(out, "music4.wav"))
    FILM.write_video(os.path.join(out, "video4.mp4"))
    final = os.path.join(out, "EP01_Part4_The_Birth_of_Bharat.mp4")
    FILM.mux(os.path.join(out, "video4.mp4"), os.path.join(out, "music4.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
