"""Reel 08 test: Kalighat-style jointed puppet, baal Hanuman flying to the Sun (5 s, 9:16).
Run with .venv-cine python (needs skia-python). Output: out/puppet_test.mp4 + out/puppet_test_frame.jpg
Everything is drawn in code (free, no AI images). Parts rotate on joints like a puppet."""
import math, os, subprocess
import numpy as np
import skia

W, H, FPS, DUR = 1080, 1920, 30, 5.0
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

# ---------- Kalighat palette: cream paper, bold ink, ochre/indigo/red, edge shading
INK = (38, 24, 18)
PAPER = (238, 226, 198)
SKIN, SKIN_D = (222, 112, 58), (150, 52, 26)
MUZ, MUZ_D = (246, 216, 176), (196, 140, 100)
GOLD, GOLD_D = (228, 178, 62), (150, 100, 24)
DHOTI, DHOTI_D = (240, 198, 74), (170, 112, 34)
SASH, SASH_D = (46, 86, 152), (20, 40, 92)
RED = (196, 40, 40)
CLOUD, CLOUD_D = (232, 236, 238), (96, 120, 160)


def col(rgb, a=255):
    return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(a))


def darker(rgb, f=0.78):
    return tuple(int(c * f) for c in rgb)


def fill(cv, path, rgb, a=255):
    cv.drawPath(path, skia.Paint(Color=col(rgb, a), AntiAlias=True))


def shade(cv, path, rgb, width=40, sigma=11, a=150):
    """Kalighat look: darker tone hugging the inside of the outline, fading to the middle."""
    cv.save()
    cv.clipPath(path, skia.ClipOp.kIntersect, True)
    cv.drawPath(path, skia.Paint(Color=col(rgb, a), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                 StrokeWidth=width,
                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma)))
    cv.restore()


def ink(cv, path, w=6.0, rgb=INK, seed=1, a=255):
    """Brush outline with a slight hand-drawn wobble."""
    cv.drawPath(path, skia.Paint(Color=col(rgb, a), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                 StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                                 StrokeJoin=skia.Paint.kRound_Join,
                                 PathEffect=skia.DiscretePathEffect.Make(9.0, 0.9, seed)))


def part(cv, path, base, dark, w=6.0, seed=1):
    fill(cv, path, base)
    shade(cv, path, dark, width=46, a=175)
    ink(cv, path, w, seed=seed)


