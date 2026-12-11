"""भारत की कहानी - Ep2 Part1: भारत का पहला इंसान कौन? (Hindi, hook-first)."""
import json, math, os, random, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from geo import Flat
from kit import map_base, space, pulse_ring, card, RIVER
from fx import punch, flash, dna, human, handaxe, skullcap, footprints
from plate import Plate

AUD = os.path.join(HERE, "part1_audio_aman")
DUR = json.load(open(os.path.join(AUD, "durations.json")))
LINES = json.load(open(os.path.join(HERE, "part1_lines.json"), encoding="utf-8"))
HB = lambda s: font(s, "hi_b"); HR = lambda s: font(s, "hi")
DARK = (40, 28, 20)

FLW = Flat(55, 14, 10); BASEW = map_base(FLW)
FLS = Flat(80.3, 13.0, 160); BASES = map_base(FLS)
FLI = Flat(80.5, 22.5, 30); BASEI = map_base(FLI)
FLN = Flat(78.0, 22.5, 48); BASEN = map_base(FLN)
FLG = Flat(70, 18, 7); BASEG = map_base(FLG)
FLA = Flat(32, 8, 9); BASEA = map_base(FLA)
CUTS = [x * DUR[0] / 16.5 for x in (3.6, 7.6, 13.2)]
_LEAD = [0.3] + [0.6] * (len(DUR) - 1)
SD = [a + l + 0.7 for a, l in zip(DUR, _LEAD)]; SD[-1] += 2.5
PL = os.path.join(HERE, "plates")
P_HOOK = Plate({"fps": 24, "duration": round(CUTS[1] - CUTS[0] + 0.6, 2), "clouds": 0.6,
    "camera": [{"t": 0, "lat": 6, "lon": 30, "dist": 4.6}, {"t": CUTS[1] - CUTS[0], "lat": 16, "lon": 62, "dist": 3.7}],
    "arcs": [{"path": [[4, 38], [12, 45], [17, 57], [21, 74]], "t0": 0.2, "t1": CUTS[1] - CUTS[0] - 0.4, "color": "#ff9a3c", "height": 0.05}],
    "markers": [{"lat": 4, "lon": 38, "t0": 0.1, "size": 0.08}, {"lat": 21, "lon": 74, "t0": CUTS[1] - CUTS[0] - 0.5, "size": 0.1}],
    "labels": [{"id": "af", "lat": 8, "lon": 22}, {"id": "in", "lat": 24, "lon": 78}]}, os.path.join(PL, "hook"))
SITES3 = [("georgia", 41.3, 44.3), ("india", 13.23, 79.88), ("china", 39.7, 115.9), ("java", -7.5, 111.0)]
P_EREC = Plate({"fps": 24, "duration": round(SD[4], 2), "clouds": 0.5,
    "camera": [{"t": 0, "lat": 18, "lon": 55, "dist": 5.0, "shift": 330}, {"t": SD[4], "lat": 20, "lon": 80, "dist": 4.5, "shift": 330}],
    "arcs": [{"path": [[0, 37], [la, lo]], "t0": 2.0 + i * 1.1, "t1": 3.2 + i * 1.1, "color": "#ff9a3c", "height": 0.07} for i, (_, la, lo) in enumerate(SITES3)],
    "markers": [{"lat": 0, "lon": 37, "t0": 0.3, "size": 0.08}] + [{"lat": la, "lon": lo, "t0": 3.1 + i * 1.1, "size": 0.07} for i, (_, la, lo) in enumerate(SITES3)],
    "labels": [{"id": "af", "lat": 2, "lon": 25}] + [{"id": n, "lat": la, "lon": lo} for n, la, lo in SITES3]}, os.path.join(PL, "erectus"))
P_SAP = Plate({"fps": 24, "duration": round(SD[6], 2), "clouds": 0.6,
    "camera": [{"t": 0, "lat": 2, "lon": 22, "dist": 4.9, "shift": 300}, {"t": SD[6], "lat": 8, "lon": 34, "dist": 4.2, "shift": 300}],
    "arcs": [{"path": [[3, 37], [12, 44], [17, 52]], "t0": 3.0, "t1": 6.5, "color": "#ff9a3c", "height": 0.05}],
    "markers": [{"lat": 3, "lon": 37, "t0": 1.0, "size": 0.12}], "labels": []}, os.path.join(PL, "sapiens"))

def path_pts(fl, lls, n=22):
    pts = [fl.P(lo, la) for la, lo in lls]
    return bez(pts[0], pts[1], pts[2], n) if len(pts) == 3 else pts

