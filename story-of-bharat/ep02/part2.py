"""भारत की कहानी - Ep2 Part2: अफ़्रीका से भारत तक का सफ़र (3D globe + 3D terrain)."""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card
from fx import punch, flash, human
from plate import Plate

AUD = os.path.join(HERE, "part2_audio_aman")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part2_lines.json"), encoding="utf-8"))
HB = lambda s: font(s, "hi_b"); HR = lambda s: font(s, "hi")
LEAD = [0.3] + [0.6] * (len(DUR) - 1)
SD = [round(a + l + 0.7, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
TOBA = (2.68, 98.88); JWALA = (15.32, 78.13); BHIM = (22.94, 77.61)
RIVERS = [
    {"path": [[30.99, 78.94], [29.95, 78.16], [28.0, 79.6], [26.45, 80.33], [25.43, 81.85], [25.32, 83.0], [25.6, 85.1], [25.25, 87.0], [24.8, 87.9], [23.8, 89.4], [22.6, 90.5]]},
    {"path": [[22.67, 81.75], [23.15, 80.0], [22.75, 77.7], [22.2, 76.0], [21.9, 74.0], [21.7, 73.0], [21.6, 72.6]]},
    {"path": [[19.93, 73.53], [19.0, 75.5], [18.9, 78.0], [18.0, 80.5], [17.0, 81.8], [16.6, 82.3]]},
    {"path": [[17.92, 73.66], [16.7, 74.6], [16.4, 76.5], [16.2, 78.2], [16.5, 80.0], [15.8, 81.0]]},
]
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420", "rivers": RIVERS}

d0 = SD[0]
P0 = Plate({"fps": 24, "duration": d0, "clouds": 0.6,
    "camera": [{"t": 0, "lat": 4, "lon": 92, "dist": 4.3}, {"t": d0, "lat": 14, "lon": 84, "dist": 3.5}],
    "markers": [{"lat": TOBA[0], "lon": TOBA[1], "t0": 0.35, "size": 0.2, "color": "#ffb070"}],
    "ash": [{"lat": TOBA[0], "lon": TOBA[1], "t0": 0.4, "t1": d0 * 0.6, "r0": 1, "r1": 28, "alpha": 0.97},
            {"lat": 20, "lon": 80, "t0": d0 * 0.4, "t1": d0 * 0.9, "r0": 2, "r1": 17, "alpha": 0.9}],
    "labels": [{"id": "toba", "lat": TOBA[0], "lon": TOBA[1]}, {"id": "in", "lat": 22, "lon": 78}]}, os.path.join(PL, "p2_hook"))
d1 = SD[1]
P1 = Plate({"fps": 24, "duration": d1, "clouds": 0.55,
    "camera": [{"t": 0, "lat": 6, "lon": 12, "dist": 4.5, "shift": 330}, {"t": d1, "lat": 8, "lon": 24, "dist": 4.0, "shift": 330}],
    "markers": [{"lat": 31.85, "lon": -8.87, "t0": 2.0, "size": 0.09}, {"lat": 5, "lon": 37, "t0": 3.2, "size": 0.09}],
    "labels": [{"id": "jebel", "lat": 31.85, "lon": -8.87}, {"id": "east", "lat": 5, "lon": 37}]}, os.path.join(PL, "p2_africa"))
d2 = SD[2]
P2 = Plate({"fps": 24, "duration": d2, "clouds": 0.45,
    "camera": [{"t": 0, "lat": 10, "lon": 40, "dist": 3.0}, {"t": d2, "lat": 13, "lon": 44, "dist": 2.35}],
    "arcs": [{"path": [[8.5, 39.5], [12.6, 43.3], [14.8, 45.2]], "t0": d2 * 0.4, "t1": d2 * 0.7, "height": 0.02}],
    "markers": [{"lat": 12.6, "lon": 43.35, "t0": d2 * 0.55, "size": 0.06}],
    "labels": [{"id": "red", "lat": 19.5, "lon": 38.5}, {"id": "bab", "lat": 12.6, "lon": 43.35}, {"id": "arab", "lat": 20, "lon": 47}]}, os.path.join(PL, "p2_bab"))
d3 = SD[3]
COAST = [[14.8, 45.2], [15.5, 50], [17, 54.5], [21, 58.8], [24.3, 61.5], [25.2, 64.5], [24.6, 67.5], [22.6, 70], [21, 72.6]]
P3 = Plate({"fps": 24, "duration": d3, "clouds": 0.45,
    "camera": [{"t": 0, "lat": 15, "lon": 50, "dist": 3.1}, {"t": d3, "lat": 19, "lon": 66, "dist": 2.9}],
    "arcs": [{"path": COAST, "t0": 0.3, "t1": d3 - 1.2, "height": 0.015}],
    "markers": [{"lat": 21, "lon": 72.6, "t0": d3 - 1.3, "size": 0.1}],
    "labels": [{"id": "in", "lat": 22, "lon": 76}]}, os.path.join(PL, "p2_coast"))
d4 = SD[4]
P4 = Plate(dict(TER, duration=d4,
    camera=[{"t": 0, "lon": 83, "lat": 14, "dist": 1.25, "tilt": 44, "head": 22}, {"t": d4, "lon": 80.5, "lat": 17.5, "dist": 1.4, "tilt": 38, "head": 10}],
    markers=[{"lat": TOBA[0], "lon": TOBA[1], "t0": 0.5, "color": "#ffb060", "size": 0.09, "beam": 0.3}],
    wash=[{"lat": 9, "lon": 92, "t0": 0.3, "t1": d4 * 0.45, "r0": 0.1, "r1": 0.55, "alpha": 0.9, "color": "#b4aea4"},
          {"lat": 18, "lon": 81, "t0": 1.0, "t1": d4 * 0.8, "r0": 0.05, "r1": 0.8, "alpha": 0.82, "color": "#b4aea4"}],
    labels=[{"id": "toba", "lat": TOBA[0], "lon": TOBA[1]}]), os.path.join(PL, "p2_toba"))
d5 = SD[5]
P5 = Plate(dict(TER, duration=d5, rivers=[dict(r, width=0.0009) for r in RIVERS],
    camera=[{"t": 0, "lon": 78.6, "lat": 14.6, "dist": 0.75, "tilt": 52, "head": 15}, {"t": d5, "lon": 78.2, "lat": 15.0, "dist": 0.5, "tilt": 48, "head": -10}],
    markers=[{"lat": JWALA[0], "lon": JWALA[1], "t0": 0.5, "size": 0.035, "beam": 0.07}],
    wash=[{"lat": 15.6, "lon": 78.3, "t0": 0, "t1": 0.1, "r0": 0.3, "r1": 0.3, "alpha": 0.22}],
    labels=[{"id": "jw", "lat": JWALA[0], "lon": JWALA[1]}]), os.path.join(PL, "p2_jwala"))
d6 = SD[6]
P6 = Plate(dict(TER, duration=d6, rivers=[dict(r, width=0.0015) for r in RIVERS],
    camera=[{"t": 0, "lon": 78, "lat": 20.5, "dist": 0.9, "tilt": 45, "head": 0}, {"t": d6, "lon": 79, "lat": 21, "dist": 1.6, "tilt": 32, "head": -12}],
    markers=[{"lat": BHIM[0], "lon": BHIM[1], "t0": d6 * 0.45, "color": "#ffcc66", "size": 0.05, "beam": 0.1}],
    labels=[{"id": "bh", "lat": BHIM[0], "lon": BHIM[1]}]), os.path.join(PL, "p2_end"))

def lbl(cv, pl, t, lid, text, k, dy=-60, fg=INK, size=38):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, HB(size), p[0], p[1] + dy, k, fg=fg)

def shot0(t, dur):
    cv = P0.frame(t)
    flash(cv, t, 0.35, 0.35)
    sh = 10 * (1 - P(t, 0.35, 1.2)) if t > 0.35 else 0
    punch(cv, "74,000 साल पहले", (960, 130), t, 0.7, 96, PALE)
    lbl(cv, P0, t, "toba", "टोबा, सुमात्रा", P(t, 1.5, 2.1), fg=RED)
    punch(cv, "सबसे बड़े धमाकों में से एक", (960, 240), t, 2.6, 60, (255, 180, 90))
    lbl(cv, P0, t, "in", "भारत", P(t, dur * 0.5, dur * 0.5 + 0.6))
    punch(cv, "क्या भारत में इंसान थे?", (960, 950), t, dur - 4.0, 80, (255, 120, 80))
    return cv, 1.0, 960, 540, sh * math.sin(t * 90), sh * math.cos(t * 70)

def shot1(t, dur):
    cv = P1.frame(t)
    lbl(cv, P1, t, "jebel", "मोरक्को", P(t, 2.2, 2.8))
    lbl(cv, P1, t, "east", "पूर्वी अफ़्रीका", P(t, 3.4, 4.0))
    comp(cv, mk(lambda d: human(d, 330, 980, 2.2, ph=t * 3.5)), (200, 176, 140), P(t, 0.3, 1.0))
    punch(cv, "होमो सेपियंस", (420, 250), t, 0.8, 84, (255, 180, 90))
    punch(cv, "~3 लाख साल पहले", (420, 345), t, 1.8, 54, PALE)
    return cv, 1.0, 960, 540, 0, 0

def shot2(t, dur):
    cv = P2.frame(t)
    lbl(cv, P2, t, "red", "लाल सागर", P(t, 0.6, 1.2), fg=(40, 80, 120))
    lbl(cv, P2, t, "arab", "अरब", P(t, 1.2, 1.8))
    lbl(cv, P2, t, "bab", "बाब-अल-मंदेब", P(t, dur * 0.55, dur * 0.55 + 0.6), fg=RED, dy=70)
    punch(cv, "~70,000–50,000 साल पहले", (960, 120), t, 0.4, 70, PALE)
    k = P(t, dur * 0.25, dur * 0.25 + 0.6)
    if k > 0:
        card(cv, (60, 820, 760, 990), k)
        comp(cv, txt("समुद्र का स्तर आज से काफ़ी नीचा", HB(38), (410, 875)), INK, k)
        comp(cv, txt("इसलिए रास्ता संकरा, पार करना आसान", HR(32), (410, 935)), RED, k)
    return cv, 1.0, 960, 540, 0, 0

def shot3(t, dur):
    cv = P3.frame(t)
    punch(cv, "समुद्र के किनारे-किनारे…", (960, 120), t, 0.5, 80, PALE)
    lbl(cv, P3, t, "in", "भारत!", P(t, dur - 1.4, dur - 0.8), fg=RED, size=46)
    return cv, 1.0, 960, 540, 0, 0

def shot4(t, dur):
    cv = P4.frame(t)
    sh = 0
    punch(cv, "टोबा की राख", (960, 240), t, 1.0, 60, (255, 180, 90))
    punch(cv, "आसमान राख से भर गया", (960, 120), t, dur * 0.35, 80, PALE)
    k = P(t, dur * 0.65, dur * 0.65 + 0.6)
    if k > 0:
        card(cv, (60, 860, 700, 990), k)
        comp(cv, txt("भारत के बड़े हिस्से पर राख की परत", HB(34), (380, 925)), INK, k)
    return cv, 1.0, 960, 540, sh * math.sin(t * 90), sh * math.cos(t * 70)

LAYERS = [("मिट्टी", (150, 112, 70)), ("औज़ार", None), ("टोबा की राख", (150, 146, 140)), ("औज़ार", None), ("पुरानी मिट्टी", (120, 88, 56))]
def axe(d, x, y, s):
    d.polygon([(x, y - 22 * s), (x + 10 * s, y - 8 * s), (x + 13 * s, y + 8 * s), (x, y + 22 * s), (x - 13 * s, y + 8 * s), (x - 10 * s, y - 8 * s)], fill=255)
def shot5(t, dur):
    cv = P5.frame(t)
    lbl(cv, P5, t, "jw", "ज्वालापुरम, आंध्र प्रदेश", P(t, 0.8, 1.4), fg=RED, dy=-110)
    k = P(t, 1.8, 2.5)
    if k > 0:
        x0, y0, w = 1240, 180, 600
        card(cv, (x0, y0, x0 + w, y0 + 720), k)
        comp(cv, txt("ज़मीन के अंदर", HB(40), (x0 + w / 2, y0 + 50)), INK, k)
        ys = [y0 + 100, y0 + 230, y0 + 330, y0 + 470, y0 + 570]; hs = [120, 90, 130, 90, 120]
        for i, ((name, col), yy, hh) in enumerate(zip(LAYERS, ys, hs)):
            if col:
                comp(cv, mk(lambda d, yy=yy, hh=hh: d.rectangle([x0 + 40, yy, x0 + 330, yy + hh], fill=255)), col, k)
                comp(cv, txt(name, HB(30), (x0 + 470, yy + hh / 2)), INK, k)
            else:
                ts = dur * (0.3 if i == 3 else 0.5)
                kk = P(t, ts, ts + 0.6)
                comp(cv, mk(lambda d, yy=yy, hh=hh: d.rectangle([x0 + 40, yy, x0 + 330, yy + hh], fill=255)), (170, 130, 86), k)
                for j in range(4): comp(cv, mk(lambda d, j=j, yy=yy, hh=hh: axe(d, x0 + 80 + j * 70, yy + hh / 2, 1.3)), (60, 40, 25), kk)
                comp(cv, txt(("नीचे भी " if i == 3 else "ऊपर भी ") + "औज़ार", HB(32), (x0 + 470, yy + hh / 2)), RED, kk)
        comp(cv, txt("Petraglia et al., 2007 · Science", font(22, "serif_i"), (x0 + w / 2, y0 + 700)), INK, 0.7 * k)
    punch(cv, "तबाही से पहले भी… और बाद में भी", (620, 130), t, dur * 0.72, 62, (255, 190, 100))
    return cv, 1.0, 960, 540, 0, 0

def shot6(t, dur):
    cv = P6.frame(t)
    punch(cv, "वो कौन थे?", (960, 140), t, 0.4, 110, PALE)
    punch(cv, "होमो सेपियंस… या कोई और?", (960, 260), t, 2.4, 64, (255, 180, 90), dur=dur * 0.45)
    lbl(cv, P6, t, "bh", "भीमबेटका की गुफ़ाएँ", P(t, dur * 0.5, dur * 0.5 + 0.6), fg=RED, dy=-100)
    k = P(t, dur - 4.2, dur - 3.5)
    card(cv, (560, 700, 1360, 850), k)
    comp(cv, txt("भारत की कहानी · एपिसोड 2 · भाग 2", HB(36), (960, 745)), INK, k)
    comp(cv, txt("अगला: भीमबेटका की गुफ़ाएँ", HR(32), (960, 805)), RED, k)
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, 1.0, 960, 540, 0, 0

FILM = Film([shot0, shot1, shot2, shot3, shot4, shot5, shot6], DUR, first_lead=0.3)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts; T = FILM.total
    BG = os.path.join(HERE, "..", "bgMusic")
    IND = os.path.join(BG, "stereo_color-indian-cinematic-484488.mp3")
    AME = os.path.join(BG, "luminewave-american-history-banjo-and-indian-throat-version-621137.mp3")
    a0 = S[1] - 1.5; a1 = min(S[4] + 0.5, a0 + 70.0)
    m.track(IND, 0, a0 + 2.0, src=20, fin=0.3, fout=2.5, gain=0.9)
    m.track(AME, a0, a1 + 2.0, src=0, fin=2.0, fout=2.0, gain=0.8)
    m.track(IND, a1, T, src=max(0.0, 97.5 - (T - a1)), fin=1.5, fout=2.0, gain=0.9)
    m.add(m.boom(5, 4.0), 0.35, 0.8); m.add(m.lpn(5.0, 160, 6) * np.linspace(1, 0, 5 * SR), 0.4, 0.4)
    m.add(m.boom(7, 4.0), S[4] + 0.6, 0.7); m.add(m.lpn(6.0, 140, 8) * np.linspace(1, 0, 6 * SR), S[4] + 0.7, 0.35)
    m.add(m.chime(660, 2), S[5] + FILM.durs[5] * 0.3, 0.12); m.add(m.chime(550, 2), S[5] + FILM.durs[5] * 0.5, 0.12)
    m.add(m.boom(99, 4.0), S[6] + 0.4, 0.35)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview2.png")); sys.exit()
    music(os.path.join(out, "music2.wav"))
    FILM.write_video(os.path.join(out, "video2.mp4"))
    final = os.path.join(out, "EP02_Part2_Africa_Se_Bharat.mp4")
    FILM.mux(os.path.join(out, "video2.mp4"), os.path.join(out, "music2.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
