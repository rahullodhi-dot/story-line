"""भारत की कहानी - Ep2 Part3: भीमबेटका की गुफ़ाएँ (13 short shots, rock-art + 3D terrain)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from kit import card
from fx import punch, flash, dna
from plate import Plate
from rock import make_rock, paint, torch, bison, deer, tiger, elephant, hunter, dancers, handprint, OCHRE, WHITE_P

AUD = os.path.join(HERE, "part3_audio_aman")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part3_lines.json"), encoding="utf-8"))
HB = lambda s: font(s, "hi_b"); HR = lambda s: font(s, "hi")
LEAD = [0.3] + [0.4] * (len(DUR) - 1)
TAIL = 0.45
SD = [round(a + l + TAIL, 2) for a, l in zip(DUR, LEAD)]; SD[-1] = round(SD[-1] + 2.5, 2)
PL = os.path.join(HERE, "plates")
BHIM = (22.94, 77.61); BHOPAL = (23.26, 77.41)
RIV = [{"path": [[22.67, 81.75], [23.15, 80.0], [22.75, 77.7], [22.2, 76.0], [21.9, 74.0], [21.7, 73.0], [21.6, 72.6]], "width": 0.0012}]
TER = {"page": "terrain.html", "dem": "india", "fps": 24, "exag": 18, "fog": 0.55, "bg": "#081420", "rivers": RIV}

P0 = Plate(dict(TER, duration=SD[0],
    camera=[{"t": 0, "lon": 78.6, "lat": 19.5, "dist": 1.5, "tilt": 38, "head": 0}, {"t": SD[0], "lon": 77.65, "lat": 22.55, "dist": 0.32, "tilt": 55, "head": 12}],
    markers=[{"lat": BHOPAL[0], "lon": BHOPAL[1], "t0": 1.0, "size": 0.03, "beam": 0.05, "color": "#ffd27a"},
             {"lat": BHIM[0], "lon": BHIM[1], "t0": 2.0, "size": 0.035, "beam": 0.07}],
    labels=[{"id": "bp", "lat": BHOPAL[0], "lon": BHOPAL[1]}, {"id": "bh", "lat": BHIM[0], "lon": BHIM[1]}]), os.path.join(PL, "p3_approach"))
P4 = Plate(dict(TER, duration=SD[4],
    camera=[{"t": 0, "lon": 77.6, "lat": 22.75, "dist": 0.42, "tilt": 52, "head": -20}, {"t": SD[4], "lon": 77.6, "lat": 22.8, "dist": 0.34, "tilt": 58, "head": 40}],
    markers=[{"lat": BHIM[0], "lon": BHIM[1], "t0": 0.2, "size": 0.03, "beam": 0.06}],
    labels=[{"id": "bh", "lat": BHIM[0], "lon": BHIM[1]}, {"id": "vin", "lat": 22.6, "lon": 78.6}]), os.path.join(PL, "p3_orbit"))
P11 = Plate(dict(TER, duration=SD[11],
    camera=[{"t": 0, "lon": 77.6, "lat": 22.6, "dist": 0.45, "tilt": 50, "head": 10}, {"t": SD[11], "lon": 79, "lat": 21, "dist": 1.6, "tilt": 30, "head": -5}],
    markers=[{"lat": BHIM[0], "lon": BHIM[1], "t0": 0.1, "size": 0.05, "beam": 0.1, "color": "#ffcc66"}],
    labels=[{"id": "bh", "lat": BHIM[0], "lon": BHIM[1]}]), os.path.join(PL, "p3_unesco"))

ROCK = make_rock(2400, 1400)
ART = [(bison, 700, 760, 1.25, OCHRE), (hunter, 1120, 800, 1.3, OCHRE), (hunter, 1235, 805, 1.2, OCHRE), (deer, 1480, 760, 1.1, OCHRE),
       (elephant, 1960, 640, 1.0, OCHRE), (tiger, 1720, 1080, 0.95, OCHRE), (handprint, 2150, 330, 1.3, OCHRE),
       (lambda d, x, y, s: dancers(d, x, y, 6, s, 0.5), 260, 1180, 0.9, WHITE_P), (bison, 520, 380, 0.8, WHITE_P)]

def rock_view(ox, oy):
    ox, oy = int(min(max(ox, 0), 2400 - W)), int(min(max(oy, 0), 1400 - H))
    return ROCK[oy:oy + H, ox:ox + W].copy(), ox, oy

def draw_art(cv, ox, oy, alpha=0.9, only=None):
    for i, (fn, x, y, s, col) in enumerate(ART):
        if only is not None and i not in only: continue
        if not (-300 < x - ox < W + 300 and -300 < y - oy < H + 300): continue
        paint(cv, mk(lambda d, fn=fn, x=x, y=y, s=s: fn(d, x - ox, y - oy, s)), col, alpha)

def lbl(cv, pl, t, lid, text, k, dy=-80, fg=INK, size=38):
    p = pl.pos(t, lid)
    if p and 40 < p[0] < W - 40 and 40 < p[1] + dy < H - 40: label_box(cv, text, HB(size), p[0], p[1] + dy, k, fg=fg)

# ---------------------------------------------------------------- shots
def s0(t, dur):
    cv = P0.frame(t)
    lbl(cv, P0, t, "bp", "भोपाल", P(t, 1.2, 1.8), dy=-190)
    lbl(cv, P0, t, "bh", "भीमबेटका", P(t, 2.2, 2.8), fg=RED, dy=-110)
    punch(cv, "~45 किमी", (960, 130), t, 1.5, 90, PALE)
    return cv, 1.0, 960, 540, 0, 0

def s1(t, dur):
    cv, ox, oy = rock_view(lerp(250, 450, lin(t, 0, dur)), 150)
    draw_art(cv, ox, oy)
    tx = lerp(250, 1500, P(t, 0.2, dur - 0.5))
    torch(cv, tx, 600, 520, t, 0.95)
    punch(cv, "भारत की सबसे पुरानी पेंटिंग्स", (960, 120), t, 0.9, 72, (255, 210, 150))
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0

def s2(t, dur):
    cv = np.empty((H, W, 3), np.float32)
    cv[:] = np.array([235, 170, 110], np.float32) * (0.55 + 0.45 * (1 - GY))
    blob(cv, 1450, 640, 260, (255, 210, 140), 0.7)
    for j, (yb, col, sp) in enumerate([(700, (120, 80, 60), 20), (790, (80, 52, 40), 45), (900, (40, 28, 22), 90)]):
        off = (t * sp) % 600
        comp(cv, mk(lambda d, yb=yb, j=j, off=off: d.polygon([(0, H)] + [(x, yb - 60 * abs(math.sin((x + off + j * 300) / 260))) for x in range(0, W + 1, 30)] + [(W, H)], fill=255)), col)
    tx = lerp(-700, 900, lin(t, 0, dur))
    def train(d):
        for i in range(6):
            x = tx - i * 190; d.rectangle([x - 85, 840, x + 85, 905], fill=255)
            for wx in (-55, 55): d.ellipse([x + wx - 18, 895, x + wx + 18, 931], fill=255)
            for wx in range(-60, 61, 40): d.rectangle([x + wx - 12, 852, x + wx + 12, 872], fill=0)
        d.rectangle([tx + 85, 850, tx + 200, 905], fill=255); d.rectangle([tx + 150, 815, tx + 175, 850], fill=255)
    comp(cv, mk(train), (20, 14, 10))
    for k in range(8):
        dt = (t * 1.3 + k / 8) % 1.0
        blob(cv, tx + 160 - dt * 420, 800 - dt * 160, lerp(20, 80, dt), (180, 170, 160), 0.5 * (1 - dt))
    punch(cv, "1957", (960, 200), t, 0.3, 170, (60, 30, 18), shadow=False)
    k = P(t, 1.6, 2.2)
    if k > 0:
        card(cv, (1180, 90, 1820, 230), k)
        comp(cv, txt("विष्णु श्रीधर वाकणकर", HB(42), (1500, 140)), INK, k)
        comp(cv, txt("पुरातत्वविद्", HR(30), (1500, 195)), INK, k)
    return cv, 1.0, 960, 540, 0, 0

def mushroom(d, x, base, s):
    d.polygon([(x - 40 * s, base), (x - 30 * s, base - 160 * s), (x - 110 * s, base - 200 * s), (x - 90 * s, base - 300 * s),
               (x + 100 * s, base - 310 * s), (x + 120 * s, base - 210 * s), (x + 35 * s, base - 165 * s), (x + 45 * s, base)], fill=255)
def s3(t, dur):
    cv = np.empty((H, W, 3), np.float32); cv[:] = np.array([230, 180, 120], np.float32) * (0.6 + 0.4 * (1 - GY))
    speed = 900 * (1 - P(t, dur * 0.45, dur * 0.65))
    x0 = -(t * speed if t < dur * 0.65 else dur * 0.55 * 900) % 900
    comp(cv, mk(lambda d: d.rectangle([0, 780, W, H], fill=255)), (90, 70, 45))
    comp(cv, mk(lambda d: [mushroom(d, x0 + i * 450, 800, 1.1 + 0.3 * (i % 2)) for i in range(-1, 6)]), (110, 72, 50))
    def frame_(d):
        d.rectangle([0, 0, W, H], fill=255); d.rounded_rectangle([260, 140, 1660, 900], radius=60, fill=0)
    comp(cv, mk(frame_), (18, 14, 12))
    punch(cv, "वो उतरे…", (960, 980), t, dur * 0.5, 80, PALE)
    flash(cv, t, dur - 0.5, 0.4)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

def s4(t, dur):
    cv = P4.frame(t)
    lbl(cv, P4, t, "bh", "भीमबेटका", P(t, 0.3, 0.8), fg=RED, dy=-100)
    lbl(cv, P4, t, "vin", "विंध्य पहाड़ियाँ", P(t, 1.0, 1.6))
    punch(cv, "700+ गुफ़ाएँ और आश्रय", (960, 130), t, 1.6, 84, PALE)
    return cv, 1.0, 960, 540, 0, 0

def s5(t, dur):
    cv, ox, oy = rock_view(lerp(0, 480, lin(t, 0, dur)), lerp(300, 200, lin(t, 0, dur)))
    draw_art(cv, ox, oy)
    torch(cv, 960, 560, 1150, t, 0.6)
    punch(cv, "लाल और सफ़ेद रंग", (960, 120), t, 0.4, 72, PALE)
    punch(cv, "10,000+ साल पुराने", (960, 960), t, dur * 0.55, 90, (255, 190, 110))
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

ANIM = [(0, "जंगली भैंसा"), (5, "बाघ"), (3, "हिरण"), (4, "हाथी")]
def s6(t, dur):
    seg = dur / 4; i = min(3, int(t / seg)); u = t - i * seg
    idx, name = ANIM[i]; fn, x, y, s, col = ART[idx]
    cv, ox, oy = rock_view(x - W / 2, y - H / 2 - 60)
    draw_art(cv, ox, oy)
    torch(cv, x - ox, y - oy - 40, 600, t, 0.75)
    label_box(cv, name, HB(56), 960, 140, P(u, 0.1, 0.4), fg=RED)
    flash(cv, t, i * seg, 0.08)
    return cv, lerp(1.5, 1.7, u / seg), x - ox, y - oy - 40, 0, 0

def s7(t, dur):
    cv, ox, oy = rock_view(300, 250)
    torch(cv, 960, 560, 1050, t, 0.55)
    step = int(t * 4) / 4
    def hunt(d):
        for i in range(3): hunter(d, 300 + i * 150 + step * 70, 760 + (i % 2) * 20, 1.25, ph=step * 6 + i, bow=i != 1)
        for i in range(3): deer(d, 1000 + i * 210 + step * 85, 720 + (i % 2) * 40, 0.95)
    paint(cv, mk(hunt), OCHRE, 1.0)
    punch(cv, "शिकार", (960, 130), t, 0.3, 110, (255, 200, 140))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 560, 0, 0

def s8(t, dur):
    cv, ox, oy = rock_view(150, 300)
    torch(cv, 960, 600, 900, t, 0.65)
    paint(cv, mk(lambda d: dancers(d, 640, 800, 8, 1.4, t * 3)), WHITE_P, 0.9)
    punch(cv, "संगीत · उत्सव · समाज", (960, 140), t, dur * 0.45, 80, (255, 210, 150))
    return cv, lerp(1.05, 1.12, lin(t, 0, dur)), 960, 600, 0, 0

def s9(t, dur):
    cv, ox, oy = rock_view(1500, 0); cv *= 0.45
    card(cv, (120, 160, 900, 920), P(t, 0.1, 0.5))
    a = t * 2.5
    comp(cv, mk(lambda d: d.ellipse([230, 560, 790, 760], fill=255)), (120, 100, 85), 1)
    comp(cv, mk(lambda d: d.ellipse([360 + 60 * math.cos(a), 520 + 15 * math.sin(a), 640 + 60 * math.cos(a), 640 + 15 * math.sin(a)], fill=255)), (90, 75, 65), 1)
    comp(cv, mk(lambda d: d.ellipse([300, 640, 520, 700], fill=255)), (176, 60, 34), P(t, 0.5, 1.5))
    comp(cv, mk(lambda d: d.ellipse([540, 640, 740, 700], fill=255)), (236, 228, 214), P(t, dur * 0.55, dur * 0.55 + 0.8))
    comp(cv, txt("गेरू = लाल", HB(56), (510, 300)), (176, 60, 34), P(t, 1.0, 1.6))
    comp(cv, txt("खड़िया = सफ़ेद", HB(56), (510, 400)), INK, P(t, dur * 0.55, dur * 0.55 + 0.6))
    paint(cv, mk(lambda d: handprint(d, 1400, 560, 2.3)), OCHRE, 0.9 * P(t, 1.2, 2.2))
    return cv, 1.0, 960, 540, 0, 0

def s10(t, dur):
    cv, ox, oy = rock_view(900, 700); cv *= 0.45
    card(cv, (260, 180, 1660, 900), P(t, 0.1, 0.5))
    comp(cv, txt("माइक्रोलिथ", HB(70), (960, 270)), INK, P(t, 0.2, 0.7))
    comp(cv, txt("छोटे, नुकीले पत्थर · कुछ सेंटीमीटर", HR(34), (960, 345)), INK, P(t, 0.6, 1.1))
    k = P(t, dur * 0.4, dur * 0.85)
    ax0, ax1, ay = 420, 1500, 640
    comp(cv, mk(lambda d: d.line([(ax0, ay), (ax1, ay)], fill=255, width=12)), (120, 80, 45), P(t, dur * 0.35, dur * 0.45))
    for i in range(5):
        sx, sy = 520 + i * 200, 470
        tx_, ty_ = 1500 - i * 70, ay - 14
        x, y = lerp(sx, tx_, k), lerp(sy, ty_, k)
        comp(cv, mk(lambda d, x=x, y=y: d.polygon([(x - 30, y + 28), (x + 34, y), (x - 30, y - 6)], fill=255)), (96, 86, 80), P(t, 0.8 + i * 0.25, 1.1 + i * 0.25))
    comp(cv, mk(lambda d: d.polygon([(ax1 + 70, ay), (ax1, ay - 26), (ax1, ay + 26)], fill=255)), (96, 86, 80), k)
    return cv, 1.0, 960, 540, 0, 0

def s11(t, dur):
    cv = P11.frame(t)
    lbl(cv, P11, t, "bh", "भीमबेटका", 1, fg=RED, dy=-110)
    k = P(t, 0.8, 1.4)
    card(cv, (560, 820, 1360, 990), k)
    comp(cv, txt("UNESCO विश्व धरोहर", HB(52), (960, 875)), INK, k)
    comp(cv, txt("2003", HB(40), (960, 945)), RED, k)
    return cv, 1.0, 960, 540, 0, 0

def s12(t, dur):
    cv, ox, oy = rock_view(1450, 80)
    draw_art(cv, ox, oy, only=[4, 6])
    torch(cv, 900, 520, 900, t, 0.6)
    blob(cv, 1500, 560, 380, (214, 124, 36), 0.3 * P(t, 2.0, 3.5))
    comp(cv, mk(lambda d: dna(d, 1500, 560, 760, 100, t * 2.2)), (240, 150, 70), P(t, 2.5, 4.0))
    punch(cv, "भारत के पहले कलाकार", (760, 130), t, 0.4, 84, (255, 210, 150))
    k = P(t, dur - 4.5, dur - 3.8)
    card(cv, (460, 820, 1460, 980), k)
    comp(cv, txt("भारत की कहानी · एपिसोड 2 · भाग 3", HB(36), (960, 865)), INK, k)
    comp(cv, txt("अगला: आपके DNA में उनका हिस्सा", HR(32), (960, 930)), RED, k)
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
FILM = Film(SHOTS, DUR, lead=0.4, tail=TAIL, first_lead=0.3, xf=0.3)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts; T = FILM.total
    BG = os.path.join(HERE, "..", "bgMusic")
    IND = os.path.join(BG, "stereo_color-indian-cinematic-484488.mp3")
    AME = os.path.join(BG, "luminewave-american-history-banjo-and-indian-throat-version-621137.mp3")
    a0 = S[2] - 1.0; a1 = min(T - 12, a0 + 69.0)
    m.track(IND, 0, a0 + 2.0, src=40, fin=0.3, fout=2.0, gain=0.9)
    m.track(AME, a0, a1 + 2.0, src=0, fin=1.5, fout=2.0, gain=0.8)
    m.track(IND, a1, T, src=max(0.0, 97.5 - (T - a1)), fin=1.5, fout=2.0, gain=0.9)
    for s in (S[1], S[3] + FILM.durs[3] - 0.5, S[6], S[6] + FILM.durs[6] / 4, S[6] + FILM.durs[6] / 2, S[6] + 3 * FILM.durs[6] / 4):
        m.add(m.boom(int(s * 10) % 97, 1.5), s, 0.25)
    m.add(m.chime(660, 2), S[11] + 0.8, 0.12); m.add(m.boom(99, 4.0), S[12] + 2.5, 0.3)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview3.png")); sys.exit()
    music(os.path.join(out, "music3.wav"))
    FILM.write_video(os.path.join(out, "video3.mp4"))
    final = os.path.join(out, "EP02_Part3_Bhimbetka.mp4")
    FILM.mux(os.path.join(out, "video3.mp4"), os.path.join(out, "music3.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
