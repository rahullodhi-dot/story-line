"""Jhansi pilot: parchment / ink history style. Frames in code -> ffmpeg. Music+SFX synthesized."""
import math, random, subprocess, sys, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import LINES

FFMPEG, WORK, OUTVID = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = os.environ.get("PREVIEW")  # comma list of global seconds -> PNG stills only
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
W, H, FPS, SR, XF = 1920, 1080, 24, 44100, 0.5

def adur(p):
    return float(subprocess.check_output([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode().strip())

AUD = [adur(os.path.join(WORK, "audio", f"line{i}.mp3")) for i in range(len(LINES))]
LEAD = [1.0] + [0.5] * (len(LINES) - 1)
DURS = [a + l + 0.6 for a, l in zip(AUD, LEAD)]
DURS[-1] += 2.8
STARTS = [sum(DURS[:i]) for i in range(len(DURS))]
TOTAL = sum(DURS)

# ---------------------------------------------------------------- fonts / colors
FD = "C:/Windows/Fonts/"
def hf(size, bold=False):
    return ImageFont.truetype(FD + "Nirmala.ttc", size, index=1 if bold else 0, layout_engine=ImageFont.Layout.RAQM)
F44, F56, F40 = hf(44), hf(56), hf(40)
FB60, FB64, FB110, FB130, FB140 = hf(60, True), hf(64, True), hf(110, True), hf(130, True), hf(140, True)
FEN = ImageFont.truetype(FD + "georgiab.ttf", 62)
FEN_S = ImageFont.truetype(FD + "georgiai.ttf", 34)
FSC = ImageFont.truetype(FD + "segoesc.ttf", 54)

INK = (48, 32, 22); RED = (150, 32, 26); SAFF = (214, 124, 36); PALE = (236, 224, 194)
SMOKE = (118, 108, 98); NIGHTSIL = (10, 10, 14)

# ---------------------------------------------------------------- base textures
def up(arr):
    return np.asarray(Image.fromarray((arr * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255

def make_paper():
    rng = np.random.default_rng(3)
    img = np.ones((H, W, 3), np.float32) * np.array([229, 212, 176], np.float32)
    img *= (0.88 + 0.14 * up(rng.random((18, 32))))[..., None]
    img *= (0.96 + 0.05 * up(rng.random((90, 160))))[..., None]
    img += rng.normal(0, 4, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
    return np.clip(img * v[..., None], 0, 255)

PAPER = make_paper()
GY = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
_r = np.random.default_rng(11).normal(0, 1, 6000)
NZ = (np.convolve(_r, np.ones(40) / 40, mode="same") * 4).astype(np.float32)

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def P(t, a, b):
    return ease((t - a) / (b - a))
def lin(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))
def lerp(a, b, k):
    return a + (b - a) * k
def lerpc(c1, c2, k):
    return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- compositing
class Lay:
    def __init__(s, a, x, y): s.a, s.x, s.y = a, x, y

def mk(fn):
    im = Image.new("L", (W, H), 0); fn(ImageDraw.Draw(im)); b = im.getbbox()
    return Lay(np.asarray(im.crop(b)), b[0], b[1]) if b else None

def txt(text, f, xy, anchor="mm"):
    return mk(lambda d: d.text(xy, text, font=f, fill=255, anchor=anchor))

def wipe(shape, p, mode="lr", soft=0.12):
    h, w = shape
    if mode in ("lr", "rl"):
        u = np.arange(w, dtype=np.float32) / max(w - 1, 1)
        if mode == "rl": u = 1 - u
        u = u[None, :] + NZ[:h, None] * 0.05
    elif mode in ("bt", "tb"):
        u = np.arange(h, dtype=np.float32) / max(h - 1, 1)
        if mode == "bt": u = 1 - u
        u = u[:, None] + NZ[:w][None, :] * 0.05
    else:  # radial
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / 1.42
    edge = p * (1 + soft + 0.06) - 0.03
    return np.clip((edge - u) / soft, 0, 1)

def comp_a(cv, a, x, y, color):
    h, w = a.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    a = a[y0 - y:y1 - y, x0 - x:x1 - x][..., None]
    reg = cv[y0:y1, x0:x1]
    reg *= 1 - a; reg += a * np.asarray(color, np.float32)

def comp(cv, lay, color, alpha=1.0, wp=None, dx=0, dy=0):
    if lay is None or alpha <= 0.002: return
    if wp is not None and wp[0] <= 0: return
    a = lay.a.astype(np.float32) * (alpha / 255)
    if wp is not None and wp[0] < 1: a *= wipe(a.shape, *wp)
    comp_a(cv, a, lay.x + int(dx), lay.y + int(dy), color)

def gdisc(r):
    s = int(r * 2.4); y, x = np.mgrid[-s:s + 1, -s:s + 1]
    return np.exp(-(x * x + y * y) / (2 * (r * 0.8) ** 2)).astype(np.float32)
DISCS = {r: gdisc(r) for r in (8, 12, 16, 24, 36, 54, 80, 120, 180, 260, 380)}
def blob(cv, cx, cy, r, color, alpha):
    if alpha <= 0.002: return
    rr = min(DISCS, key=lambda k: abs(k - r)); a = DISCS[rr] * alpha
    comp_a(cv, a, int(cx) - a.shape[1] // 2, int(cy) - a.shape[0] // 2, color)

def finalize(cv, z=1.0, fx=W / 2, fy=H / 2, shx=0.0, shy=0.0):
    img = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8))
    if z > 1.0005:
        cw, ch = W / z, H / z
        x0 = min(max(fx - cw / 2 + shx, 0), W - cw); y0 = min(max(fy - ch / 2 + shy, 0), H - ch)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    return img

# ---------------------------------------------------------------- drawing helpers
def ppoly(d, pts, p, width, fill=255):
    if p <= 0: return None
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    left = sum(segs) * min(p, 1); out = [pts[0]]
    for (a, b), sg in zip(zip(pts, pts[1:]), segs):
        if left >= sg: out.append(b); left -= sg
        else:
            k = left / sg if sg else 0
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); break
    d.line(out, fill=fill, width=int(width), joint="curve")
    r = width / 2
    for q in (out[0], out[-1]): d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill)
    return out

def arrowhead(d, pts, size, fill=255):
    if not pts or len(pts) < 2: return
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ang = math.atan2(by - ay, bx - ax)
    tip = (bx + math.cos(ang) * size * 0.6, by + math.sin(ang) * size * 0.6)
    l = (bx + math.cos(ang + 2.5) * size, by + math.sin(ang + 2.5) * size)
    r = (bx + math.cos(ang - 2.5) * size, by + math.sin(ang - 2.5) * size)
    d.polygon([tip, l, r], fill=fill)

def bez(p0, p1, p2, n=60):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (i / n for i in range(n + 1))]

def star(cx, cy, ro, ri, n=8, rot=0):
    return [(cx + (ro if i % 2 == 0 else ri) * math.cos(rot + math.pi * i / n),
             cy + (ro if i % 2 == 0 else ri) * math.sin(rot + math.pi * i / n)) for i in range(2 * n)]

def fort(d, ox, oy, s, fill=255, hill=True):
    S = lambda x, y: (ox + x * s, oy + y * s)
    if hill:
        pts = [S(-950, 600)]
        for i in range(61):
            x = -950 + 1900 * i / 60; k = max(0, 1 - (x / 800) ** 2)
            pts.append(S(x, 60 - 110 * k ** 1.2))
        pts.append(S(950, 600)); d.polygon(pts, fill=fill)
        if hill == "only": return
    d.rectangle([*S(-330, -150), *S(330, 10)], fill=fill)
    def merlons(x0, x1, y, mw=22, gap=14, mh=22):
        x = x0
        while x + mw <= x1:
            d.rectangle([*S(x, y - mh), *S(x + mw, y)], fill=fill); x += mw + gap
    merlons(-330, 330, -150)
    for tx, top, wd in [(-330, -225, 80), (-170, -205, 64), (170, -205, 64), (330, -225, 80)]:
        d.polygon([S(tx - wd / 2 - 6, 10), S(tx - wd / 2, top), S(tx + wd / 2, top), S(tx + wd / 2 + 6, 10)], fill=fill)
        merlons(tx - wd / 2 - 4, tx + wd / 2 + 4, top, 18, 10, 18)
    d.rectangle([*S(-80, -290), *S(80, -140)], fill=fill)
    merlons(-84, 84, -290, 18, 10, 18)
    d.rectangle([*S(-30, -340), *S(30, -306)], fill=fill)
    d.pieslice([*S(-38, -382), *S(38, -308)], 180, 360, fill=fill)
    d.line([S(0, -380), S(0, -440)], fill=fill, width=max(2, int(5 * s)))

def flag(d, x, y, s, t, fill=255):
    top = [(x + u * 90 * s, y + math.sin(u * 3 - t * 6) * 9 * s * u) for u in (i / 10 for i in range(11))]
    bot = [(px, py + 46 * s) for px, py in reversed(top)]
    d.polygon(top + bot, fill=fill)

def flutter(S, x0, y0, length, w0, w1, t, freq=7, amp=12, dy=0.0, dirx=-1):
    top, bot = [], []
    for i in range(9):
        u = i / 8; wob = math.sin(u * 4.5 + t * freq) * amp * u
        top.append(S(x0 + dirx * length * u, y0 + dy * u + wob))
        bot.append(S(x0 + dirx * length * u, y0 + dy * u + wob + lerp(w0, w1, u)))
    return top + bot[::-1]

def rani_stand(d, cx, by, s, t, fill=255):
    S = lambda x, y: (cx + x * s, by + y * s)
    d.polygon([S(-38, -250), S(-4, -250), S(-45, 0), S(-85, 0)], fill=fill)
    d.polygon([S(4, -250), S(40, -250), S(80, 0), S(42, 0)], fill=fill)
    d.polygon([S(-48, -300), S(48, -300), S(98, -150), S(-98, -150)], fill=fill)
    d.polygon([S(-46, -300), S(46, -300), S(40, -430), S(-40, -430)], fill=fill)
    d.polygon(flutter(S, -40, -298, 170, 22, 34, t, 7, 14, 30), fill=fill)
    d.rectangle([*S(-12, -448), *S(12, -425)], fill=fill)
    d.ellipse([*S(-30, -500), *S(30, -440)], fill=fill)
    d.ellipse([*S(-38, -527), *S(36, -480)], fill=fill)
    d.polygon(flutter(S, -28, -508, 150, 16, 22, t, 8, 12, 55), fill=fill)
    d.line([S(34, -415), S(80, -500), S(118, -575)], fill=fill, width=int(26 * s), joint="curve")
    d.ellipse([*S(102, -594), *S(136, -560)], fill=fill)
    d.line([S(92, -556), S(148, -592)], fill=fill, width=int(10 * s))
    d.polygon([S(112, -585), S(140, -660), S(176, -740), S(224, -812), S(212, -758), S(178, -680), S(130, -580)], fill=fill)
    d.line([S(-34, -410), S(-62, -340)], fill=fill, width=int(24 * s))
    d.ellipse([*S(-122, -402), *S(-8, -288)], fill=fill)

def horse(d, x, y, s, ph, t, fill=255, rider=True):
    y = y + math.sin(ph * 4 * math.pi) * 5 * s
    S = lambda px, py: (x + px * s, y + py * s)
    d.ellipse([*S(-118, -50), *S(112, 48)], fill=fill)
    d.ellipse([*S(50, -46), *S(125, 40)], fill=fill)
    neck = [(-70, -35), (-110, -100), (-138, -148), (-150, -172), (-140, -184), (-162, -168), (-232, -122),
            (-244, -104), (-228, -92), (-168, -110), (-120, -76), (-95, -8)]
    d.polygon([S(*p) for p in neck], fill=fill)
    d.polygon([S(-152, -176), S(-142, -204), S(-132, -178)], fill=fill)
    d.polygon(flutter(S, -140, -178, 90, 14, 26, t, 11, 7, 120, dirx=1), fill=fill)
    d.polygon(flutter(S, 108, -36, 130, 22, 14, t, 9, 14, 10, dirx=1), fill=fill)
    for lx, ly, off, front in [(-80, 25, 0.0, True), (-58, 25, 0.10, True), (64, 22, 0.52, False), (86, 22, 0.62, False)]:
        a = 2 * math.pi * (ph + off); sw = math.sin(a)
        th = math.radians(90 + (40 if front else 34) * sw)
        bend = math.radians((70 if front else 50) * max(0.0, math.cos(a)))
        th2 = th - bend if front else th + bend
        k = (lx + 64 * math.cos(th), ly + 64 * math.sin(th))
        hf_ = (k[0] + 64 * math.cos(th2), k[1] + 64 * math.sin(th2))
        d.line([S(lx, ly), S(*k)], fill=fill, width=int(22 * s))
        d.line([S(*k), S(*hf_)], fill=fill, width=int(13 * s))
        d.ellipse([*S(hf_[0] - 9, hf_[1] - 7), *S(hf_[0] + 9, hf_[1] + 9)], fill=fill)
    if rider:
        d.line([S(0, -50), S(-36, -8), S(-28, 34)], fill=fill, width=int(22 * s), joint="curve")
        d.polygon([S(-14, -46), S(28, -52), S(-18, -162), S(-54, -150)], fill=fill)
        d.ellipse([*S(-12, -152), *S(34, -92)], fill=fill)          # child wrapped on back
        d.ellipse([*S(-2, -180), *S(26, -150)], fill=fill)          # child head
        d.rectangle([*S(-50, -172), *S(-40, -160)], fill=fill)
        d.ellipse([*S(-76, -204), *S(-40, -166)], fill=fill)        # head
        d.ellipse([*S(-82, -222), *S(-34, -190)], fill=fill)        # turban
        d.polygon(flutter(S, -40, -212, 150, 12, 22, t, 10, 10, 30, dirx=1), fill=fill)
        d.line([S(-45, -150), S(-96, -112), S(-134, -120)], fill=fill, width=int(16 * s), joint="curve")
        d.line([S(-28, -156), S(2, -204), S(18, -240)], fill=fill, width=int(15 * s), joint="curve")
        d.polygon([S(12, -238), S(48, -280), S(92, -322), S(104, -334), S(98, -316), S(56, -270), S(24, -232)], fill=fill)

def soldier(d, x, by, s, ph, fill=255):
    S = lambda px, py: (x + px * s, by + py * s)
    sw = math.sin(ph * 2 * math.pi) * 24
    d.line([S(0, -95), S(-sw, 0)], fill=fill, width=int(13 * s))
    d.line([S(0, -95), S(sw, 0)], fill=fill, width=int(13 * s))
    d.rectangle([*S(-15, -172), *S(15, -90)], fill=fill)
    d.ellipse([*S(-12, -198), *S(12, -172)], fill=fill)
    d.rectangle([*S(-13, -222), *S(13, -192)], fill=fill)
    d.line([S(0, -160), S(-32, -132)], fill=fill, width=int(10 * s))
    d.line([S(10, -118), S(-72, -196)], fill=fill, width=int(6 * s))
    d.line([S(-72, -196), S(-98, -220)], fill=fill, width=int(3 * s))

# ================================================================ SHOT 0: fort, army
FORT0 = mk(lambda d: fort(d, 960, 700, 1.0, hill=False))
HILL0 = mk(lambda d: fort(d, 960, 700, 1.0, hill="only"))
def _tents(side):
    def f(d):
        rng = random.Random(1 if side < 0 else 2)
        for i in range(7):
            x = (120 + i * 105 + rng.uniform(-20, 20)) if side < 0 else (W - 120 - i * 105 + rng.uniform(-20, 20))
            y = 960 + rng.uniform(-25, 25); s = rng.uniform(0.7, 1.05)
            d.polygon([(x - 62 * s, y), (x, y - 78 * s), (x + 62 * s, y)], fill=255)
            d.line([(x, y - 78 * s), (x, y - 110 * s)], fill=255, width=3)
    return f
TENTS_L, TENTS_R = mk(_tents(-1)), mk(_tents(1))
def _cannons(d):
    for x, y, dirn in [(560, 1010, 1), (760, 1030, 1), (1180, 1030, -1), (1380, 1010, -1)]:
        a = math.radians(-16) if dirn > 0 else math.radians(196)
        bx, by = x + math.cos(a) * 120, y + math.sin(a) * 120
        d.line([(x, y), (bx, by)], fill=255, width=22)
        d.ellipse([x - 30, y - 10, x + 30, y + 50], fill=255)
CANNONS0 = mk(_cannons)
def _fg(d):
    pts = [(0, H)] + [(x, 930 + 18 * math.sin(x / 90) + 10 * math.sin(x / 23)) for x in range(0, W + 1, 20)] + [(W, H)]
    d.polygon(pts, fill=255)
FG0 = mk(_fg)
T0_DATE = txt("मार्च 1858", FB60, (110, 110), "lm")
T0_SUB = txt("बुंदेलखंड", F44, (110, 180), "lm")
T0_LBL = txt("झांसी का किला", F44, (960, 195))
DUSK = (1 - GY) ** 1.6

def shot0(t, dur):
    cv = PAPER.copy()
    k = P(t, 3.0, 9.0); cv *= 1 - 0.35 * k * DUSK
    comp(cv, T0_DATE, INK, 1, (P(t, 0.5, 1.6), "lr"))
    comp(cv, T0_SUB, INK, 0.8, (P(t, 1.2, 2.2), "lr"))
    comp(cv, HILL0, (122, 94, 66), 0.9, (P(t, 0.2, 2.0), "bt", 0.2))
    comp(cv, FORT0, INK, 1, (P(t, 1.0, 3.4), "bt", 0.15))
    if t > 2.6:
        comp(cv, mk(lambda d: flag(d, 960, 260, 1.0, t)), SAFF, P(t, 2.6, 3.4))
    comp(cv, T0_LBL, INK, P(t, 3.0, 3.8) * 0.85)
    comp(cv, FG0, INK, 1, (P(t, 4.2, 5.4), "lr"))
    comp(cv, TENTS_L, (78, 30, 24), 1, (P(t, 4.6, 6.6), "lr"))
    comp(cv, TENTS_R, (78, 30, 24), 1, (P(t, 4.8, 6.8), "rl"))
    comp(cv, CANNONS0, NIGHTSIL, 1, (P(t, 5.8, 7.6), "bt"))
    if t > 7.0:
        for i, (x, y) in enumerate([(200, 940), (520, 950), (1400, 950), (1760, 940)]):
            fl = 0.25 + 0.08 * math.sin(t * 13 + i * 2)
            blob(cv, x, y, 54, (240, 140, 60), fl * P(t, 7.0, 8.0))
    return cv, lerp(1.0, 1.08, lin(t, 0, dur)), 960, 560, 0, 0

# ================================================================ SHOT 1: doctrine of lapse
DOC_PTS = [(170, 170), (870, 150), (895, 925), (190, 945)]
DOC = mk(lambda d: d.polygon(DOC_PTS, fill=255))
T1_TITLE = txt("Doctrine of Lapse", FEN, (530, 255))
T1_SUBEN = txt("East India Company  •  1854", FEN_S, (530, 320))
def _scrib(i):
    def f(d):
        rng = random.Random(40 + i); y = 390 + i * 46; pts = []
        x = 250
        while x < 820 - rng.uniform(0, 140) * (i == 7):
            pts.append((x, y + math.sin(x / 9 + i) * 4 + rng.uniform(-2, 2))); x += 6
        d.line(pts, fill=255, width=3)
    return mk(f)
SCRIB = [_scrib(i) for i in range(8)]
T1_SIGN = txt("Dalhousie", FSC, (660, 820))
def _region(cx, cy, r, seed):
    rng = random.Random(seed); pts = []
    for i in range(36):
        a = 2 * math.pi * i / 36; rr = r * (1 + 0.16 * math.sin(3 * a + seed) + 0.08 * math.sin(7 * a)) + rng.uniform(-10, 10)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8))
    return pts