# ================================================================ S0: HOOK
OOA = [(4, 38), (16, 50), (21, 74)]
def shot0(t, dur):
    if t < CUTS[0]:
        cv = space(t)
        blob(cv, 760, 540, 380, (214, 124, 36), 0.25)
        comp(cv, mk(lambda d: dna(d, 760, 540, 820, 110, t * 2.2)), (230, 140, 60), P(t, 0, 0.4))
        punch(cv, "आपका DNA", (1280, 470), t, 0.3, 120, PALE)
        punch(cv, "किसका है?", (1280, 610), t, 1.6, 90, (255, 180, 90))
        return cv, lerp(1.0, 1.08, t / CUTS[0]), 960, 540, 0, 0
    if t < CUTS[1]:
        u = t - CUTS[0]; cv = P_HOOK.frame(u)
        seg = CUTS[1] - CUTS[0]
        a = P_HOOK.pos(u, "af"); b = P_HOOK.pos(u, "in")
        if a: label_box(cv, "अफ़्रीका", HB(40), a[0], a[1], P(u, 0.1, 0.5))
        if b: label_box(cv, "भारत", HB(40), b[0], b[1] - 60, P(u, seg - 0.8, seg - 0.3), fg=RED)
        punch(cv, "हज़ारों साल पहले", (960, 130), t, CUTS[0] + 0.3, 96, PALE)
        flash(cv, t, CUTS[0])
        return cv, 1.0, 960, 540, 0, 0
    if t < CUTS[2]:
        u = t - CUTS[1]; cv = BASES.copy()
        ch, at = FLS.P(80.27, 13.08), FLS.P(79.88, 13.23)
        pulse_ring(cv, ch, t, INK, 1, 12); label_box(cv, "चेन्नई", HB(36), ch[0] - 20, ch[1] + 70, 1)
        pulse_ring(cv, at, t, RED, P(u, 0.5, 1.0), 16)
        card(cv, (1180, 160, 1800, 900), P(u, 1.0, 1.6))
        comp(cv, mk(lambda d: handaxe(d, 1490, 470, 2.1, 255, 0)), (150, 128, 100), P(u, 1.3, 2.0))
        comp(cv, mk(lambda d: handaxe(d, 1490, 470, 2.1, 0, 255)), (90, 70, 50), P(u, 1.3, 2.0))
        punch(cv, "15 लाख साल पहले", (1490, 800), t, CUTS[1] + 2.2, 70, RED, shadow=False)
        flash(cv, t, CUTS[1])
        return cv, lerp(1.0, 1.08, u / 5.6), 1100, 520, 0, 0
    u = t - CUTS[2]; cv = PAPER * 0.42
    blob(cv, 960, 560, 520, (214, 124, 36), 0.22)
    comp(cv, mk(lambda d: human(d, 900, 900, 2.6, ph=0.6, stoop=0.8, spear=False)), (14, 10, 8), P(u, 0, 0.5))
    punch(cv, "?", (1230, 420), t, CUTS[2] + 0.6, 220, (255, 180, 90))
    punch(cv, "हमारे जैसा नहीं!", (960, 140), t, CUTS[2] + 1.0, 100, (255, 120, 80))
    flash(cv, t, CUTS[2])
    return cv, lerp(1.0, 1.12, u / 4.5), 960, 560, 0, 0

# ================================================================ S1: question
def shot1(t, dur):
    cv = PAPER.copy()
    for i, (x, st, col, ts) in enumerate([(520, 0.8, (90, 70, 55), 0.6), (960, 0.4, (90, 70, 55), 1.2), (1400, 0.0, INK, 1.8)]):
        comp(cv, mk(lambda d: human(d, x, 900, 1.9, ph=t * 3 + i, stoop=st, spear=i != 1)), col, P(t, ts, ts + 0.6))
    punch(cv, "?", (1010, 380), t, 2.2, 160, RED, shadow=False)
    punch(cv, "भारत का पहला इंसान कौन?", (960, 150), t, 0.3, 100, DARK, shadow=False)
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S2: recap -> people
WALK = [(34.0, 71.5), (28.5, 75.0), (23.5, 77.5), (19.0, 76.5), (14.0, 78.5), (10.5, 78.0)]
def shot2(t, dur):
    cv = BASEI.copy()
    pts = []
    for (a, b) in zip(WALK, WALK[1:]):
        for k in range(12):
            u = k / 12; pts.append(FLI.P(a[1] + (b[1] - a[1]) * u, a[0] + (b[0] - a[0]) * u))
    k = P(t, 3.0, 8.5)
    comp(cv, mk(lambda d: footprints(d, pts, int(len(pts) * k), 1.1)), RED, 0.9)
    label_box(cv, "पिछला एपिसोड: भारत की ज़मीन बनी", HR(38), 960, 140, P(t, 0.3, 1.0) * (1 - P(t, 3.0, 3.6)))
    punch(cv, "अब कहानी — लोगों की", (960, 140), t, 3.4, 84, RED, shadow=False)
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

