"""भारत की कहानी - Ep2 Part4: आपके DNA की कहानी (AASI -> Mehrgarh -> Rakhigarhi -> Sindhu-Saraswati tease)."""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card
from fx import punch, flash, dna, human
from plate import Plate

AUD = os.path.join(HERE, "part4_audio_aman")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part4_lines.json"), encoding="utf-8"))
HB = lambda s: font(s, "hi_b"); HR = lambda s: font(s, "hi")
LEAD = [0.3] + [0.6] * (len(DUR) - 1)
SD = [round(a + l + 0.7, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")

RAKHI = (29.29, 76.11); MEHR = (29.39, 67.62); BHIM = (22.94, 77.61); ANDAMAN = (11.7, 92.7)
HARAPPA = (30.63, 72.86); MOHENJO = (27.33, 68.14); DHOLA = (23.89, 70.21); ZAGROS = (33.5, 48.0)
INDUS = [[31.5, 80.5], [32.5, 79.2], [34.15, 77.58], [35.3, 75.6], [34.6, 73.6], [33.9, 72.2], [32.95, 71.55],
         [30.5, 70.9], [28.4, 69.7], [27.7, 68.86], [25.39, 68.37], [24.0, 67.4]]
GHAGGAR = [[30.8, 77.1], [30.0, 75.9], [29.5, 75.0], [29.2, 74.0], [28.9, 72.9], [28.3, 71.6], [27.6, 70.6]]
RIVERS = [
    {"path": [[30.99, 78.94], [29.95, 78.16], [28.0, 79.6], [26.45, 80.33], [25.43, 81.85], [25.32, 83.0], [25.6, 85.1], [25.25, 87.0], [24.8, 87.9], [23.8, 89.4], [22.6, 90.5]]},
    {"path": [[22.67, 81.75], [23.15, 80.0], [22.75, 77.7], [22.2, 76.0], [21.9, 74.0], [21.7, 73.0], [21.6, 72.6]]},
    {"path": INDUS},
    {"path": GHAGGAR, "color": "#9fd6ff"},
]
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420", "rivers": RIVERS}
AASI_C = "#ffb050"; IRAN_C = "#7fd0ff"

def G(i, cfg, name):  # globe plate
    return Plate(dict({"fps": 24, "duration": SD[i], "clouds": 0.5}, **cfg), os.path.join(PL, name))
def T(i, cfg, name):  # terrain plate
    return Plate(dict(TER, duration=SD[i], **cfg), os.path.join(PL, name))

d = SD
P0 = G(0, {"camera": [{"t": 0, "lat": 18, "lon": 70, "dist": 4.4}, {"t": d[0], "lat": 21, "lon": 79, "dist": 3.4}],
           "labels": [{"id": "n", "lat": 30, "lon": 77}, {"id": "s", "lat": 11, "lon": 78}]}, "p4_hook")
P1 = T(1, {"camera": [{"t": 0, "lon": 77, "lat": 26.5, "dist": 1.1, "tilt": 40, "head": 0}, {"t": d[1], "lon": 76.2, "lat": 28.4, "dist": 0.55, "tilt": 52, "head": -12}],
           "markers": [{"lat": RAKHI[0], "lon": RAKHI[1], "t0": 0.6, "size": 0.035, "beam": 0.08, "color": "#ffcc66"}],
           "labels": [{"id": "rk", "lat": RAKHI[0], "lon": RAKHI[1]}]}, "p4_rakhi_tease")
P2 = G(2, {"camera": [{"t": 0, "lat": 8, "lon": 40, "dist": 4.3}, {"t": d[2], "lat": 15, "lon": 66, "dist": 3.6}],
           "arcs": [{"path": [[8, 38], [12.6, 43.3], [15.5, 50], [21, 58.8], [24.6, 67.5], [21, 72.6], [16, 77]], "t0": 0.4, "t1": d[2] - 0.8, "height": 0.02, "color": AASI_C}],
           "markers": [{"lat": 16, "lon": 77, "t0": d[2] - 0.9, "size": 0.09, "color": AASI_C}],
           "labels": [{"id": "af", "lat": 8, "lon": 36}, {"id": "in", "lat": 21, "lon": 78}]}, "p4_out_africa")
P3 = G(3, {"camera": [{"t": 0, "lat": 18, "lon": 79, "dist": 3.0}, {"t": d[3], "lat": 16, "lon": 79, "dist": 2.6}],
           "ash": [{"lat": 18, "lon": 79, "t0": 0.2, "t1": d[3] * 0.8, "r0": 1, "r1": 13, "alpha": 0.45}],
           "labels": [{"id": "in", "lat": 20, "lon": 78}]}, "p4_aasi")
P4 = G(4, {"camera": [{"t": 0, "lat": 16, "lon": 84, "dist": 2.8}, {"t": d[4], "lat": 12, "lon": 91, "dist": 2.05}],
           "markers": [{"lat": ANDAMAN[0], "lon": ANDAMAN[1], "t0": 0.6, "size": 0.06, "color": AASI_C}],
           "labels": [{"id": "an", "lat": ANDAMAN[0], "lon": ANDAMAN[1]}]}, "p4_andaman")
P5 = T(5, {"camera": [{"t": 0, "lon": 77.3, "lat": 21.3, "dist": 0.85, "tilt": 46, "head": 10}, {"t": d[5], "lon": 77.7, "lat": 22.4, "dist": 0.6, "tilt": 50, "head": -8}],
           "markers": [{"lat": BHIM[0], "lon": BHIM[1], "t0": 0.4, "size": 0.035, "beam": 0.07, "color": "#ffcc66"}],
           "labels": [{"id": "bh", "lat": BHIM[0], "lon": BHIM[1]}]}, "p4_hunters")
P6 = T(6, {"camera": [{"t": 0, "lon": 72, "lat": 24, "dist": 1.5, "tilt": 38, "head": -20}, {"t": d[6], "lon": 68.2, "lat": 27.2, "dist": 0.75, "tilt": 50, "head": -5}],
           "markers": [{"lat": MEHR[0], "lon": MEHR[1], "t0": d[6] * 0.45, "size": 0.04, "beam": 0.09, "color": "#9be070"}],
           "labels": [{"id": "mg", "lat": MEHR[0], "lon": MEHR[1]}, {"id": "bal", "lat": 28.0, "lon": 65.5}]}, "p4_bolan")
P7 = T(7, {"camera": [{"t": 0, "lon": 67.9, "lat": 27.9, "dist": 0.55, "tilt": 52, "head": 15}, {"t": d[7], "lon": 67.7, "lat": 28.3, "dist": 0.42, "tilt": 55, "head": -10}],
           "markers": [{"lat": MEHR[0], "lon": MEHR[1], "t0": 0.0, "size": 0.03, "beam": 0.06, "color": "#9be070"}],
           "labels": [{"id": "mg", "lat": MEHR[0], "lon": MEHR[1]}]}, "p4_mehrgarh")
P8 = G(8, {"camera": [{"t": 0, "lat": 26, "lon": 66, "dist": 2.4}, {"t": d[8], "lat": 24, "lon": 72, "dist": 3.0}],
           "markers": [{"lat": MEHR[0], "lon": MEHR[1], "t0": 0.2, "size": 0.08, "color": "#9be070"}],
           "labels": [{"id": "mg", "lat": MEHR[0], "lon": MEHR[1]}]}, "p4_sasia")
P10 = T(10, {"camera": [{"t": 0, "lon": 77.5, "lat": 27.0, "dist": 0.9, "tilt": 44, "head": 12}, {"t": d[10], "lon": 76.3, "lat": 28.6, "dist": 0.5, "tilt": 52, "head": -6}],
             "markers": [{"lat": RAKHI[0], "lon": RAKHI[1], "t0": 0.3, "size": 0.035, "beam": 0.08, "color": "#ffcc66"}],
             "labels": [{"id": "rk", "lat": RAKHI[0], "lon": RAKHI[1]}]}, "p4_rakhi")
P11 = G(11, {"camera": [{"t": 0, "lat": 24, "lon": 62, "dist": 3.2}, {"t": d[11], "lat": 25, "lon": 70, "dist": 2.9}],
             "arcs": [{"path": [[ZAGROS[0], ZAGROS[1]], [31, 56], [29.5, 63], [29.3, 72]], "t0": 0.5, "t1": d[11] * 0.45, "height": 0.02, "color": IRAN_C},
                      {"path": [[12, 78], [18, 77], [24, 76], [29.3, 75]], "t0": d[11] * 0.45, "t1": d[11] * 0.8, "height": 0.02, "color": AASI_C}],
             "markers": [{"lat": RAKHI[0], "lon": RAKHI[1], "t0": d[11] * 0.8, "size": 0.08, "color": "#ffffff"}],
             "labels": [{"id": "ir", "lat": ZAGROS[0], "lon": ZAGROS[1]}, {"id": "sd", "lat": 13, "lon": 78}, {"id": "rk", "lat": RAKHI[0], "lon": RAKHI[1]}]}, "p4_mix")
P12 = G(12, {"camera": [{"t": 0, "lat": 20, "lon": 78, "dist": 2.8}, {"t": d[12], "lat": 21, "lon": 80, "dist": 4.0}],
             "labels": [{"id": "in", "lat": 22, "lon": 79}]}, "p4_us")
P13 = T(13, {"rivers": [dict(r, width=0.0028) if r["path"] in (INDUS, GHAGGAR) else r for r in RIVERS],
             "camera": [{"t": 0, "lon": 72, "lat": 22.5, "dist": 1.3, "tilt": 42, "head": -15}, {"t": d[13] * 0.5, "lon": 71.5, "lat": 27.6, "dist": 1.85, "tilt": 34, "head": 0}, {"t": d[13], "lon": 71.5, "lat": 28.0, "dist": 1.95, "tilt": 32, "head": 0}],
             "markers": [{"lat": a[0], "lon": a[1], "t0": 1.0 + i * 0.6, "size": 0.035, "beam": 0.07, "color": "#ffcc66"}
                         for i, a in enumerate([MOHENJO, HARAPPA, RAKHI, DHOLA])],
             "labels": [{"id": k, "lat": a[0], "lon": a[1]} for k, a in [("mo", MOHENJO), ("ha", HARAPPA), ("rk", RAKHI), ("dh", DHOLA)]]}, "p4_end")

def lbl(cv, pl, t, lid, text, k, dy=-60, fg=INK, size=38):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, HB(size), p[0], p[1] + dy, k, fg=fg)

def helix(cv, t, x, k, col=(230, 140, 60), h=760):
    if k > 0: comp(cv, mk(lambda dd: dna(dd, x, 540, h, 90, t * 2.2)), col, k)

# ---------------------------------------------------------------- shots
def shot0(t, dur):
    cv = P0.frame(t)
    helix(cv, t, 1660, 0.85 * P(t, 0, 0.6))
    lbl(cv, P0, t, "n", "उत्तर", P(t, 0.8, 1.3))
    lbl(cv, P0, t, "s", "दक्षिण", P(t, 1.4, 1.9))
    punch(cv, "आपका DNA", (720, 150), t, 0.3, 110, PALE)
    punch(cv, "एक ही पुरानी कहानी", (720, 950), t, dur * 0.6, 80, (255, 180, 90))
    return cv, 1.0, 960, 540, 0, 0

def shot1(t, dur):
    cv = P1.frame(t)
    flash(cv, t, 0.25, 0.3)
    lbl(cv, P1, t, "rk", "राखीगढ़ी, हरियाणा", P(t, 0.9, 1.5), fg=RED, dy=-110)
    punch(cv, "~4,500 साल पुराना कंकाल", (960, 140), t, 0.5, 78, (255, 190, 100))
    return cv, 1.0, 960, 540, 0, 0

def shot2(t, dur):
    cv = P2.frame(t)
    lbl(cv, P2, t, "af", "अफ़्रीका", P(t, 0.3, 0.9))
    lbl(cv, P2, t, "in", "भारत", P(t, dur - 1.2, dur - 0.6), fg=RED, size=44)
    punch(cv, "~60,000–50,000 साल पहले", (960, 120), t, 0.5, 66, PALE)
    comp(cv, mk(lambda dd: human(dd, 260 + 40 * t, 980, 1.6, ph=t * 3.5)), (220, 190, 150), P(t, 0.3, 0.9))
    return cv, 1.0, 960, 540, 0, 0

def shot3(t, dur):
    cv = P3.frame(t)
    k = P(t, 0.4, 1.0)
    if k > 0:
        card(cv, (360, 780, 1560, 990), k)
        comp(cv, txt("प्राचीन दक्षिण भारतीय पूर्वज", HB(56), (960, 850)), RED, k)
        comp(cv, txt("Ancient Ancestral South Indians (AASI)", font(34, "serif_i"), (960, 935)), INK, k)
    return cv, 1.0, 960, 540, 0, 0

def shot4(t, dur):
    cv = P4.frame(t)
    lbl(cv, P4, t, "an", "अंडमान द्वीप", P(t, 0.9, 1.5), fg=RED, dy=-80)
    punch(cv, "सबसे करीबी रिश्तेदार", (960, 130), t, 0.4, 76, (255, 190, 100))
    return cv, 1.0, 960, 540, 0, 0

def shot5(t, dur):
    cv = P5.frame(t)
    lbl(cv, P5, t, "bh", "भीमबेटका", P(t, 0.6, 1.2), fg=RED, dy=-100)
    for i, x in enumerate((230, 420, 600)):
        comp(cv, mk(lambda dd, i=i, x=x: human(dd, x + 30 * t, 1000, 1.5, ph=t * 3 + i)), (24, 18, 12), P(t, 0.3 + i * 0.3, 0.9 + i * 0.3))
    punch(cv, "शिकारी · कलाकार", (1300, 140), t, 0.8, 80, PALE)
    punch(cv, "हज़ारों साल तक…", (1300, 250), t, 1.8, 56, (255, 190, 100))
    return cv, 1.0, 960, 540, 0, 0

def shot6(t, dur):
    cv = P6.frame(t)
    punch(cv, "~9,000 साल पहले", (960, 120), t, 0.4, 84, PALE)
    lbl(cv, P6, t, "bal", "बलूचिस्तान", P(t, 1.2, 1.8))
    lbl(cv, P6, t, "mg", "बोलन दर्रा · मेहरगढ़", P(t, dur * 0.5, dur * 0.5 + 0.6), fg=RED, dy=-110)
    punch(cv, "कुछ बदल गया", (960, 960), t, dur * 0.72, 70, (255, 180, 90))
    return cv, 1.0, 960, 540, 0, 0

def wheat(dd, x, y, s):
    dd.line([(x, y), (x, y - 160 * s)], fill=255, width=int(5 * s))
    for j in range(6):
        yy = y - 70 * s - j * 16 * s
        dd.ellipse([x - 16 * s, yy - 8 * s, x - 2 * s, yy + 8 * s], fill=255); dd.ellipse([x + 2 * s, yy - 8 * s, x + 16 * s, yy + 8 * s], fill=255)
def goat(dd, x, y, s):
    dd.ellipse([x - 60 * s, y - 70 * s, x + 50 * s, y - 20 * s], fill=255)
    for lx in (-45, -25, 20, 38): dd.line([(x + lx * s, y - 30 * s), (x + lx * s, y + 10 * s)], fill=255, width=int(8 * s))
    dd.polygon([(x + 40 * s, y - 60 * s), (x + 85 * s, y - 95 * s), (x + 95 * s, y - 75 * s), (x + 55 * s, y - 40 * s)], fill=255)
    dd.line([(x + 82 * s, y - 92 * s), (x + 65 * s, y - 125 * s)], fill=255, width=int(6 * s))
def shot7(t, dur):
    cv = P7.frame(t)
    lbl(cv, P7, t, "mg", "मेहरगढ़", P(t, 0.3, 0.9), fg=RED, dy=-100)
    items = [("गेहूँ", lambda dd, x: wheat(dd, x, 330, 1.2)), ("जौ", lambda dd, x: wheat(dd, x, 330, 1.0)),
             ("बकरियाँ", lambda dd, x: goat(dd, x - 10, 320, 1.2)), ("मवेशी", lambda dd, x: goat(dd, x - 10, 320, 1.4))]
    k = P(t, 0.6, 1.2)
    if k > 0: card(cv, (1060, 110, 1860, 480), k)
    for i, (name, fn) in enumerate(items):
        kk = P(t, 0.8 + i * dur * 0.15, 1.3 + i * dur * 0.15) * k
        x = 1160 + i * 200
        comp(cv, mk(lambda dd, fn=fn, x=x: fn(dd, x)), (120, 84, 40), kk)
        comp(cv, txt(name, HB(36), (x, 420)), INK, kk)
    return cv, 1.0, 960, 540, 0, 0

def shot8(t, dur):
    cv = P8.frame(t)
    lbl(cv, P8, t, "mg", "मेहरगढ़", P(t, 0.3, 0.9), fg=RED)
    punch(cv, "सबसे पुराने खेती वाले गाँवों में से एक", (960, 130), t, 0.5, 64, PALE)
    k = P(t, 1.5, 2.1)
    if k > 0:
        card(cv, (60, 880, 700, 990), k)
        comp(cv, txt("मिट्टी की ईंटों के घर · लगभग 7000 ई.पू.", HB(32), (380, 935)), INK, k)
    return cv, 1.0, 960, 540, 0, 0

def tooth(dd, cx, cy, s):
    dd.rounded_rectangle([cx - 110 * s, cy - 150 * s, cx + 110 * s, cy + 10 * s], radius=int(70 * s), fill=255)
    dd.polygon([(cx - 100 * s, cy), (cx - 70 * s, cy + 210 * s), (cx - 30 * s, cy + 210 * s), (cx - 10 * s, cy + 40 * s),
                (cx + 10 * s, cy + 40 * s), (cx + 30 * s, cy + 210 * s), (cx + 70 * s, cy + 210 * s), (cx + 100 * s, cy)], fill=255)
def shot9(t, dur):
    cv = SPACE.copy()
    k = P(t, 0.2, 0.8)
    comp(cv, mk(lambda dd: tooth(dd, 700, 520, 1.6)), (236, 226, 204), k)
    # bow drill comes down, hole appears
    dk = P(t, dur * 0.3, dur * 0.5)
    if dk > 0:
        y = lerp(80, 290, dk)
        comp(cv, mk(lambda dd: dd.line([(700, y - 260), (700, y)], fill=255, width=10)), (150, 110, 70), k)
        comp(cv, mk(lambda dd: dd.line([(560, y - 200), (840, y - 200)], fill=255, width=6)), (150, 110, 70), k * (1 - P(t, dur * 0.6, dur * 0.7)))
    hk = P(t, dur * 0.5, dur * 0.55)
    if hk > 0: comp(cv, mk(lambda dd: dd.ellipse([682, 282, 718, 318], fill=255)), (40, 26, 16), hk)
    punch(cv, "बारीक छेद", (1400, 360), t, dur * 0.45, 90, (255, 190, 100))
    punch(cv, "दाँतों का इलाज!", (1400, 500), t, dur * 0.7, 90, PALE)
    k2 = P(t, dur * 0.7, dur * 0.7 + 0.6)
    if k2 > 0: comp(cv, txt("मेहरगढ़ · Coppa et al., 2006 · Nature", font(30, "serif_i"), (1400, 620)), (200, 190, 170), k2)
    return cv, 1.0 + 0.04 * t / dur, 700, 520, 0, 0

def shot10(t, dur):
    cv = P10.frame(t)
    lbl(cv, P10, t, "rk", "राखीगढ़ी, हरियाणा", P(t, 0.5, 1.1), fg=RED, dy=-110)
    helix(cv, t, 1640, 0.85 * P(t, dur * 0.45, dur * 0.45 + 0.6), col=(255, 210, 120))
    punch(cv, "एक महिला का DNA पढ़ा गया", (800, 140), t, dur * 0.4, 70, PALE)
    return cv, 1.0, 960, 540, 0, 0

def shot11(t, dur):
    cv = P11.frame(t)
    lbl(cv, P11, t, "ir", "ईरान की तरफ़ के प्राचीन लोग", P(t, 0.6, 1.2), fg=(30, 90, 140))
    lbl(cv, P11, t, "sd", "प्राचीन दक्षिण भारतीय", P(t, dur * 0.45, dur * 0.45 + 0.6), fg=(170, 90, 20), dy=60)
    lbl(cv, P11, t, "rk", "राखीगढ़ी", P(t, dur * 0.8, dur * 0.8 + 0.5), fg=RED)
    punch(cv, "दो धाराएँ", (960, 110), t, 0.3, 90, PALE)
    k = P(t, dur * 0.82, dur * 0.82 + 0.5)
    if k > 0: comp(cv, txt("Shinde et al., 2019 · Cell  |  Narasimhan et al., 2019 · Science", font(28, "serif_i"), (960, 1030)), PALE, 0.85 * k)
    return cv, 1.0, 960, 540, 0, 0

def shot12(t, dur):
    cv = P12.frame(t)
    helix(cv, t, 300, 0.9 * P(t, 0.2, 0.8), col=(255, 176, 80))
    helix(cv, t + 0.7, 1620, 0.9 * P(t, 0.5, 1.1), col=(127, 208, 255))
    lbl(cv, P12, t, "in", "भारत", P(t, 0.8, 1.3))
    punch(cv, "अलग-अलग अनुपात में", (960, 140), t, dur * 0.25, 64, PALE)
    punch(cv, "हम सब, एक ही कहानी", (960, 950), t, dur * 0.6, 92, (255, 180, 90))
    return cv, 1.0, 960, 540, 0, 0

def shot13(t, dur):
    cv = P13.frame(t)
    for i, (lid, name) in enumerate([("mo", "मोहनजोदड़ो"), ("ha", "हड़प्पा"), ("rk", "राखीगढ़ी"), ("dh", "धोलावीरा")]):
        lbl(cv, P13, t, lid, name, P(t, 1.2 + i * 0.6, 1.7 + i * 0.6), fg=RED, size=32, dy=-90)
    punch(cv, "सिंधु-सरस्वती सभ्यता", (960, 120), t, 0.6, 90, PALE)
    k = P(t, dur - 4.2, dur - 3.5)
    card(cv, (560, 760, 1360, 910), k)
    comp(cv, txt("भारत की कहानी · एपिसोड 2 · भाग 4", HB(36), (960, 805)), INK, k)
    comp(cv, txt("अगला एपिसोड: सिंधु-सरस्वती सभ्यता", HR(32), (960, 865)), RED, k)
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, 1.0, 960, 540, 0, 0

SHOTS = [shot0, shot1, shot2, shot3, shot4, shot5, shot6, shot7, shot8, shot9, shot10, shot11, shot12, shot13]
FILM = Film(SHOTS, DUR, first_lead=0.3)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts; T_ = FILM.total
    BG = os.path.join(HERE, "..", "bgMusic")
    IND = os.path.join(BG, "stereo_color-indian-cinematic-484488.mp3")
    AME = os.path.join(BG, "luminewave-american-history-banjo-and-indian-throat-version-621137.mp3")
    a0 = S[2] - 1.0; a1 = min(S[9], a0 + 70.0)
    m.track(IND, 0, a0 + 2.0, src=40, fin=0.3, fout=2.5, gain=0.9)
    m.track(AME, a0, a1 + 2.0, src=20, fin=2.0, fout=2.0, gain=0.8)
    m.track(IND, a1, T_, src=max(0.0, 97.5 - (T_ - a1)), fin=1.5, fout=2.0, gain=0.9)
    m.add(m.boom(11, 3.0), S[1] + 0.25, 0.6)
    m.add(m.chime(660, 2), S[9] + FILM.durs[9] * 0.5, 0.14)
    m.add(m.boom(13, 3.0), S[10] + 0.3, 0.45)
    m.add(m.chime(550, 2), S[12] + FILM.durs[12] * 0.6, 0.12)
    m.add(m.boom(99, 4.0), S[13] + 0.6, 0.35)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(x, 1) for x in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview4.png")); sys.exit()
    music(os.path.join(out, "music4.wav"))
    FILM.write_video(os.path.join(out, "video4.mp4"))
    final = os.path.join(out, "EP02_Part4_Aapke_DNA_Ki_Kahani.mp4")
    FILM.mux(os.path.join(out, "video4.mp4"), os.path.join(out, "music4.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
