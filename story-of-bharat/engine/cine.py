"""Cinematic helpers (size-agnostic, uses core W/H): big text, skies, embers, fire, silhouettes, film grade, whoosh."""
import math, random
import numpy as np
from PIL import Image, ImageFilter, ImageFont
from core import *  # noqa

CX, CY = W // 2, H // 2
GOLD = (255, 196, 90); EMBER = (255, 120, 40); BLOOD = (200, 30, 24); CREAM = (250, 238, 214); DARK = (8, 6, 6)
PINK = (255, 150, 190)

_fc = {}
def HF(size, kind="black"):
    key = (size, kind)
    if key not in _fc:
        f = {"black": "seguibl.ttf", "bold": "segoeuib.ttf", "serif": "georgiab.ttf", "ital": "georgiai.ttf"}[kind]
        _fc[key] = ImageFont.truetype(FD + f, size)
    return _fc[key]

def T(cv, text, y, t, t0, size=120, col=CREAM, kind="black", x=None, dur=None, pop=True, alpha=1.0):
    """big text with pop-in + soft shadow; dur = visible time before fade-out"""
    if t < t0: return
    k = ease((t - t0) / 0.22)
    a = k if dur is None else k * (1 - ease((t - t0 - dur) / 0.25))
    a *= alpha
    if a <= 0.01: return
    s = int(size * ((1.3 - 0.3 * k) if pop else 1))
    lay = txt(text, HF(s, kind), (CX if x is None else x, y))
    comp(cv, lay, (0, 0, 0), 0.55 * a, dx=6, dy=8)
    comp(cv, lay, col, a)

def sky(top, bot, mid=None):
    cv = np.empty((H, W, 3), np.float32)
    if mid is None:
        cv[:] = np.array(top, np.float32) * (1 - GY) + np.array(bot, np.float32) * GY
    else:
        g = GY; a = np.clip(1 - g * 2, 0, 1); b = np.clip(g * 2 - 1, 0, 1); m = 1 - a - b
        cv[:] = np.array(top, np.float32) * a + np.array(mid, np.float32) * m + np.array(bot, np.float32) * b
    return cv

_re = random.Random(7)
EMB = [(_re.uniform(0, W), _re.uniform(0.6, 1.6), _re.uniform(0, 10), _re.uniform(2, 6)) for _ in range(70)]
def embers(cv, t, k=1.0, y0=H, col=EMBER):
    for x0, sp, ph, r in EMB:
        u = ((t * sp * 0.18 + ph / 10) % 1.0)
        y = y0 - u * (y0 + 100); x = x0 + math.sin(t * 1.3 + ph) * 40
        a = k * (1 - u) * (0.5 + 0.5 * math.sin(t * 6 + ph))
        blob(cv, x, y, r * 2, col, a * 0.9)

_rd = random.Random(3)
DUST = [(_rd.uniform(0, W), _rd.uniform(0, H), _rd.uniform(0.3, 1), _rd.uniform(0, 6)) for _ in range(60)]
def dust(cv, t, k=0.5, col=(255, 230, 190)):
    for x, y, d, ph in DUST:
        blob(cv, (x + t * 18 * d) % W, (y - t * 8 * d) % H, 6, col, k * (0.3 + 0.3 * math.sin(t + ph)))

_rs = random.Random(21)
STARS2 = [(_rs.uniform(0, W), _rs.uniform(0, H), _rs.random()) for _ in range(220)]
def stars(cv, t, k=1.0, col=CREAM):
    for x, y, r in STARS2:
        tw = (0.35 + 0.4 * math.sin(t * 2 + r * 30)) * k
        comp_a(cv, np.full((2 + int(r * 2), 2 + int(r * 2)), tw, np.float32), int(x), int(y), col)

def flame(cv, cx, cy, s, t, k=1.0, seed=0):
    """procedural fire: blurred tongues in 3 heat layers + glow"""
    if k <= 0: return
    blob(cv, cx, cy - 90 * s, 380 * s, (255, 110, 30), 0.35 * k)
    rng = random.Random(seed)
    tongues = [(rng.uniform(-1, 1), rng.uniform(0.6, 1.0), rng.uniform(0, 6)) for _ in range(9)]
    for scale, col, a in ((1.0, (230, 70, 20), 0.9), (0.72, (255, 160, 40), 0.95), (0.42, (255, 240, 190), 1.0)):
        def f(d):
            for ox, hh, ph in tongues:
                fl = 0.75 + 0.25 * math.sin(t * 9 + ph) + 0.12 * math.sin(t * 17 + ph * 2)
                bx = cx + ox * 80 * s * scale; h = 330 * s * scale * hh * fl; w = 70 * s * scale
                sway = math.sin(t * 5 + ph) * 26 * s
                d.polygon([(bx - w, cy), (bx - w * 0.5, cy - h * 0.45), (bx + sway, cy - h), (bx + w * 0.5, cy - h * 0.45), (bx + w, cy)], fill=255)
            d.ellipse([cx - 110 * s * scale, cy - 60 * s * scale, cx + 110 * s * scale, cy + 30 * s * scale], fill=255)
        L = mk(f)
        if L is None: continue
        L.a = np.asarray(Image.fromarray(L.a).filter(ImageFilter.GaussianBlur(max(1, 10 * s))))
        comp(cv, L, col, a * k)