# ================================================================ S3: Attirampakkam
def shot3(t, dur):
    cv = BASES.copy()
    ch, at = FLS.P(80.27, 13.08), FLS.P(79.88, 13.23)
    label_box(cv, "तमिलनाडु", HB(44), *FLS.P(78.6, 11.6), P(t, 0.4, 1.1))
    pulse_ring(cv, ch, t, INK, P(t, 1.0, 1.5), 12); label_box(cv, "चेन्नई", HB(36), ch[0] - 20, ch[1] + 70, P(t, 1.2, 1.8))
    pl = P(t, 2.5, 3.5)
    if pl > 0:
        comp(cv, mk(lambda d: ppoly(d, [ch, at], pl, 4)), INK, 0.8)
        comp(cv, txt("~60 किमी", HR(30), ((ch[0] + at[0]) / 2, (ch[1] + at[1]) / 2 - 30)), INK, pl)
    pulse_ring(cv, at, t, RED, P(t, 3.6, 4.2), 16)
    label_box(cv, "अत्तिरम्पक्कम", HB(40), at[0] - 120, at[1] - 80, P(t, 4.0, 4.7), fg=RED)
    k = P(t, 5.5, 6.3)
    card(cv, (1180, 160, 1800, 920), k)
    comp(cv, mk(lambda d: handaxe(d, 1490, 450, 2.0, 255, 0)), (150, 128, 100), k)
    comp(cv, mk(lambda d: handaxe(d, 1490, 450, 2.0, 0, 255)), (90, 70, 50), k)
    comp(cv, txt("पत्थर की कुल्हाड़ी", HB(44), (1490, 740)), INK, k)
    punch(cv, "~15 लाख साल", (1490, 815), t, 9.0, 60, RED, shadow=False)
    comp(cv, txt("Pappu et al., 2011 · Science", font(24, "serif_i"), (1490, 885)), INK, 0.7 * P(t, 9.5, 10.3))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), lerp(900, 1100, P(t, 4, 7)), 540, 0, 0

# ================================================================ S4: Homo erectus spread
SITES = [("जॉर्जिया", 41.3, 44.3), ("भारत", 13.23, 79.88), ("चीन", 39.7, 115.9), ("जावा", -7.5, 111.0)]
def shot4(t, dur):
    cv = P_EREC.frame(t)
    a = P_EREC.pos(t, "af")
    if a: label_box(cv, "अफ़्रीका", HB(36), a[0], a[1], P(t, 0.3, 0.9))
    for i, ((key, la, lo), (nm, _, _)) in enumerate(zip(SITES3, SITES)):
        ts = 2.0 + i * 1.1; q = P_EREC.pos(t, key)
        if q: label_box(cv, nm, HB(32), q[0], q[1] - 50, P(t, ts + 1.0, ts + 1.5), fg=RED if key == "india" else INK)
    k = P(t, 0.8, 1.5)
    card(cv, (60, 560, 600, 1000), k)
    comp(cv, mk(lambda d: human(d, 200, 950, 1.5, ph=t * 4, stoop=0.8)), (60, 44, 32), k)
    comp(cv, txt("होमो इरेक्टस", HB(46), (420, 640)), INK, k)
    comp(cv, txt("~19 लाख साल पहले", HR(28), (420, 700)), INK, k)
    comp(cv, txt("अफ़्रीका से बाहर", HR(28), (420, 745)), INK, k)
    punch(cv, "पर ये, हम नहीं थे", (1130, 120), t, dur - 3.2, 88, (255, 120, 80))
    return cv, 1.0, 960, 540, 0, 0