REG = _region(1400, 350, 210, 3)
REG_FILL = mk(lambda d: d.polygon(REG, fill=255))
REG_LINE = mk(lambda d: d.line(REG + [REG[0]], fill=255, width=6, joint="curve"))
NB = [mk(lambda d, p=_region(cx, cy, r, sd): d.line(p + [p[0]], fill=255, width=3, joint="curve"))
      for cx, cy, r, sd in [(1080, 250, 150, 8), (1720, 230, 140, 5), (1660, 560, 160, 9), (1150, 560, 140, 2)]]
T1_JH = txt("झांसी", FB64, (1400, 350))
T1_CAP = txt("1854 — अंग्रेज़ी राज में मिला लिया", F40, (1400, 640))
T1_RANI = txt("रानी लक्ष्मीबाई", FB60, (1200, 790))
T1_DAMO = txt("दामोदर राव", FB60, (1620, 790))
T1_DAMO2 = txt("(दत्तक पुत्र)", F40, (1620, 855))
T1_LINK = mk(lambda d: d.line([(1395, 790), (1475, 790)], fill=255, width=5))
T1_WARIS = txt("वारिस", FB64, (1620, 950))
T1_STRIKE = [(1520, 975), (1720, 925)]
SEAL_T = 5.6

def shot1(t, dur):
    cv = PAPER.copy()
    comp(cv, DOC, (60, 40, 25), 0.25 * P(t, 0, 0.8), dx=14, dy=16)
    comp(cv, DOC, (242, 230, 200), P(t, 0, 0.8))
    comp(cv, T1_TITLE, INK, 1, (P(t, 0.6, 1.8), "lr"))
    comp(cv, T1_SUBEN, INK, 0.8, (P(t, 1.4, 2.2), "lr"))
    for i, s in enumerate(SCRIB):
        comp(cv, s, INK, 0.55, (P(t, 1.8 + i * 0.35, 2.4 + i * 0.35), "lr", 0.05))
    comp(cv, T1_SIGN, INK, 0.9, (P(t, 4.6, 5.4), "lr"))
    shx = shy = 0.0
    if t > SEAL_T:
        k = P(t, SEAL_T, SEAL_T + 0.22); r = 82 * (1 + 0.6 * (1 - k))
        sx, sy = 340, 820
        seal = mk(lambda d: d.polygon(star(sx, sy, r, r * 0.9, 14), fill=255))
        ring = mk(lambda d: d.ellipse([sx - r * 0.7, sy - r * 0.7, sx + r * 0.7, sy + r * 0.7], outline=255, width=6))
        comp(cv, seal, (128, 22, 18), k)
        comp(cv, ring, (88, 14, 10), k * 0.8)
        comp(cv, txt("E.I.C.", ImageFont.truetype(FD + "georgiab.ttf", max(10, int(r * 0.42))), (sx, sy)), (88, 14, 10), k)
        if t < SEAL_T + 0.5:
            amp = 6 * (1 - lin(t, SEAL_T + 0.2, SEAL_T + 0.5)) * (t > SEAL_T + 0.18)
            shx, shy = amp * math.sin(t * 90), amp * math.cos(t * 77)
    for nb in NB:
        comp(cv, nb, INK, 0.35 * P(t, 0.8, 2.0))
    comp(cv, REG_FILL, (200, 182, 140), 0.6 * P(t, 0.8, 1.8))
    comp(cv, REG_FILL, RED, 0.62, (P(t, 6.0, 8.2), "rad", 0.2))
    comp(cv, REG_LINE, INK, P(t, 0.8, 2.0))
    comp(cv, T1_JH, INK, P(t, 1.2, 2.0))
    comp(cv, T1_CAP, INK, 1, (P(t, 7.6, 8.8), "lr"))
    comp(cv, T1_RANI, INK, 1, (P(t, 8.4, 9.6), "lr"))
    comp(cv, T1_LINK, INK, 0.6, (P(t, 9.6, 10.0), "lr"))
    comp(cv, T1_DAMO, INK, 1, (P(t, 9.8, 10.8), "lr"))
    comp(cv, T1_DAMO2, INK, 0.75, (P(t, 10.4, 11.0), "lr"))
    comp(cv, T1_WARIS, INK, 1, (P(t, 11.4, 12.2), "lr"))
    if t > 12.6:
        comp(cv, mk(lambda d: ppoly(d, T1_STRIKE, P(t, 12.6, 13.1), 12)), RED)
    fx = lerp(760, 1160, P(t, 6.0, 9.0))
    return cv, 1.08, fx, 540, shx, shy