def oval(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def capsule(L, r0, r1):
    """Tapered limb segment from (0,0) to (L,0)."""
    p = skia.Path()
    p.moveTo(0, -r0)
    p.lineTo(L, -r1)
    p.arcTo(skia.Rect(L - r1, -r1, L + r1, r1), -90, 180, False)
    p.lineTo(0, r0)
    p.arcTo(skia.Rect(-r0, -r0, r0, r0), 90, 180, False)
    p.close()
    return p


def ribbon(pts, w0, w1):
    """Closed strip around a centre line (for the flowing sash)."""
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[min(i + 1, n - 1)]
        x1, y1 = pts[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = w0 + (w1 - w0) * i / (n - 1)
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
    p = skia.Path()
    p.moveTo(*left[0])
    for q in left[1:]:
        p.lineTo(*q)
    for q in reversed(right):
        p.lineTo(*q)
    p.close()
    return p


# ---------- puppet parts (local coords: body faces +x, y points down)
def limb(cv, x, y, a1, L1, a2, L2, r, base, seed, end="hand"):
    dark = darker(base, 0.62)
    cv.save()
    cv.translate(x, y)
    cv.rotate(a1)
    part(cv, capsule(L1, r, r * 0.86), base, dark, seed=seed)
    cv.translate(L1, 0)
    cv.rotate(a2)
    part(cv, capsule(L2, r * 0.86, r * 0.74), base, dark, seed=seed + 1)
    band = skia.Path()
    band.addRRect(skia.RRect.MakeRectXY(skia.Rect(L2 - 22, -r * 0.95, L2 - 10, r * 0.95), 4, 4))
    part(cv, band, GOLD, GOLD_D, w=3.5, seed=seed + 2)
    if end == "hand":
        part(cv, oval(L2 + r * 0.55, 0, r * 1.05, r * 0.95), base, dark, seed=seed + 3)
    else:
        part(cv, oval(L2 + r * 0.2, r * 0.7, r * 0.8, r * 1.35), base, dark, seed=seed + 3)
    cv.restore()


def tail(cv, t):
    s = math.sin(t * 2.6)
    p = skia.Path()
    p.moveTo(-95, -18)
    p.cubicTo(-190, -60 + 22 * s, -235, -195 + 26 * s, -160, -250 + 16 * s)
    p.cubicTo(-118, -282 + 10 * s, -78, -240 + 8 * s, -112, -214 + 6 * s)
    for w, c in ((26, INK), (16, SKIN)):
        cv.drawPath(p, skia.Paint(Color=col(c), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                  StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                                  PathEffect=skia.DiscretePathEffect.Make(9.0, 0.7, 7)))


def sash(cv, t):
    pts = []
    for i in range(24):
        u = i / 23
        x = 40 - 330 * u
        y = -40 - 70 * u + 30 * u * math.sin(6.0 * u - 7.0 * t)
        pts.append((x, y))
    part(cv, ribbon(pts, 24, 34), SASH, SASH_D, w=5, seed=11)


def head(cv, t):
    blink = any(a <= t <= a + 0.14 for a in (2.4, 4.3))
    cv.save()
    cv.translate(95, -38)
    cv.rotate(4 * math.sin(t * 2.0))
    part(cv, oval(-2, -56, 19, 23), SKIN, SKIN_D, seed=21)                       # ear
    part(cv, oval(44, -62, 74, 68), SKIN, SKIN_D, seed=22)                       # head
    # crown (mukut): three tiers, tilted back
    cv.save()
    cv.translate(46, -122)
    cv.rotate(-6)
    for i, (w, h) in enumerate(((96, 26), (70, 24), (44, 22))):
        tier = skia.Path()
        y0 = -i * 22
        tier.moveTo(-w / 2, y0)
        tier.lineTo(w / 2, y0)
        tier.lineTo(w / 2 - 8, y0 - h)
        tier.lineTo(-w / 2 + 8, y0 - h)
        tier.close()
        part(cv, tier, GOLD, GOLD_D, w=4, seed=30 + i)
        part(cv, oval(0, y0 - h / 2, 5, 5), RED, darker(RED), w=2.5, seed=40 + i)
    tip = skia.Path()
    tip.moveTo(-10, -66)
    tip.lineTo(10, -66)
    tip.lineTo(0, -92)
    tip.close()
    part(cv, tip, GOLD, GOLD_D, w=4, seed=44)
    cv.restore()
    part(cv, oval(96, -36, 46, 37), MUZ, MUZ_D, seed=23)                         # muzzle
    fill(cv, oval(70, -44, 16, 10), RED, 70)                                     # cheek
    # Kalighat eye: long almond, heavy lid line
    eye = skia.Path()
    ey = 0.12 if blink else 1.0
    eye.moveTo(48, -80)
    eye.cubicTo(62, -80 - 16 * ey, 88, -80 - 16 * ey, 100, -82)
    eye.cubicTo(88, -80 + 10 * ey, 62, -80 + 10 * ey, 48, -80)
    eye.close()
    fill(cv, eye, (250, 246, 236))
    if not blink:
        cv.save()
        cv.clipPath(eye, skia.ClipOp.kIntersect, True)
        fill(cv, oval(84, -82, 9, 9), INK)
        cv.restore()
    ink(cv, eye, 5, seed=24)
    brow = skia.Path()
    brow.moveTo(42, -96)
    brow.cubicTo(58, -108, 80, -108, 94, -98)
    ink(cv, brow, 5, seed=25)
    tilak = skia.Path()
    tilak.moveTo(100, -103)
    tilak.lineTo(103, -93)
    ink(cv, tilak, 6, rgb=RED, seed=26)
    fill(cv, oval(132, -50, 6, 4), INK)                                          # nose
    smile = skia.Path()
    smile.moveTo(100, -14)
    smile.cubicTo(112, -6, 126, -10, 134, -22)
    ink(cv, smile, 4.5, seed=27)
    cv.restore()


def hanuman(cv, t, arm=None, arm_behind=False):
    """arm = (a1, a2) override for the near (reaching) arm; arm_behind draws it under the head."""
    w = 3.0
    # far side (darker, behind the body)
    limb(cv, 55, -42, -38 + 10 * math.sin(t * w + 1.5), 72, -8, 66, 19, darker(SKIN), 101)
    limb(cv, -70, 16, 182 + 12 * math.sin(t * 3.2 + 2.0), 78, 34 + 12 * math.sin(t * 3.2 + 3), 72, 21,
         darker(SKIN), 111, end="foot")
    tail(cv, t)
    sash(cv, t)
    # torso, belly, dhoti
    part(cv, oval(0, 0, 106, 68), SKIN, SKIN_D, seed=51)
    part(cv, oval(24, 30, 66, 28), MUZ, MUZ_D, w=4, seed=52)
    dh = oval(-62, 12, 58, 60)
    part(cv, dh, DHOTI, DHOTI_D, seed=53)
    for k in range(3):
        fold = skia.Path()
        fold.moveTo(-100 + 18 * k, -20)
        fold.cubicTo(-90 + 18 * k, 10, -95 + 18 * k, 40, -80 + 18 * k, 60)
        ink(cv, fold, 3, seed=54 + k, a=170)
    belt = skia.Path()
    belt.moveTo(-10, -52)
    belt.cubicTo(-2, -10, -4, 30, -14, 66)
    ink(cv, belt, 9, rgb=GOLD, seed=58)
    neck = skia.Path()
    neck.moveTo(62, -64)
    neck.cubicTo(96, -40, 104, -10, 92, 10)
    ink(cv, neck, 8, rgb=GOLD, seed=59)
    # near side
    limb(cv, -80, 26, 166 + 12 * math.sin(t * 3.2), 80, 30 + 15 * math.sin(t * 3.2 + 1), 74, 23,
         SKIN, 121, end="foot")
    a1, a2 = arm or (-4, -12)
    near_arm = lambda: limb(cv, 62, 4, a1 + 9 * math.sin(t * w), 76, a2 + 8 * math.sin(t * w + 0.8), 70, 21, SKIN, 131)
    if arm_behind:
        near_arm()
    head(cv, t)
    if not arm_behind:
        near_arm()


# ---------- scene
def sun(cv, t, cx=790, cy=420):
    glow = skia.Paint(Color=col((250, 170, 60), 110), AntiAlias=True,
                      MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 70))
    cv.drawCircle(cx, cy, 250 + 10 * math.sin(t * 2), glow)
    for i in range(18):
        a = math.radians(i * 20 + t * 9)
        R = 250 + 16 * math.sin(t * 3 + i)
        p = skia.Path()
        for k, (rr, da) in enumerate(((150, -8), (R * 0.82, -4), (R, 0), (R * 0.82, 4), (150, 8))):
            q = a + math.radians(da)
            (p.moveTo if k == 0 else p.lineTo)(cx + rr * math.cos(q), cy + rr * math.sin(q))
        p.close()
        part(cv, p, (240, 150, 44) if i % 2 else (222, 74, 40), (170, 60, 20), w=4, seed=200 + i)
    disc = skia.Path()
    disc.addCircle(cx, cy, 160)
    cv.drawPath(disc, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        skia.Point(cx - 30, cy - 30), 190, [col((255, 226, 120)), col((236, 110, 40))])))
    shade(cv, disc, (180, 50, 20), width=50, sigma=16, a=170)
    ink(cv, disc, 7, seed=230)
    # Surya's calm face (closed eyes, smile)
    for dx in (-52, 52):
        e = skia.Path()
        e.moveTo(cx + dx - 28, cy - 18)
        e.cubicTo(cx + dx - 10, cy - 2, cx + dx + 10, cy - 2, cx + dx + 28, cy - 18)
        ink(cv, e, 6, seed=231)
    m = skia.Path()
    m.moveTo(cx - 40, cy + 52)
    m.cubicTo(cx - 14, cy + 78, cx + 14, cy + 78, cx + 40, cy + 52)
    ink(cv, m, 6, seed=232)
    fill(cv, oval(cx, cy - 66, 9, 13), RED)