# ================================================================ S5: Narmada Man
NARMADA = [(22.67, 81.75), (23.15, 80.0), (22.75, 77.7), (22.2, 76.0), (21.9, 74.0), (21.7, 73.0), (21.6, 72.6)]
def shot5(t, dur):
    cv = BASEN.copy()
    comp(cv, FLN.line(NARMADA, 8), RIVER, 0.9, (P(t, 0.4, 2.5), "rl"))
    label_box(cv, "नर्मदा नदी", HB(36), *FLN.P(80.6, 23.9), P(t, 1.8, 2.5), fg=(40, 80, 120))
    hn = FLN.P(77.95, 22.85)
    pulse_ring(cv, hn, t, RED, P(t, 3.5, 4.1), 16)
    label_box(cv, "हथनोरा", HB(36), hn[0] - 40, hn[1] - 75, P(t, 3.8, 4.4), fg=RED)
    k = P(t, 5.0, 5.8)
    card(cv, (1180, 160, 1820, 900), k)
    comp(cv, mk(lambda d: skullcap(d, 1500, 470, 1.6)), (196, 176, 140), k)
    comp(cv, mk(lambda d: skullcap(d, 1500, 470, 1.6)), (90, 70, 50), 0.35 * k, dx=4, dy=5)
    comp(cv, txt("नर्मदा मानव", HB(56), (1500, 640)), INK, k)
    comp(cv, txt("खोज: 1982 · अरुण सोनाकिया", HR(30), (1500, 710)), INK, P(t, 6.5, 7.2))
    punch(cv, "भारत का सबसे पुराना मानव जीवाश्म", (1500, 780), t, 9.2, 34, INK, kind="hi_b", shadow=False)
    punch(cv, "उम्र? बहस जारी…", (1500, 850), t, 13.0, 44, RED, shadow=False)
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 1000, 540, 0, 0

# ================================================================ S6: Homo sapiens -> next
def shot6(t, dur):
    cv = P_SAP.frame(t)
    blob(cv, 420, 620, 520, (214, 124, 36), 0.18 * P(t, 0.5, 2.0))
    comp(cv, mk(lambda d: human(d, 380, 980, 2.2, ph=t * 3.5, stoop=0.0)), (200, 176, 140), P(t, 1.5, 2.3))
    punch(cv, "होमो सेपियंस", (420, 260), t, 2.3, 84, (255, 180, 90))
    punch(cv, "हमारे जैसा", (420, 355), t, 2.9, 54, PALE)
    k = P(t, 8.0, 8.8)
    card(cv, (560, 760, 1360, 910), k)
    comp(cv, txt("भारत की कहानी · एपिसोड 2 · भाग 1", HB(36), (960, 805)), INK, k)
    comp(cv, txt("अगला: अफ़्रीका से भारत तक का सफ़र", HR(32), (960, 865)), RED, P(t, 8.6, 9.4))
    fo = P(t, dur - 1.0, dur - 0.05)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.05, lin(t, 0, dur)), 960, 540, 0, 0

FILM = Film([shot0, shot1, shot2, shot3, shot4, shot5, shot6], DUR, first_lead=0.3)

def music(path):
    m = Mixer(FILM.total); S = FILM.starts
    BG = os.path.join(HERE, "..", "bgMusic")
    IND = os.path.join(BG, "stereo_color-indian-cinematic-484488.mp3")
    AME = os.path.join(BG, "luminewave-american-history-banjo-and-indian-throat-version-621137.mp3")
    T = FILM.total; mid0 = S[1] - 1.5; mid1 = min(T - 8, mid0 + 70.0)
    m.track(IND, 0, mid0 + 2.0, src=0, fin=0.3, fout=2.5, gain=0.9)
    m.track(AME, mid0, mid1 + 2.0, src=0, fin=2.0, fout=2.5, gain=0.8)
    m.track(IND, mid1, T, src=max(0.0, 97.5 - (T - mid1)), fin=2.0, fout=2.0, gain=0.9)
    m.add(m.boom(1, 2.0), 0.2, 0.35)
    for c in CUTS: m.add(m.boom(10 + int(c), 2.0), c, 0.45)
    m.add(m.chime(660, 2), S[1] + 2.2, 0.12)
    m.add(m.chime(550, 2), S[3] + 9.0, 0.12)
    m.add(m.chime(440, 2), S[4] + 11.3, 0.12)
    m.add(m.chime(520, 2), S[5] + 13.0, 0.12)
    m.add(m.boom(99, 4.0), S[6] + 2.3, 0.35)
    m.write(path)

if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 1) for d in FILM.durs], "total", round(FILM.total, 1))
    if os.environ.get("PREVIEW"):
        FILM.preview([float(x) for x in os.environ["PREVIEW"].split(",")], os.path.join(out, "preview.png")); sys.exit()
    music(os.path.join(out, "music1.wav"))
    FILM.write_video(os.path.join(out, "video1.mp4"))
    final = os.path.join(out, "EP02_Part1_Bharat_Ka_Pehla_Insaan.mp4")
    FILM.mux(os.path.join(out, "video1.mp4"), os.path.join(out, "music1.wav"), AUD, final)
    FILM.srt(LINES, final.replace(".mp4", ".srt"))
    print("done", final)