# ================================================================ SHOT 2: quote
def _band(d):
    rng = random.Random(9)
    top = [(x, 330 + 14 * math.sin(x / 70) + rng.uniform(-9, 9)) for x in range(60, 1861, 15)]
    bot = [(x, 770 + 16 * math.sin(x / 55 + 1) + rng.uniform(-9, 9)) for x in range(1860, 59, -15)]
    d.polygon([(30, 560)] + top + [(1890, 540)] + bot, fill=255)
BAND = mk(_band)
T2_A = txt("मैं अपनी झांसी", FB110, (1300, 460))
T2_B = txt("नहीं दूँगी !", FB130, (1300, 625))
T2_C = txt("— रानी लक्ष्मीबाई", F44, (1520, 860))

def shot2(t, dur):
    cv = PAPER.copy()
    comp(cv, BAND, RED, 0.9, (P(t, 0.1, 1.1), "lr", 0.08))
    fig = mk(lambda d: rani_stand(d, 520, 960, 1.05, t))
    comp(cv, fig, INK, 1, (P(t, 0.5, 2.0), "bt", 0.2))
    comp(cv, T2_A, PALE, 1, (P(t, 3.1, 4.3), "lr"))
    comp(cv, T2_B, PALE, 1, (P(t, 4.4, 5.6), "lr"))
    comp(cv, T2_C, INK, 1, (P(t, 5.6, 6.4), "lr"))
    return cv, lerp(1.0, 1.1, lin(t, 0, dur)), 900, 560, 0, 0