def cloud(cv, x, y, s, seed):
    p = skia.Path()
    for dx, dy, r in ((0, 0, 60), (70, -24, 72), (150, 0, 58), (60, 26, 56), (-50, 18, 42), (200, 22, 40)):
        q = skia.Path()
        q.addCircle(x + dx * s, y + dy * s, r * s)
        p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
    part(cv, p, CLOUD, CLOUD_D, w=5, seed=seed)
    for k in range(0):
        sw = skia.Path()
        cx, cy = x + (40 + 80 * k) * s, y - 6 * s
        sw.moveTo(cx - 24 * s, cy)
        sw.cubicTo(cx - 24 * s, cy - 26 * s, cx + 20 * s, cy - 26 * s, cx + 18 * s, cy)
        ink(cv, sw, 3.5, rgb=CLOUD_D, seed=seed + 5 + k)


def paper_image():
    rng = np.random.default_rng(3)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array(PAPER, np.float32)[None, None, :] * np.ones((H, W, 1), np.float32)
    grain = rng.normal(0, 5, (H // 4, W // 4)).astype(np.float32)
    grain = np.kron(grain, np.ones((4, 4), np.float32))[:H, :W]
    base += grain[..., None] + rng.normal(0, 2.5, (H, W, 1))
    warm = np.exp(-(((x - 840) / 700) ** 2 + ((y - 430) / 700) ** 2))[..., None]
    base = base * (1 - 0.10 * warm) + np.array((255, 214, 150), np.float32) * 0.10 * warm
    vig = (((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.75)) ** 2)[..., None]
    base *= 1 - 0.38 * np.clip(vig, 0, 1)
    rgba = np.dstack([np.clip(base, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)


def ease(u):
    return u * u * (3 - 2 * u)


def frame(cv, t, bg):
    cv.drawImage(bg, 0, 0)
    cv.save()
    s = 1.0 + 0.05 * t / DUR                              # slow camera push
    cv.translate(W / 2, H / 2)
    cv.scale(s, s)
    cv.translate(-W / 2, -H / 2)
    sun(cv, t)
    cloud(cv, 140 - 14 * t, 760, 1.0, 300)
    cloud(cv, 760 - 10 * t, 1560, 0.85, 320)
    u = ease(t / DUR)
    hx, hy = 520 + 90 * u, 1300 - 140 * u + 14 * math.sin(t * 3)
    cv.save()
    cv.translate(hx, hy)
    cv.rotate(-18 + 3 * math.sin(t * 2.2))
    cv.scale(1.45, 1.45)
    hanuman(cv, t)
    cv.restore()
    cloud(cv, 980 - 22 * t, 1120, 0.7, 340)               # foreground cloud for depth
    cv.restore()


def main():
    bg = paper_image()
    surf = skia.Surface(W, H)
    mp4 = os.path.join(OUT, "puppet_test.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-crf", "18", mp4], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        with surf as cv:
            frame(cv, t, bg)
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        ff.stdin.write(arr.tobytes())
        if i == int(2.0 * FPS):
            from PIL import Image
            Image.fromarray(arr[..., :3]).save(os.path.join(OUT, "puppet_test_frame.jpg"), quality=90)
    ff.stdin.close()
    ff.wait()
    print("wrote", mp4)


if __name__ == "__main__":
    main()
