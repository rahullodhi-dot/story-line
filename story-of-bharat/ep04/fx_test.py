"""Test of cine_fx effects on the first 4 lines of EP04 Reel 1 (9:16).
Word-synced stamp, counter, spotlight, camera glide, pen marks, highlighter, red string + matching SFX.
Run:  python fx_test.py            -> out/FXTEST_nosubs.mp4
      PREVIEW=1,3.6,6,9 python fx_test.py  -> out/fxtest_preview.png
"""
import math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reel1 as R  # noqa: E402  (sets 1080x1920 and loads engine)
from core import *  # noqa
from cine_fx import *  # noqa

N = 4
WD = Words(R.LINES, R.AUD)
CX = W // 2


def s0(t, dur):  # hook: counter 0->8 on "eight", KIDNAPPING stamp on "kidnapping"
    cv = R.sky((6, 4, 4), (40, 10, 6))
    R.flame(cv, CX, 1250, 1.6, t, 1.0, 1)
    R.embers(cv, t, 1.0)
    t8, tk = WD.W(0, "eight"), WD.W(0, "kidnapping")
    if t < tk - 0.5:
        counter(cv, 8, CX, 560, t, t8 - 0.5, dur=0.55, size=460, col=R.GOLD)
        R.T(cv, "WAYS TO MARRY", 860, t, t8 + 0.2, 96, R.CREAM, dur=tk - t8 - 0.9)
    if t >= tk - 1.0:
        R.T(cv, "ONE OF THEM WAS", 700, t, tk - 1.0, 72, R.CREAM, kind="bold")
    if t >= tk:
        cv *= 1 - 0.35 * ease((t - tk) / 0.3)
        if t < tk + 0.15: cv += np.array(R.BLOOD, np.float32) * 0.5 * (1 - (t - tk) / 0.15)
    stamp(cv, "KIDNAPPING", CX, 870, t, tk, size=118, rot=7, col=(225, 38, 28), alpha=0.97)
    sx, sy = shake(t, tk + 0.08, 18, 0.4)
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), CX, 1000, sx, sy


CAM1 = None


def s1(t, dur):  # map + ladder: camera glides 1 -> 8, spotlight follows, circle + string + highlight
    global CAM1
    tr, tf = WD.W(1, "respected"), WD.W(1, "forbidden")
    y1, y8 = 430, 430 + 7 * 112
    if CAM1 is None:
        CAM1 = Cam([(0, 1.0, CX, 960), (tr - 0.3, 1.2, CX - 60, y1 + 180), (tf - 0.2, 1.2, CX - 60, y8 - 120), (dur, 1.15, CX - 40, y8 - 200)])
    cv = R.MAPBG.copy()
    comp_a(cv, np.clip(R.GLOWE * (1.6 + 0.4 * math.sin(t * 3)), 0, 1), 0, 0, (255, 140, 50))
    comp_a(cv, np.clip(R.EDGE, 0, 1) * 0.9, 0, 0, (60, 30, 14))
    R.dust(cv, t, 0.4)
    R.T(cv, "ANCIENT INDIA", 230, t, 0.1, 84, R.CREAM)
    for i in range(8):
        y = 430 + i * 112; k = P(t, 0.3 + i * 0.12, 0.5 + i * 0.12); col = lerpc(R.GOLD, R.BLOOD, i / 7)
        if k > 0:
            comp(cv, mk(lambda d, y=y: d.ellipse([70, y - 44, 158, y + 44], fill=255)), col, k)
            comp(cv, txt(str(i + 1), R.HF(56), (114, y)), R.DARK, k)
    highlight(cv, 250, 580, y1, 54, t, tr - 0.05)
    R.T(cv, "MOST RESPECTED", y1, t, tr - 0.2, 44, (110, 50, 10), kind="bold", x=410, pop=False)
    R.T(cv, "MOST FORBIDDEN", y8, t, tf - 0.2, 44, R.BLOOD, kind="bold", x=410, pop=False)
    red_string(cv, (114, y1 + 46), (114, y8 - 46), t, tr + 0.3, dur=tf - tr - 0.4, sag=0.0, width=6)
    pen(cv, "ellipse", 114, y8, 150, 130, t, tf, dur=0.5, width=10)
    # spotlight tracks the hero row
    sy = lerp(y1, y8, P(t, tr + 0.2, tf - 0.1))
    spotlight(cv, 300, sy, 260, strength=0.6 * P(t, tr - 0.4, tr))
    z, fx, fy = CAM1(t)
    return cv, z, fx, fy, 0, 0