# ================================================================ MAP (shots 3, 4)
C = (820, 560)
def rx(y): return 1420 + 60 * math.sin(y / 160)
RIVER_PTS = [(rx(y), y) for y in range(-60, 1141, 20)]
RIVER = mk(lambda d: d.line(RIVER_PTS, fill=255, width=86, joint="curve"))
BANKS = mk(lambda d: (d.line([(x - 44, y) for x, y in RIVER_PTS], fill=255, width=3),
                      d.line([(x + 44, y) for x, y in RIVER_PTS], fill=255, width=3)))
def _city_pts(r=250):
    rng = random.Random(5); pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48; rr = r + 18 * math.sin(5 * a + 1) + rng.uniform(-8, 8)
        pts.append((C[0] + rr * math.cos(a), C[1] + rr * math.sin(a) * 0.85))
    return pts
CITY = _city_pts()
CITY_FILL = mk(lambda d: d.polygon(CITY, fill=255))
CITY_LINE = mk(lambda d: d.line(CITY + [CITY[0]], fill=255, width=7, joint="curve"))
def _streets(d):
    rng = random.Random(8)
    for _ in range(14):
        a = rng.uniform(0, 2 * math.pi); r1, r2 = rng.uniform(30, 90), rng.uniform(150, 230)
        d.line([(C[0] + r1 * math.cos(a), C[1] + r1 * math.sin(a) * 0.85),
                (C[0] + r2 * math.cos(a + 0.2), C[1] + r2 * math.sin(a + 0.2) * 0.85)], fill=255, width=2)
STREETS = mk(_streets)
FORTP = (720, 470)
FORT_STAR = mk(lambda d: d.polygon(star(*FORTP, 88, 58, 8, 0.2), fill=255))
def _hach(d):
    rng = random.Random(21); n = 0
    while n < 60:
        x, y = rng.uniform(60, 1860), rng.uniform(60, 1020)
        if math.hypot((x - C[0]) / 300, (y - C[1]) / 260) < 1.15 or abs(x - rx(y)) < 80: continue
        for k in range(3):
            d.line([(x + k * 9, y), (x + k * 9 + 4, y - 12)], fill=255, width=2)
        n += 1
