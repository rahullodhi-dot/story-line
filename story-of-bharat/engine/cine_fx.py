"""Cinematic effects ported from github.com/Moh4696/cinematic-skill (MIT) to our PIL/numpy engine.

What is here:
  Words      - when a word is spoken inside a line (word-synced hits), voiced-time aware
  Spline/Cam - smooth camera glide through keys (zoom, focus x, focus y)
  spotlight  - dim everything except one hero region
  stamp      - rubber stamp that slams down with overshoot, worn ink, returns a camera shake
  pen        - hand-drawn red pen mark revealed as it is drawn: ellipse | underline | strike | arrow
  highlight  - yellow marker swipe (multiply blend)
  counter    - number that rolls up to its value
  red_string - sagging red string between two pins
  shake      - decaying camera shake
  sfx_*      - synthesized sound effects for the Mixer (stamp, pencil, marker, ticks, pin)

All drawing works on our float canvas `cv` (H, W, 3) and uses core W/H, so it works for 16:9 and 9:16.
"""
import bisect, math, os, re, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from core import *  # noqa

RED_INK = (170, 26, 22)
HILITE = (255, 214, 64)


def ease_out_cubic(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def ramp(t, t0, dur):
    return max(0.0, min(1.0, (t - t0) / dur)) if dur > 0 else float(t >= t0)


# ---------------------------------------------------------------- word timing
def _voiced_curve(path, hop=0.01):
    """cumulative voiced time (s) per 10 ms frame of a wav, so pauses do not shift word times"""
    with wave.open(path, "rb") as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    dt = {2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dt).astype(np.float32).reshape(-1, ch).mean(1)
    k = int(sr * hop); m = len(x) // k
    rms = np.sqrt((x[:m * k].reshape(m, k) ** 2).mean(1) + 1e-9)
    voiced = rms > max(rms.max() * 0.06, 1e-6)
    return np.concatenate([[0.0], np.cumsum(voiced) * hop]), hop


class Words:
    """W(i, word) = local time inside shot i when `word` is spoken; G(i, word) = global film time.
    Uses the letter share of the line, spread over voiced audio only (pauses are skipped)."""

    def __init__(self, lines, audio_dir):
        self.lines, self.dir, self.film, self._c = lines, audio_dir, None, {}

    def bind(self, film):
        self.film = film; return self

    def _off(self, i, word, nth):
        text = self.lines[i]; low = text.lower(); idx, s = -1, 0
        for _ in range(nth + 1):
            idx = low.find(word.lower(), s); s = idx + 1
            if idx < 0: raise ValueError(f"{word!r} not in line {i}: {text!r}")
        share = len(re.sub(r"[^a-z]", "", low[:idx])) / max(1, len(re.sub(r"[^a-z]", "", low)))
        if i not in self._c: self._c[i] = _voiced_curve(os.path.join(self.dir, f"line{i:02d}.wav"))
        cum, hop = self._c[i]
        j = int(np.searchsorted(cum, share * cum[-1]))
        return j * hop + 0.03

    def W(self, i, word, nth=0):
        return self.film.lead[i] + self._off(i, word, nth)

    def G(self, i, word, nth=0):
        return self.film.starts[i] + self.W(i, word, nth)


# ---------------------------------------------------------------- camera
class Spline:
    """Monotone cubic (Fritsch-Carlson) through (t, v) keys: smooth, no overshoot."""

    def __init__(self, keys):
        keys = sorted(keys); self.t = [k[0] for k in keys]; self.v = [k[1] for k in keys]
        n = len(keys)
        d = [(self.v[i + 1] - self.v[i]) / max(1e-9, self.t[i + 1] - self.t[i]) for i in range(n - 1)]
        m = [0.0] * n
        if n > 1: m[0], m[-1] = d[0], d[-1]
        for i in range(1, n - 1): m[i] = 0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2
        for i in range(n - 1):
            if d[i] == 0: m[i] = m[i + 1] = 0.0; continue
            a, b = m[i] / d[i], m[i + 1] / d[i]; s = a * a + b * b
            if s > 9: k = 3 / math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]
        self.m = m

    def __call__(self, t):
        T = self.t
        if t <= T[0]: return self.v[0]
        if t >= T[-1]: return self.v[-1]
        i = bisect.bisect_right(T, t) - 1; h = T[i + 1] - T[i]; u = (t - T[i]) / h
        return ((2 * u ** 3 - 3 * u ** 2 + 1) * self.v[i] + (u ** 3 - 2 * u ** 2 + u) * h * self.m[i]
                + (-2 * u ** 3 + 3 * u ** 2) * self.v[i + 1] + (u ** 3 - u ** 2) * h * self.m[i + 1])