def s2(t, dur):  # Brahma: underline on name, highlight "the father's gift" on "gives"
    cv, z, fx, fy, sx, sy = R.s2(t, dur)
    pen(cv, "underline", CX, 530, 470, 30, t, WD.W(2, "Brahma") + 0.1, dur=0.45, width=11)
    tg = WD.W(2, "gives")
    highlight(cv, CX - 230, CX + 230, 575, 60, t, tg)
    return cv, z, fx, fy, sx, sy


def s3_hit(i, dur):
    """word time for card i, kept inside its card so the mark finishes before the cut"""
    seg = dur / 3; tw = WD.W(3, ["priests", "cattle", "dharma"][i])
    return tw if i == 2 else min(max(tw, i * seg + 0.2), (i + 1) * seg - 0.8)


def s3(t, dur):  # 2,3,4: each card's number gets a pen circle on its spoken word
    cv, z, fx, fy, sx, sy = R.s3(t, dur)
    seg = dur / 3; i = min(2, int(t / seg))
    tw = s3_hit(i, dur)
    if i == 2: stamp(cv, "DHARMA", CX, 1520, t, tw, size=110, rot=-6, col=(225, 60, 40), alpha=0.97)
    else: pen(cv, "ellipse", CX, 300, 260, 260, t, tw, dur=0.5, width=12, seed=i + 3)
    if i == 2:
        s_x, s_y = shake(t, tw + 0.08, 12, 0.3); sx += s_x; sy += s_y
    return cv, z, fx, fy, sx, sy


SHOTS = [s0, s1, s2, s3]
FILM = R.Reel(SHOTS, R.DUR[:N], lead=0.25, tail=0.3, first_lead=0.15, last_tail=1.2, xf=0.18)
WD.bind(FILM)


def music(path):
    m = Mixer(FILM.total); S = FILM.starts
    IND = os.path.join(HERE, "..", "bgMusic", "stereo_color-indian-cinematic-484488.mp3")
    m.track(IND, 0, FILM.total, src=40, fin=0.2, fout=1.5, gain=0.8)
    m.add(m.boom(1, 2.5), S[0] + 0.15, 0.4)
    for i in range(1, N): R.whoosh(m, S[i], 0.25)
    sfx_ticks(m, WD.G(0, "eight") - 0.5, 0.55, 8)
    sfx_stamp(m, WD.G(0, "kidnapping"), 0.9)
    sfx_marker(m, WD.G(1, "respected") - 0.05)
    sfx_pencil(m, WD.G(1, "forbidden"), 0.5)
    sfx_pencil(m, WD.G(2, "Brahma") + 0.1, 0.45)
    sfx_marker(m, WD.G(2, "gives"))
    for i in (0, 1): sfx_pencil(m, S[3] + s3_hit(i, FILM.durs[3]), 0.5)
    sfx_stamp(m, WD.G(3, "dharma"), 0.7)
    m.write(path)


if __name__ == "__main__":
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    print("durs", [round(d, 2) for d in FILM.durs], "total", round(FILM.total, 2))
    if os.environ.get("PREVIEW"):
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")]
        ims = [FILM.render(t).resize((270, 480)) for t in ts]
        sh = Image.new("RGB", (270 * len(ims), 480))
        for k, im in enumerate(ims): sh.paste(im, (270 * k, 0))
        sh.save(os.path.join(out, "fxtest_preview.png")); sys.exit()
    music(os.path.join(out, "fxtest_music.wav"))
    FILM.write_video(os.path.join(out, "fxtest_video.mp4"))
    final = os.path.join(out, "FXTEST_nosubs.mp4")
    FILM.mux(os.path.join(out, "fxtest_video.mp4"), os.path.join(out, "fxtest_music.wav"), R.AUD, final)
    print("done", final)