HACH = mk(_hach)
def _compass(d):
    x, y = 140, 930
    d.polygon([(x, y - 70), (x - 16, y), (x, y - 12), (x + 16, y)], fill=255)
    d.ellipse([x - 40, y - 52, x + 40, y + 28], outline=255, width=3)
COMPASS = mk(_compass)
T_N = txt("उ", F40, (140, 840))
T_CITY = txt("झांसी शहर", F44, (840, 705))
T_FORT = txt("किला", F40, (720, 590))
T_RIVER = txt("बेतवा नदी", F44, (1580, 930))
RX_, RY_ = 400, 340
def ring_pt(a, rx_=RX_, ry_=RY_): return (C[0] + rx_ * math.cos(a), C[1] + ry_ * math.sin(a))
CAMPS = mk(lambda d: [d.rectangle([ring_pt(math.radians(a), 450, 390)[0] - 10 + j * 26,
                                   ring_pt(math.radians(a), 450, 390)[1] - 8,
                                   ring_pt(math.radians(a), 450, 390)[0] + 8 + j * 26,
                                   ring_pt(math.radians(a), 450, 390)[1] + 8], fill=255)
                      for a in range(0, 360, 36) for j in range(2)])
def _dashes(p):
    def f(d):
        a0 = -math.pi / 2; n = int(60 * p)
        for i in range(n):
            if i % 2 == 0:
                a1, a2 = a0 + 2 * math.pi * i / 60, a0 + 2 * math.pi * (i + 1) / 60
                d.line([ring_pt(a1), ring_pt(a2)], fill=255, width=8)
    return mk(f)
DASH_FULL = _dashes(1.0)
T3_TITLE = txt("घेरा  •  मार्च 1858", FB60, (110, 100), "lm")
T3_ROSE = txt("सर ह्यू रोज़ की सेना", FB60 if False else F44, (330, 990))
T3_RANI = txt("रानी लक्ष्मीबाई", F44, (945, 425))
BATT = [math.radians(a) for a in (150, 200, 245, 295, 335, 30, 100)]

def make_fire(t0, t1, gap, seed):
    rng = random.Random(seed); ev = []; t = t0
    while t < t1:
        ev.append((t, rng.randrange(len(BATT)), rng.uniform(-0.25, 0.25))); t += rng.uniform(*gap)
    return ev
FIRE3 = make_fire(6.0, DURS[3] + XF, (0.5, 0.9), 4)
FIRE4 = make_fire(0.3, 4.2, (0.9, 1.5), 5)

def draw_fire(cv, t, events):
    shake = 0.0
    for t0, bi, jit in events:
        dt = t - t0
        if dt < 0 or dt > 3.2: continue
        a = BATT[bi]; b = ring_pt(a); tg = ring_pt(a + jit * 0.3, 255, 215)
        if dt < 0.18:
            comp(cv, mk(lambda d: d.polygon(star(*b, 34 * (1 - dt / 0.18) + 10, 10, 6, t0), fill=255)), (255, 228, 150))
        blob(cv, b[0], b[1], lerp(16, 54, min(dt / 2.2, 1)), SMOKE, 0.5 * (1 - min(dt / 2.2, 1)))
        if dt < 0.45:
            u = dt / 0.45; ctrl = ((b[0] + tg[0]) / 2, (b[1] + tg[1]) / 2 - 90)
            pts = bez(b, ctrl, tg, 30); n = int(u * 30)
            comp(cv, mk(lambda d: [d.ellipse([pts[j][0] - 4, pts[j][1] - 4, pts[j][0] + 4, pts[j][1] + 4], fill=255)
                                   for j in range(max(0, n - 6), n + 1)]), INK, 0.8)
        else:
            di = dt - 0.45
            blob(cv, tg[0], tg[1], 24, (40, 25, 15), 0.35)
            if di < 0.16:
                comp(cv, mk(lambda d: d.polygon(star(*tg, 40 * (1 - di / 0.16) + 12, 12, 7, t0 * 3), fill=255)), (255, 200, 110))
                shake = max(shake, 4 * (1 - di / 0.16))
            blob(cv, tg[0], tg[1] - di * 14, lerp(24, 80, min(di / 2.5, 1)), SMOKE, 0.55 * (1 - min(di / 2.5, 1)))
    return shake

def map_base(cv, k=1.0):
    comp(cv, HACH, INK, 0.35 * k)
    comp(cv, RIVER, (104, 126, 132), 0.75 * k)
    comp(cv, BANKS, INK, 0.5 * k)
    comp(cv, CITY_FILL, (205, 184, 146), 0.7 * k)
    comp(cv, STREETS, INK, 0.3 * k)
    comp(cv, CITY_LINE, INK, k)
    comp(cv, FORT_STAR, INK, k)
    comp(cv, COMPASS, INK, 0.7 * k); comp(cv, T_N, INK, 0.7 * k)
    comp(cv, T_CITY, INK, 0.8 * k); comp(cv, T_FORT, PALE, k); comp(cv, T_RIVER, INK, 0.8 * k)

def scorch(cv, t_global_start, upto_events):
    pass

def shot3(t, dur):
    cv = PAPER.copy()
    map_base(cv, P(t, 0, 1.2))
    comp(cv, T3_TITLE, INK, 1, (P(t, 0.4, 1.4), "lr"))
    comp(cv, CAMPS, RED, P(t, 1.6, 2.8))
    p = P(t, 2.0, 6.0)
    comp(cv, DASH_FULL if p >= 1 else _dashes(p), RED, 0.9)
    comp(cv, T3_ROSE, RED, 1, (P(t, 3.2, 4.2), "lr"))
    sh = draw_fire(cv, t, FIRE3)
    if t > 8.0:
        comp(cv, mk(lambda d: flag(d, FORTP[0] - 5, FORTP[1] - 130, 1.0, t)), SAFF, P(t, 8.0, 8.6))
        comp(cv, mk(lambda d: d.line([(FORTP[0] - 5, FORTP[1] - 135), (FORTP[0] - 5, FORTP[1] - 30)], fill=255, width=5)), INK, P(t, 8.0, 8.6))
        pulse = 0.5 + 0.5 * math.sin(t * 4)
        comp(cv, mk(lambda d: d.ellipse([FORTP[0] - 120, FORTP[1] - 105, FORTP[0] + 120, FORTP[1] + 105], outline=255, width=5)),
             SAFF, P(t, 8.4, 9.0) * (0.4 + 0.5 * pulse))
        comp(cv, T3_RANI, INK, 1, (P(t, 9.0, 10.0), "lr"))
    z = lerp(1.0, 1.12, lin(t, 0, dur))
    return cv, z, 860, 560, sh * math.sin(t * 80), sh * math.cos(t * 67)

# ================================================================ SHOT 4: Tatya Tope / Betwa
TT_PATH = bez((1900, 40), (1760, 120), (1550, 350), 60)
T4_TT = txt("तात्या टोपे", FB60, (1730, 440))
T4_TT2 = txt("~20,000 सैनिक", F40, (1730, 505))
T4_LOSS = txt("बेतवा की लड़ाई  •  1 अप्रैल 1858", F44, (1560, 640))
T4_X = mk(lambda d: (d.line([(1505, 320), (1575, 400)], fill=255, width=16), d.line([(1575, 320), (1505, 400)], fill=255, width=16)))
BR_PATH = bez((1150, 470), (1330, 330), (1480, 380), 40)
RET_PATH = bez((1580, 320), (1700, 200), (1830, 110), 40)