class Cam:
    """Cam([(t, zoom, fx, fy), ...])(t) -> (zoom, fx, fy) for core.finalize"""

    def __init__(self, keys):
        self.z = Spline([(k[0], k[1]) for k in keys]); self.x = Spline([(k[0], k[2]) for k in keys])
        self.y = Spline([(k[0], k[3]) for k in keys])

    def __call__(self, t): return self.z(t), self.x(t), self.y(t)


def shake(t, t0, amp=14, dur=0.35):
    """(shx, shy) decaying camera shake after t0"""
    if t < t0 or t > t0 + dur: return 0.0, 0.0
    k = 1 - (t - t0) / dur
    return amp * k * math.sin((t - t0) * 70), amp * 0.6 * k * math.cos((t - t0) * 53)


# ---------------------------------------------------------------- spotlight
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)


def spotlight(cv, x, y, r, strength=0.55, soft=0.7):
    """dim the frame outside a soft circle (x, y, radius r); strength 0..1"""
    if strength <= 0.005: return
    d = np.hypot(_XX - x, _YY - y)
    inside = np.clip(1 - (d - r) / (r * soft), 0, 1)
    inside = inside * inside * (3 - 2 * inside)
    cv *= (1 - strength * (1 - inside))[..., None]


# ---------------------------------------------------------------- worn ink
def _wear_tex(seed=5, w=1024, h=1024):
    rng = np.random.default_rng(seed)
    big = np.asarray(Image.fromarray((rng.random((h // 16, w // 16)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    fine = rng.random((h, w)).astype(np.float32)
    m = 0.7 * big + 0.3 * fine
    return np.clip((m - 0.18) / 0.12, 0, 1)  # 1 = keep ink, 0 = worn gap


WEAR = _wear_tex()


def wear(a, seed=0, amount=1.0):
    """multiply an alpha layer (uint8 or float, any size up to 1024) by worn-ink mask; amount 0..1"""
    h, w = a.shape; ox = (seed * 137) % max(1, 1024 - w) if w < 1024 else 0; oy = (seed * 71) % max(1, 1024 - h) if h < 1024 else 0
    m = WEAR[oy:oy + h, ox:ox + w]
    if m.shape != a.shape: m = np.asarray(Image.fromarray((WEAR * 255).astype(np.uint8)).resize((w, h)), np.float32) / 255
    return a.astype(np.float32) * (1 - amount * (1 - m))


# ---------------------------------------------------------------- stamp
_sc = {}
_fc = {}


def _font(size, kind="black"):
    key = (size, kind)
    if key not in _fc:
        f = {"black": "seguibl.ttf", "bold": "segoeuib.ttf", "serif": "georgiab.ttf", "impact": "impact.ttf"}[kind]
        _fc[key] = ImageFont.truetype(FD + f, size)
    return _fc[key]


def _stamp_layer(text, size, rot, kind):
    key = (text, size, rot, kind)
    if key not in _sc:
        f = _font(size, kind)
        bb = f.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad = int(size * 0.42); bw = int(size * 0.09)
        Wd, Hd = tw + 2 * pad, int(th + 2 * pad * 0.8)
        im = Image.new("L", (Wd + 40, Hd + 40), 0); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 20, 20 + Wd, 20 + Hd], radius=int(size * 0.14), outline=255, width=bw)
        d.text((20 + Wd / 2, 20 + Hd / 2), text, font=f, fill=255, anchor="mm")
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        a = wear(np.asarray(im), seed=len(text))
        _sc[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _sc[key]


def stamp(cv, text, x, y, t, t0, size=120, rot=8, col=RED_INK, kind="impact", alpha=0.92, dur=None):
    """rubber stamp slams at t0 (scale 1.7 -> 1 in 0.14 s). Pair with shake(t, t0 + 0.1)."""
    u = ramp(t, t0, 0.14)
    if u <= 0: return
    a = alpha * min(1, u * 3)
    if dur is not None: a *= 1 - ease((t - t0 - dur) / 0.25)
    if a <= 0.01: return
    base = _stamp_layer(text, size, rot, kind)
    s = 1.7 - 0.7 * ease_out_cubic(u)
    im = base if s < 1.001 else base.resize((int(base.width * s), int(base.height * s)), Image.BILINEAR)
    arr = np.asarray(im, np.float32) * (a / 255)
    comp_a(cv, arr, int(x - im.width / 2), int(y - im.height / 2), col)


# ---------------------------------------------------------------- pen marks
def _pen_pts(kind, x, y, w, h, seed):
    rng = np.random.default_rng(seed)
    if kind == "ellipse":
        a0 = rng.uniform(-2.4, -1.8); ph = rng.uniform(0, 6); n = 90
        return [(x + math.cos(a0 + 2 * math.pi * 1.12 * i / n) * w / 2 * (1 + 0.035 * math.sin(3 * (a0 + 2 * math.pi * 1.12 * i / n) + ph) + 0.03 * i / n),
                 y + math.sin(a0 + 2 * math.pi * 1.12 * i / n) * h / 2 * (1 + 0.035 * math.sin(3 * (a0 + 2 * math.pi * 1.12 * i / n) + ph) + 0.03 * i / n))
                for i in range(n + 1)]
    if kind == "underline":
        return bez((x - w / 2, y), (x, y + h * 0.3 + rng.uniform(-4, 4)), (x + w / 2, y + h * 0.1 - 6))
    if kind == "strike":
        return bez((x - w / 2, y + rng.uniform(-6, 6)), (x, y - h * 0.25), (x + w / 2, y + rng.uniform(-8, 8)))
    if kind == "arrow":
        return bez((x - w / 2, y), (x, y - h), (x + w / 2, y))
    raise ValueError(kind)


_pc = {}


def pen(cv, kind, x, y, w, h, t, t0, dur=0.6, width=12, seed=1, col=RED_INK, alpha=0.9, fade=None):
    """hand-drawn mark revealed over `dur` starting at t0; fade = seconds after t0 to fade out"""
    u = ease_out_cubic(ramp(t, t0, dur))
    if u <= 0: return
    a = alpha if fade is None else alpha * (1 - ease((t - t0 - fade) / 0.3))
    if a <= 0.01: return
    key = (kind, x, y, w, h, seed)
    if key not in _pc: _pc[key] = _pen_pts(kind, x, y, w, h, seed)
    pts = _pc[key]

    def f(d):
        out = ppoly(d, pts, u, width)
        if kind == "arrow" and u > 0.92: arrowhead(d, out, width * 3.2)
    comp(cv, mk(f), col, a)


def highlight(cv, x0, x1, y, hgt, t, t0, dur=0.35, alpha=0.62, col=HILITE):
    """yellow marker swipe from x0 to x1 centred on y (multiply blend, keeps text readable)"""
    u = ease_out_cubic(ramp(t, t0, dur))
    if u <= 0: return
    xe = int(x0 + (x1 - x0) * u); ya, yb = int(y - hgt / 2), int(y + hgt / 2)
    xa, xb = max(0, int(x0)), min(W, xe); ya, yb = max(0, ya), min(H, yb)
    if xb <= xa or yb <= ya: return
    reg = cv[ya:yb, xa:xb]
    mul = 1 - alpha * (1 - np.asarray(col, np.float32) / 255)
    reg *= mul


# ---------------------------------------------------------------- counter
def counter(cv, value, x, y, t, t0, dur=1.3, size=200, col=(250, 238, 214), prefix="", suffix="", start=0,
            kind="black", caption=None, cap_size=None, worn=0.2):
    """number that rolls from start to value with ease-out; optional caption under it"""
    a = ramp(t, t0, 0.3)
    if a <= 0: return
    v = int(round(start + (value - start) * ease_out_cubic(ramp(t, t0, dur))))
    lay = txt(f"{prefix}{v:,}{suffix}", _font(size, kind), (x, y))
    if lay is None: return
    comp(cv, lay, (0, 0, 0), 0.5 * a, dx=6, dy=10)
    if worn: lay = Lay(np.clip(wear(lay.a, seed=3, amount=worn), 0, 255), lay.x, lay.y)
    comp(cv, lay, col, a)
    if caption:
        ca = ramp(t, t0 + dur * 0.6, 0.4)
        comp(cv, txt(caption, _font(cap_size or int(size * 0.24), "bold"), (x, y + size * 0.75)), col, 0.85 * ca)


# ---------------------------------------------------------------- red string
def red_string(cv, a, b, t, t0, dur=1.0, sag=0.08, width=7, col=RED_INK, pins=True, fade=None):
    """red string from pin a to pin b with a little sag, drawn over `dur`"""
    u = ease_out_cubic(ramp(t, t0, dur))
    if u <= 0: return
    al = 1.0 if fade is None else 1 - ease((t - t0 - fade) / 0.4)
    if al <= 0.01: return
    L = math.dist(a, b); mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + L * sag * 2)
    pts = bez(a, mid, b, 50)
    comp(cv, mk(lambda d: ppoly(d, [(px + 4, py + 6) for px, py in pts], u, width)), (0, 0, 0), 0.35 * al)
    comp(cv, mk(lambda d: ppoly(d, pts, u, width)), col, al)
    if pins:
        for k, p in enumerate((a, b)):
            if k == 1 and u < 0.98: continue
            blob(cv, p[0] + 3, p[1] + 5, 16, (0, 0, 0), 0.5 * al)
            comp(cv, mk(lambda d, p=p: d.ellipse([p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13], fill=255)), (176, 30, 26), al)
            blob(cv, p[0] - 4, p[1] - 4, 6, (255, 220, 210), 0.7 * al)


# ---------------------------------------------------------------- sound effects (add to a core.Mixer)
def sfx_stamp(m, t0, gain=0.6):
    """heavy rubber-stamp thud: low body + paper slap"""
    d = 0.6; T_ = m.tt(d)
    body = m.lpn(d, 180, int(t0 * 97) % 99991) * np.exp(-T_ * 14) + 0.8 * np.sin(2 * np.pi * 70 * T_) * np.exp(-T_ * 18)
    slap = m.lpn(d, 5000, int(t0 * 31) % 99991, hp=600) * np.exp(-T_ * 60)
    m.add(m.norm(body + 0.6 * slap), t0, gain)


def sfx_pencil(m, t0, dur=0.6, gain=0.12):
    """pen scratching across paper"""
    T_ = m.tt(dur); n = m.lpn(dur, 7000, int(t0 * 53) % 99991, hp=2200)
    env = (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * T_))) * np.sin(np.pi * np.clip(T_ / dur, 0, 1)) ** 0.5
    m.add(n * env, t0, gain)


def sfx_marker(m, t0, dur=0.35, gain=0.1):
    """felt marker swipe"""
    T_ = m.tt(dur); n = m.lpn(dur, 4500, int(t0 * 61) % 99991, hp=1200)
    m.add(n * np.sin(np.pi * np.clip(T_ / dur, 0, 1)), t0, gain)


def sfx_ticks(m, t0, dur=1.2, n=10, gain=0.12):
    """counter rolling: clicks that slow down"""
    for k in range(n):
        u = (k / max(1, n - 1)) ** 2
        m.add(m.crack(400 + k, 0.05), t0 + dur * u, gain * (1 - 0.4 * u))


def sfx_pin(m, t0, gain=0.15):
    m.add(m.crack(777, 0.08), t0, gain)
