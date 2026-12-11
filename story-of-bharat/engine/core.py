"""Shared drawing / compositing helpers for Story of Bharat renders (parchment + ink style)."""
import math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = int(os.environ.get("SOB_W", 1920)), int(os.environ.get("SOB_H", 1080)), 24, 44100
FD = "C:/Windows/Fonts/"
FFMPEG = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages",
                      "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe", "ffmpeg-9.0.2-full_build", "bin", "ffmpeg.exe")

INK = (48, 32, 22); RED = (150, 32, 26); SAFF = (214, 124, 36); PALE = (236, 224, 194)
SMOKE = (118, 108, 98); NIGHTSIL = (10, 10, 14); OCEAN_INK = (40, 70, 92)

def font(size, kind="serif_b"):
    files = {"serif_b": ("georgiab.ttf", 0), "serif": ("georgia.ttf", 0), "serif_i": ("georgiai.ttf", 0),
             "hi": ("Nirmala.ttc", 0), "hi_b": ("Nirmala.ttc", 1)}
    f, idx = files[kind]
    return ImageFont.truetype(FD + f, size, index=idx, layout_engine=ImageFont.Layout.RAQM)

def up(arr, w=W, h=H):
    return np.asarray(Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255

def make_paper(seed=3):
    rng = np.random.default_rng(seed)
    img = np.ones((H, W, 3), np.float32) * np.array([229, 212, 176], np.float32)
    img *= (0.88 + 0.14 * up(rng.random((18, 32))))[..., None]
    img *= (0.96 + 0.05 * up(rng.random((90, 160))))[..., None]
    img += rng.normal(0, 4, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
    return np.clip(img * v[..., None], 0, 255)

PAPER = make_paper()
GY = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
SPACE = PAPER * np.array([0.11, 0.13, 0.19], np.float32) + GY * np.array([6, 6, 10], np.float32)
_r = np.random.default_rng(11).normal(0, 1, 6000)
NZ = (np.convolve(_r, np.ones(40) / 40, mode="same") * 4).astype(np.float32)

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def P(t, a, b): return ease((t - a) / (b - a))
def lin(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def lerp(a, b, k): return a + (b - a) * k
def lerpc(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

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
    else:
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

def comp_rgb(cv, rgb, a, x, y):
    """rgb float (h,w,3), a float (h,w)"""
    h, w = a.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    aa = a[y0 - y:y1 - y, x0 - x:x1 - x][..., None]
    reg = cv[y0:y1, x0:x1]
    reg *= 1 - aa; reg += aa * rgb[y0 - y:y1 - y, x0 - x:x1 - x]

def comp(cv, lay, color, alpha=1.0, wp=None, dx=0, dy=0):
    if lay is None or alpha <= 0.002: return
    if wp is not None and wp[0] <= 0: return
    a = lay.a.astype(np.float32) * (alpha / 255)
    if wp is not None and wp[0] < 1: a *= wipe(a.shape, *wp)
    comp_a(cv, a, lay.x + int(dx), lay.y + int(dy), color)

def gdisc(r):
    s = int(r * 2.4); y, x = np.mgrid[-s:s + 1, -s:s + 1]
    return np.exp(-(x * x + y * y) / (2 * (r * 0.8) ** 2)).astype(np.float32)
DISCS = {r: gdisc(r) for r in (6, 8, 12, 16, 24, 36, 54, 80, 120, 180, 260, 380, 520)}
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

def ppoly(d, pts, p, width, fill=255):
    if p <= 0 or len(pts) < 2: return None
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

def label_box(cv, text, f, x, y, alpha=1.0, fg=INK, bg=(240, 228, 198), pad=16, anchor="mm", wp=None):
    """text on a parchment card with ink border"""
    if alpha <= 0.002: return
    lay = txt(text, f, (x, y), anchor)
    if lay is None: return
    x0, y0 = lay.x - pad, lay.y - pad; x1, y1 = lay.x + lay.a.shape[1] + pad, lay.y + lay.a.shape[0] + pad
    card = mk(lambda d: d.rectangle([x0, y0, x1, y1], fill=255))
    border = mk(lambda d: d.rectangle([x0, y0, x1, y1], outline=255, width=3))
    comp(cv, card, (40, 28, 18), 0.25 * alpha, dx=6, dy=7)
    comp(cv, card, bg, alpha * 0.96, wp)
    comp(cv, border, fg, alpha * 0.8, wp)
    comp(cv, lay, fg, alpha, wp)

# ---------------------------------------------------------------- timeline + render
class Film:
    def __init__(self, shots, audio_durs, lead=0.6, tail=0.7, first_lead=1.0, last_tail=2.5, xf=0.5):
        self.shots = shots
        self.lead = [first_lead] + [lead] * (len(shots) - 1)
        self.durs = [a + l + tail for a, l in zip(audio_durs, self.lead)]
        self.durs[-1] += last_tail
        self.starts = [sum(self.durs[:i]) for i in range(len(self.durs))]
        self.total = sum(self.durs); self.xf = xf; self.audio_durs = audio_durs

    def render(self, T):
        i = max(j for j in range(len(self.shots)) if self.starts[j] <= T + 1e-9)
        t = T - self.starts[i]
        img = finalize(*self.shots[i](t, self.durs[i]))
        if i > 0 and t < self.xf:
            prev = finalize(*self.shots[i - 1](T - self.starts[i - 1], self.durs[i - 1]))
            img = Image.blend(prev, img, ease(t / self.xf))
        return img

    def preview(self, times, path):
        ims = [self.render(t).resize((640, 360)) for t in times]
        cols = 2; rows = (len(ims) + 1) // 2
        sheet = Image.new("RGB", (640 * cols, 360 * rows))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
        sheet.save(path)

    def write_video(self, path):
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        n = int(self.total * FPS)
        for fi in range(n):
            proc.stdin.write(self.render(fi / FPS).tobytes())
            if fi % 240 == 0: print(f"frame {fi}/{n}", flush=True)
        proc.stdin.close(); assert proc.wait() == 0

    def mux(self, video, music_wav, audio_dir, out):
        ins = ["-i", video, "-i", music_wav]; fc = ""; labels = ""
        for i, (s, l) in enumerate(zip(self.starts, self.lead)):
            ins += ["-i", os.path.join(audio_dir, f"line{i:02d}.wav")]; ms = int((s + l) * 1000)
            fc += f"[{i + 2}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[n{i}];"; labels += f"[n{i}]"
        n = len(self.shots)
        fc += (f"{labels}amix=inputs={n}:normalize=0,volume=1.4,apad,asplit=2[v1][v2];"
               "[1:a]aformat=sample_rates=44100:channel_layouts=stereo[m];"
               "[m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[md];"
               "[md][v1]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
        subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])

    def srt(self, lines, path):
        def ts(x):
            ms = int(round(x * 1000)); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
        with open(path, "w", encoding="utf-8") as f:
            for i, (line, s, l, a) in enumerate(zip(lines, self.starts, self.lead, self.audio_durs)):
                f.write(f"{i + 1}\n{ts(s + l)} --> {ts(s + l + a)}\n{line}\n\n")

# ---------------------------------------------------------------- audio synth
class Mixer:
    def __init__(self, total):
        self.N = int(total * SR) + SR; self.buf = np.zeros(self.N, np.float32); self.total = total
    def add(self, sig, t0, gain=1.0):
        i = int(t0 * SR)
        if i >= self.N or i < 0: return
        j = min(self.N, i + len(sig)); self.buf[i:j] += sig[:j - i] * gain
    @staticmethod
    def tt(d): return np.arange(int(d * SR), dtype=np.float32) / SR
    @staticmethod
    def norm(s): return (s / (np.abs(s).max() + 1e-9)).astype(np.float32)
    def lpn(self, d, cut, seed, hp=0):
        n = np.random.default_rng(seed).normal(0, 1, int(d * SR))
        F = np.fft.rfft(n); f = np.fft.rfftfreq(len(n), 1 / SR); F /= 1 + (f / cut) ** 4
        if hp: F *= 1 - 1 / (1 + (f / hp) ** 4)
        return self.norm(np.fft.irfft(F, len(n)))
    def pluck(self, f, d=3.4):
        t = self.tt(d); s = np.zeros_like(t)
        for k in range(1, 14):
            s += (1 / k ** 0.8) * np.sin(2 * np.pi * f * k * t * (1 + 0.0006 * k)) * np.exp(-t * (0.55 + 0.2 * k))
        return self.norm(s * (1 - np.exp(-t * 300)))
    def boom(self, seed, d=2.6):
        t = self.tt(d)
        return self.norm(self.lpn(d, 260, seed) * np.exp(-t * 2.6) + 0.9 * np.sin(2 * np.pi * 40 * t) * np.exp(-t * 3.2)
                         + 0.5 * self.lpn(d, 4000, seed + 1) * np.exp(-t * 35))
    def crack(self, seed, d=0.5):
        t = self.tt(d); return self.norm(self.lpn(d, 6000, seed, hp=800) * np.exp(-t * 25))
    def chime(self, f=880, d=2.5):
        t = self.tt(d); return self.norm(sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.5 + k)) / k for k in (1, 2.76, 5.4)))
    def tanpura(self, t0, t1, gain=0.05, notes=(110.0, 146.83, 146.83, 73.42)):
        pl = {f: self.pluck(f) for f in set(notes)}; t = t0
        while t < t1:
            for j, f in enumerate(notes): self.add(pl[f], t + j * 0.7, gain)
            t += 2.9
    def pad(self, env_t, env_v, freqs=((73.42, 1), (110, .7), (146.83, .5), (174.61, .35))):
        T = np.arange(self.N, dtype=np.float32) / SR
        env = np.interp(T, env_t, env_v).astype(np.float32)
        p = sum(np.sin(2 * np.pi * f * T + i) * a for i, (f, a) in enumerate(freqs)) * (1 + 0.25 * np.sin(2 * np.pi * 0.11 * T))
        self.buf += (p * env).astype(np.float32)
    def track(self, path, t0, t1, src=0.0, fin=1.0, fout=2.0, gain=1.0):
        """place a section of a music file [src, src+(t1-t0)] at timeline t0..t1 with fades"""
        d = t1 - t0
        raw = subprocess.check_output([FFMPEG, "-v", "error", "-ss", str(src), "-t", str(d), "-i", path,
                                       "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
        s = np.frombuffer(raw, np.float32).copy()
        n = len(s); T = np.arange(n) / SR
        env = np.clip(T / max(fin, 1e-3), 0, 1) * np.clip((n / SR - T) / max(fout, 1e-3), 0, 1)
        self.add(s * env, t0, gain)

    def write(self, path, peak=0.55):
        T = np.arange(self.N, dtype=np.float32) / SR
        self.buf *= np.clip((self.total - T) / 1.5, 0, 1)
        m = self.buf / (np.abs(self.buf).max() + 1e-9) * peak
        st = (np.stack([m, m], 1) * 32767).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