def shot4(t, dur):
    cv = PAPER.copy()
    map_base(cv)
    comp(cv, T3_TITLE, INK, 1 - P(t, 0, 0.6))
    comp(cv, CAMPS, RED); comp(cv, DASH_FULL, RED, 0.9)
    comp(cv, T3_ROSE, RED)
    comp(cv, mk(lambda d: flag(d, FORTP[0] - 5, FORTP[1] - 130, 1.0, t + 20)), SAFF)
    comp(cv, mk(lambda d: d.line([(FORTP[0] - 5, FORTP[1] - 135), (FORTP[0] - 5, FORTP[1] - 30)], fill=255, width=5)), INK)
    sh = draw_fire(cv, t, FIRE4)
    fade = P(t, 6.0, 7.0)
    acol = lerpc(SAFF, (150, 140, 128), fade)
    p = P(t, 0.6, 4.0)
    comp(cv, mk(lambda d: arrowhead(d, ppoly(d, TT_PATH, p, 30), 48)), acol, 1 - 0.4 * fade)
    comp(cv, T4_TT, (150, 70, 10), 1, (P(t, 1.2, 2.2), "lr"))
    comp(cv, T4_TT2, INK, 0.85, (P(t, 2.2, 3.0), "lr"))
    pb = P(t, 4.0, 5.2)
    if pb > 0:
        comp(cv, mk(lambda d: arrowhead(d, ppoly(d, BR_PATH, pb, 22), 40)), RED, 0.9)
    if 4.9 < t < 6.8:
        rng = random.Random(int(t * 12))
        for _ in range(3):
            x, y = 1530 + rng.uniform(-60, 60), 360 + rng.uniform(-50, 50)
            comp(cv, mk(lambda d: d.polygon(star(x, y, rng.uniform(18, 34), 8, 6, rng.random()), fill=255)), (255, 214, 140), 0.9)
            blob(cv, x, y, 36, SMOKE, 0.25)
    comp(cv, T4_X, RED, 1, (P(t, 6.3, 6.9), "lr"))
    comp(cv, T4_LOSS, INK, 1, (P(t, 7.0, 8.0), "lr"))
    pr = P(t, 7.3, 9.6)
    if pr > 0:
        def ret(d):
            pts = ppoly(d, RET_PATH, pr, 1)
            if pts:
                for j in range(0, len(pts) - 1, 2): d.line([pts[j], pts[j + 1]], fill=255, width=8)
                arrowhead(d, pts, 30)
        comp(cv, mk(ret), (120, 110, 100), 0.9)
    fx = lerp(860, 1360, P(t, 0.0, 2.6)); fy = lerp(560, 420, P(t, 0.0, 2.6))
    return cv, lerp(1.12, 1.15, lin(t, 0, dur)), fx, fy, sh * math.sin(t * 80), sh * math.cos(t * 67)

# ================================================================ SHOT 5: breach
WALL_TOP = 380
def _wall(d):
    d.rectangle([0, WALL_TOP, W, H], fill=255)
    x = 0
    while x < W:
        d.rectangle([x, WALL_TOP - 46, x + 60, WALL_TOP], fill=255); x += 96
WALL = mk(_wall)
def _bricks(d):
    rng = random.Random(4); y = WALL_TOP + 40; row = 0
    while y < H:
        d.line([(0, y), (W, y + rng.uniform(-3, 3))], fill=255, width=3)
        x = (row % 2) * 70
        while x < W:
            d.line([(x, y), (x, y + 52)], fill=255, width=3); x += 140 + rng.uniform(-15, 15)
        y += 52; row += 1
BRICKS = mk(_bricks)
CRACK = [(1010, 380), (990, 450), (1035, 520), (1005, 600), (1060, 680), (1030, 760), (1075, 860), (1050, 960)]
def _hole(d):
    rng = random.Random(6); pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40; r = 1 + rng.uniform(-0.18, 0.18)
        pts.append((1040 + 150 * r * math.cos(a), 560 + 230 * r * math.sin(a)))
    pts = [(x, max(y, WALL_TOP - 50)) for x, y in pts]
    d.polygon(pts, fill=255)
HOLE = mk(_hole)
def _rubble(d):
    rng = random.Random(12)
    pts = [(0, H)] + [(x, 975 + rng.uniform(-14, 14) + (35 if 850 < x < 1250 else 0) * -1) for x in range(0, W + 1, 25)] + [(W, H)]
    d.polygon(pts, fill=255)
RUBBLE = mk(_rubble)
DEBRIS = [(random.Random(i).uniform(900, 1180), random.Random(i + 99).uniform(380, 700),
           random.Random(i + 7).uniform(-160, 160), random.Random(i + 3).uniform(-220, 40),
           random.Random(i + 5).uniform(8, 22)) for i in range(45)]
T5_DATE = txt("3 अप्रैल 1858", FB60, (250, 200), "lm")
BREACH_T = 3.0

def shot5(t, dur):
    cv = PAPER.copy()
    cv[:WALL_TOP + 20] *= 1 - 0.55 * (1 - GY[:WALL_TOP + 20] * 2.5).clip(0, 1)
    for i in range(6):
        sx = (i * 380 + t * 40) % (W + 400) - 200
        blob(cv, sx, 140 + 60 * math.sin(i), 180, (90, 82, 76), 0.35)
    comp(cv, T5_DATE, PALE, 1, (P(t, 0.3, 1.3), "lr"))
    comp(cv, WALL, (128, 98, 68))
    comp(cv, BRICKS, (70, 50, 34), 0.55)
    shx = shy = 0.0
    pc = P(t, 0.9, 2.7)
    if pc > 0 and t < BREACH_T + 0.3:
        comp(cv, mk(lambda d: ppoly(d, CRACK, pc, 7)), (30, 20, 12))
        if t < 2.8:
            a = 2.5 * pc; shx, shy = a * math.sin(t * 70), a * math.cos(t * 53)
    if t >= BREACH_T:
        k = P(t, BREACH_T, BREACH_T + 0.25)
        comp(cv, HOLE, (34, 20, 12), k)
        glow = 0.45 + 0.15 * math.sin(t * 17) + 0.1 * math.sin(t * 29)
        blob(cv, 1040, 600, 180, (240, 120, 40), glow * k)
        rng = random.Random(int(t * FPS))
        def flames(d):
            for _ in range(14):
                x = 1040 + rng.uniform(-110, 110); y = 760 + rng.uniform(-40, 60); hgt = rng.uniform(90, 260)
                d.polygon([(x - 26, y), (x + rng.uniform(-30, 30), y - hgt), (x + 26, y)], fill=255)
        comp(cv, mk(flames), (232, 110, 30), 0.85 * k)
        comp(cv, mk(flames), (255, 210, 110), 0.6 * k)
        dt = t - BREACH_T
        if dt < 2.2:
            def deb(d):
                for x, y, vx, vy, s in DEBRIS:
                    px, py = x + vx * dt, y + vy * dt + 0.5 * 900 * dt * dt
                    if py < H: d.rectangle([px, py, px + s, py + s * 0.8], fill=255)
            comp(cv, mk(deb), (60, 42, 28))
        for j in range(5):
            blob(cv, 1000 + j * 25, 420 - dt * 40 - j * 50, 120 + dt * 20, (70, 64, 60), max(0, 0.4 - 0.04 * j) * k)
        if dt < 0.6:
            a = 12 * (1 - dt / 0.6); shx, shy = a * math.sin(t * 90), a * math.cos(t * 71)
    comp(cv, RUBBLE, (40, 28, 20))
    if t > 3.6:
        def troops(d):
            for i in range(8):
                x = 1960 + i * 115 - 135 * (t - 3.6)
                if x < 1150: continue
                soldier(d, x, 1015 + (i % 2) * 18, 1.0 + (i % 2) * 0.08, t * 1.8 + i * 0.3)
        comp(cv, mk(troops), (96, 22, 18))
    return cv, lerp(1.05, 1.12, lin(t, 0, dur)), 1000, 600, shx, shy