def diya(d, cx, cy, s):
    d.chord([cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 40 * s], 0, 180, fill=255)
    d.polygon([(cx + 55 * s, cy - 5 * s), (cx + 95 * s, cy - 22 * s), (cx + 60 * s, cy + 10 * s)], fill=255)

def B(p, q): return [min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1])]

# ---------------------------------------------------------------- silhouettes (origin = feet, face +1 right / -1 left)
def person(d, x, y, s, face=1, female=False, arm=0.0, crown=False, fill=255):
    S = lambda a, b: (x + a * s * face, y + b * s)
    if female:
        d.polygon([S(-55, 0), S(60, 0), S(24, -150), S(-20, -150)], fill=fill)
        d.polygon([S(-24, -150), S(24, -150), S(20, -235), S(-20, -235)], fill=fill)
        d.ellipse(B(S(-19, -280), S(19, -238)), fill=fill)
        d.polygon([S(-22, -272), S(-60, -150), S(-50, -60), S(-26, -150)], fill=fill)
    else:
        d.polygon([S(-30, 0), S(-8, 0), S(-4, -120), S(4, -120), S(10, 0), S(32, 0), S(24, -140), S(-24, -140)], fill=fill)
        d.polygon([S(-28, -140), S(28, -140), S(24, -240), S(-24, -240)], fill=fill)
        d.ellipse(B(S(-20, -288), S(20, -244)), fill=fill)
        d.ellipse(B(S(-24, -300), S(24, -266)), fill=fill)
        if crown: d.polygon([S(-22, -296), S(22, -296), S(14, -330), S(0, -318), S(-14, -330)], fill=fill)
    ax = 60 + arm * 40; ay = -150 - arm * 70
    d.line([S(14, -228), S(ax, ay)], fill=fill, width=int(16 * s))

def seated(d, x, y, s, face=1, female=False, fill=255):
    S = lambda a, b: (x + a * s * face, y + b * s)
    d.ellipse(B(S(-70, -40), S(70, 8)), fill=fill)
    d.polygon([S(-34, -20), S(34, -20), S(26, -130), S(-26, -130)], fill=fill)
    d.ellipse(B(S(-19, -176), S(19, -134)), fill=fill)
    if female: d.polygon([S(-20, -170), S(-50, -60), S(-26, -120)], fill=fill)
    else: d.ellipse(B(S(-23, -186), S(23, -154)), fill=fill)

def priest(d, x, y, s, fill=255):
    S = lambda a, b: (x + a * s, y + b * s)
    d.ellipse(B(S(-90, -40), S(90, 10)), fill=fill)
    d.polygon([S(-60, -20), S(60, -20), S(35, -170), S(-35, -170)], fill=fill)
    d.ellipse(B(S(-24, -222), S(24, -172)), fill=fill)
    d.polygon([S(-6, -222), S(6, -222), S(0, -246)], fill=fill)

def mandap(d, cx, y, s, fill=255):
    """four pillars + canopy, ground at y"""
    S = lambda a, b: (cx + a * s, y + b * s)
    for px in (-330, -250, 250, 330):
        d.rectangle(B(S(px - 14, -480), S(px + 14, 0)), fill=fill)
        d.rectangle(B(S(px - 26, -30), S(px + 26, 0)), fill=fill)
    d.polygon([S(-400, -470), S(400, -470), S(360, -520), S(0, -600), S(-360, -520)], fill=fill)
    for k in range(-6, 7):
        d.ellipse(B(S(k * 55 - 14, -470), S(k * 55 + 14, -420)), fill=fill)

class CineFilm(Film):
    """Film + vignette, film grain, warm grade"""
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = (1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2, 0, 1))[..., None]
        self.grain = [np.repeat(np.repeat(np.random.default_rng(i).normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32), 2, 0), 2, 1) for i in range(6)]
    def render(self, T_):
        a = np.asarray(super().render(T_), np.float32) * self.vig
        a += self.grain[int(T_ * FPS) % 6]
        a *= np.array([1.03, 1.0, 0.94], np.float32)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def whoosh(m, t0, gain=0.25, d=0.6):
    n = m.lpn(d, 2500, int(t0 * 100) % 100000, hp=300); T_ = m.tt(d)
    m.add(n * np.sin(np.pi * np.clip(T_ / d, 0, 1)) ** 2, max(0.0, t0 - d * 0.5), gain)