# ================================================================ SHOT 6: night escape
NIGHT = PAPER * np.array([0.15, 0.17, 0.25], np.float32) + GY * np.array([10, 8, 6], np.float32)
MOON = (900, 600)
MOON_D = mk(lambda d: d.ellipse([MOON[0] - 250, MOON[1] - 250, MOON[0] + 250, MOON[1] + 250], fill=255))
CRATERS = [(MOON[0] + random.Random(i).uniform(-170, 170), MOON[1] + random.Random(i + 50).uniform(-170, 170),
            random.Random(i + 9).uniform(16, 54)) for i in range(9)]
STARS = [(random.Random(i).uniform(0, W), random.Random(i + 300).uniform(0, 560), random.Random(i + 600).random()) for i in range(90)]
FORT6 = mk(lambda d: fort(d, 1660, 820, 0.5))
def _ground6(d):
    pts = [(0, H)] + [(x, 845 + 14 * math.sin(x / 140) + 7 * math.sin(x / 37)) for x in range(0, W + 1, 20)] + [(W, H)]
    d.polygon(pts, fill=255)
GROUND6 = mk(_ground6)
T6_DATE = txt("4 अप्रैल 1858  •  रात", FB60, (110, 100), "lm")
GALLOP = 2.3
def horse_x6(t): return lerp(1600, 140, lin(t, 1.2, 10.8) ** 1.05)

def shot6(t, dur):
    cv = NIGHT.copy()
    for x, y, r in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 3 + r * 20)
        comp_a(cv, np.full((3, 3), 0.5 + 0.4 * tw, np.float32), int(x), int(y), PALE)
    blob(cv, *MOON, 380, (190, 186, 170), 0.22)
    comp(cv, MOON_D, (228, 220, 194))
    for x, y, r in CRATERS: blob(cv, x, y, r, (170, 160, 140), 0.25)
    fl = 0.38 + 0.08 * math.sin(t * 9) + 0.05 * math.sin(t * 23)
    blob(cv, 1660, 690, 260, (230, 110, 40), fl)
    comp(cv, FORT6, NIGHTSIL)
    comp(cv, GROUND6, NIGHTSIL)
    comp(cv, T6_DATE, PALE, 1, (P(t, 0.3, 1.3), "lr"))
    hx = horse_x6(t); ph = (t * GALLOP) % 1.0
    if t > 1.0:
        for j in range(6):
            dt = (t * 3.3 + j / 6) % 1.0
            bx = horse_x6(t - dt * 0.9) + 60
            if t - dt * 0.9 > 1.2:
                blob(cv, bx, 840 - dt * 30, lerp(16, 54, dt), (90, 86, 80), 0.3 * (1 - dt))
        comp(cv, mk(lambda d: horse(d, hx, 698, 1.0, ph, t)), NIGHTSIL)
    fx = lerp(960, hx if t > 1.2 else 1600, 0.35)
    return cv, lerp(1.04, 1.1, lin(t, 0, dur)), fx, 600, 0, 0

# ================================================================ SHOT 7: dawn + title
SKY7 = PAPER * (np.array([0.50, 0.40, 0.38], np.float32) + GY * np.array([0.62, 0.42, 0.22], np.float32))
def _ground7(d):
    pts = [(0, H)] + [(x, 800 + 10 * math.sin(x / 120) + 5 * math.sin(x / 31)) for x in range(0, W + 1, 20)] + [(W, H)]
    d.polygon(pts, fill=255)
GROUND7 = mk(_ground7)
SUN = mk(lambda d: d.ellipse([960 - 150, 800 - 150, 960 + 150, 800 + 150], fill=255))
T7_TITLE = txt("झांसी की रानी", FB140, (960, 300))
T7_SUB = txt("भाग 1  •  घेरा", F56, (960, 425))
T7_END = txt("कहानी जारी है…", F44, (960, 980))

def shot7(t, dur):
    cv = SKY7.copy()
    blob(cv, 960, 790, 380, (236, 150, 80), 0.5)
    comp(cv, SUN, (210, 88, 46))
    comp(cv, GROUND7, (24, 16, 14))
    k = lin(t, 0.0, 7.5)
    s = lerp(0.48, 0.2, k); hx = lerp(1550, 1040, k ** 0.9)
    comp(cv, mk(lambda d: horse(d, hx, 800 - 150 * s, s, (t * GALLOP) % 1, t)), (24, 16, 14), 1 - P(t, 7.0, 8.5))
    comp(cv, T7_TITLE, (44, 22, 16), 1, (P(t, 3.2, 4.6), "lr"))
    comp(cv, T7_SUB, (44, 22, 16), 1, (P(t, 4.6, 5.6), "lr"))
    comp(cv, T7_END, PALE, 1, (P(t, 6.6, 7.6), "lr"))
    fo = P(t, dur - 1.4, dur - 0.1)
    if fo > 0: cv *= 1 - fo
    return cv, lerp(1.0, 1.06, lin(t, 0, dur)), 960, 540, 0, 0

SHOTS = [shot0, shot1, shot2, shot3, shot4, shot5, shot6, shot7]

def render(T):
    i = max(j for j in range(len(SHOTS)) if STARTS[j] <= T + 1e-9)
    t = T - STARTS[i]
    img = finalize(*SHOTS[i](t, DURS[i]))
    if i > 0 and t < XF:
        prev = finalize(*SHOTS[i - 1](T - STARTS[i - 1], DURS[i - 1]))
        img = Image.blend(prev, img, ease(t / XF))
    return img

# ================================================================ AUDIO
def build_audio(path):
    N = int(TOTAL * SR) + SR
    mus = np.zeros(N, np.float32)
    def add(sig, t0, gain=1.0):
        i = int(t0 * SR)
        if i >= N or i < 0: return
        j = min(N, i + len(sig)); mus[i:j] += sig[:j - i] * gain
    tt = lambda d: np.arange(int(d * SR), dtype=np.float32) / SR
    def lpn(d, cut, seed):
        n = np.random.default_rng(seed).normal(0, 1, int(d * SR))
        F = np.fft.rfft(n); f = np.fft.rfftfreq(len(n), 1 / SR); F /= 1 + (f / cut) ** 4
        s = np.fft.irfft(F, len(n)).astype(np.float32); return s / (np.abs(s).max() + 1e-9)
    def norm(s): return (s / (np.abs(s).max() + 1e-9)).astype(np.float32)
    def pluck(f, d=3.4):
        t = tt(d); s = np.zeros_like(t)
        for k in range(1, 14):
            s += (1 / k ** 0.8) * np.sin(2 * np.pi * f * k * t * (1 + 0.0006 * k)) * np.exp(-t * (0.55 + 0.2 * k))
        return norm(s * (1 - np.exp(-t * 300)))
    def drum():
        t = tt(0.7); f = 46 + 80 * np.exp(-t * 16); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
        return norm(s + 0.35 * lpn(0.7, 900, 1) * np.exp(-t * 30))
    def boom(seed, d=2.6):
        t = tt(d)
        return norm(lpn(d, 260, seed) * np.exp(-t * 2.6) + 0.9 * np.sin(2 * np.pi * 40 * t) * np.exp(-t * 3.2)
                    + 0.5 * lpn(d, 4000, seed + 1) * np.exp(-t * 35))
    def thud():
        t = tt(0.45); return norm(np.sin(2 * np.pi * 85 * t) * np.exp(-t * 18) + 0.5 * lpn(0.45, 2000, 3) * np.exp(-t * 45))
    def hoof(seed):
        t = tt(0.18); return norm(np.sin(2 * np.pi * 130 * t) * np.exp(-t * 40) + 0.6 * lpn(0.18, 2500, seed) * np.exp(-t * 90))
    def shot_(seed):
        t = tt(0.35); return norm(lpn(0.35, 5000, seed) * np.exp(-t * 40))
    # tanpura drone (Pa Sa Sa Sa) through whole film
    pl = {f: pluck(f) for f in (110.0, 146.83, 73.42)}
    t = 0.0
    while t < TOTAL:
        for j, f in enumerate((110.0, 146.83, 146.83, 73.42)):
            add(pl[f], t + j * 0.7, 0.06)
        t += 2.9
    # dark pad with arc
    T = np.arange(N, dtype=np.float32) / SR
    S3, S6, S7 = STARTS[3], STARTS[6], STARTS[7]
    env = np.interp(T, [0, 2, S3, STARTS[5] + DURS[5], S6 + 2, S7 + 3, TOTAL - 1.5, TOTAL],
                    [0, 0.035, 0.045, 0.08, 0.04, 0.07, 0.05, 0]).astype(np.float32)
    pad = sum(np.sin(2 * np.pi * f * T + ph) * a for f, ph, a in
              [(73.42, 0, 1), (110, 1, 0.7), (146.83, 2, 0.5), (174.61, 3, 0.35)]) * (1 + 0.25 * np.sin(2 * np.pi * 0.11 * T))
    mus += (pad * env).astype(np.float32)
    # nagada battle drums: shot3 start -> shot5 end
    dr = drum(); a, b = STARTS[3] + 1.0, STARTS[5] + DURS[5]
    pat = [1, 0, 0.55, 0, 0.8, 0.45, 0.6, 0.35]; t = a; i = 0
    while t < b:
        g = pat[i % 8] * lerp(0.12, 0.38, (t - a) / (b - a))
        if g > 0: add(dr, t, g)
        t += 0.3125; i += 1
    # sfx
    add(thud(), STARTS[1] + SEAL_T + 0.15, 0.5)
    for k, (t0, bi, _) in enumerate(FIRE3):
        add(boom(10 + k), STARTS[3] + t0, 0.42); add(boom(200 + k, 1.5), STARTS[3] + t0 + 0.45, 0.2)
    for k, (t0, bi, _) in enumerate(FIRE4):
        add(boom(400 + k), STARTS[4] + t0, 0.3)
    for k in range(10):
        add(shot_(500 + k), STARTS[4] + 4.9 + k * 0.17 + (k % 3) * 0.05, 0.18)
    for k in range(14):
        add(lpn(0.12, 3500, 600 + k) * np.exp(-tt(0.12) * 30), STARTS[5] + 0.9 + k * 0.13, 0.25)
    add(boom(700, 3.5), STARTS[5] + BREACH_T, 0.7)
    add(lpn(3.0, 160, 701) * np.exp(-tt(3.0) * 1.2), STARTS[5] + BREACH_T, 0.35)
    rng = random.Random(3)
    for k in range(16):
        add(shot_(800 + k), STARTS[5] + 4.4 + rng.uniform(0, 4.5), 0.14)
    # hooves synced to gallop phase
    for c in range(int(1.2 * GALLOP), int(10.8 * GALLOP) + 1):
        for off, g in ((0.0, 0.3), (0.12, 0.22), (0.26, 0.35)):
            tc = (c + off) / GALLOP
            if 1.2 <= tc <= 10.8: add(hoof(900 + c), STARTS[6] + tc, g)
    for c in range(0, int(7 * GALLOP)):
        for off in (0.0, 0.12, 0.26):
            add(hoof(950 + c), STARTS[7] + (c + off) / GALLOP, 0.08 * (1 - c / (7 * GALLOP)))
    wind = lpn(DURS[6] + DURS[7], 380, 77) * (0.6 + 0.4 * np.sin(np.arange(int((DURS[6] + DURS[7]) * SR)) / SR * 0.7))
    add(wind, STARTS[6], 0.06)
    add(boom(990, 4.0), STARTS[7] + 3.2, 0.5)
    fade = np.clip((TOTAL - T) / 1.5, 0, 1); mus *= fade
    mus = mus / (np.abs(mus).max() + 1e-9) * 0.55
    st = (np.stack([mus, mus], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

def srt(path):
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    with open(path, "w", encoding="utf-8") as f:
        for i, (line, st, l, a) in enumerate(zip(LINES, STARTS, LEAD, AUD)):
            f.write(f"{i + 1}\n{ts(st + l)} --> {ts(st + l + a)}\n{line}\n\n")

if __name__ == "__main__":
    print("durations", [round(d, 2) for d in DURS], "total", round(TOTAL, 2), flush=True)
    if PREVIEW:
        for s in PREVIEW.split(","):
            render(float(s)).resize((960, 540)).save(os.path.join(WORK, f"prev_{float(s):06.2f}.png"))
        sys.exit(0)
    build_audio(os.path.join(WORK, "music.wav"))
    srt(os.path.join(WORK, "narration.srt"))
    with open(os.path.join(WORK, "timing.txt"), "w") as f:
        f.write(" ".join(f"{s + l:.3f}" for s, l in zip(STARTS, LEAD)))
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", OUTVID]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for fi in range(n):
        proc.stdin.write(render(fi / FPS).tobytes())
        if fi % 120 == 0: print(f"frame {fi}/{n}", flush=True)
    proc.stdin.close(); sys.exit(proc.wait())
