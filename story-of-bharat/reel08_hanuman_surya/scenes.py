"""Reel 08 step 2: all scenes in the Kalighat puppet style (drawn in code, free).
Run with .venv-cine python after build_audio.py.
Writes out/scenes_preview.mp4 (scenes + narration, no captions/music yet) and out/scenes_sheet.jpg."""
import json, math, os, subprocess, sys

import numpy as np
import skia
from PIL import Image as PImage, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from puppet_test import (INK, SKIN, SKIN_D, MUZ, MUZ_D, GOLD, GOLD_D, RED, PAPER, W, H,  # noqa: E402
                         col, darker, fill, shade, ink, part, oval, capsule, ribbon, limb, hanuman, sun, cloud,
                         paper_image, ease, frame as fly_frame)

FPS = 30
B, OUT = os.path.join(HERE, "build"), os.path.join(HERE, "out")
FONTS = "C:/Windows/Fonts"
CREAM = (250, 236, 200)
NIGHT = (30, 36, 74)
LS = skia.SamplingOptions(skia.FilterMode.kLinear)

# ---------- text (PIL + raqm, so Devanagari shapes correctly)
_TC = {}


def text_img(s, size, color=CREAM, font="georgiab.ttf", index=0, stroke=6, stroke_color=INK):
    key = (s, size, color, font, index, stroke, stroke_color)
    if key not in _TC:
        f = ImageFont.truetype(os.path.join(FONTS, font), size, index=index, layout_engine=ImageFont.Layout.RAQM)
        bb = ImageDraw.Draw(PImage.new("RGBA", (1, 1))).textbbox((0, 0), s, font=f, stroke_width=stroke)
        im = PImage.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), s, font=f, fill=color + (255,),
                                stroke_width=stroke, stroke_fill=stroke_color + (255,))
        _TC[key] = skia.Image.fromarray(np.array(im), colorType=skia.kRGBA_8888_ColorType,
                                        alphaType=skia.kUnpremul_AlphaType)
    return _TC[key]


def text(cv, s, x, y, size, alpha=1.0, anchor="c", **kw):
    img = text_img(s, size, **kw)
    w, h = img.width(), img.height()
    ox = x - w / 2 if anchor == "c" else (x if anchor == "l" else x - w)
    cv.drawImage(img, ox, y - h / 2, LS, skia.Paint(Alphaf=max(0.0, min(1.0, alpha))))
    return w


def deva(cv, s, x, y, size, color=INK, alpha=1.0, anchor="c", stroke=0, stroke_color=INK):
    return text(cv, s, x, y, size, alpha, anchor, color=color, font="Nirmala.ttc", index=1,
                stroke=stroke, stroke_color=stroke_color)


def fade_in(t, t0, d=0.25):
    return max(0.0, min(1.0, (t - t0) / d))


# ---------- backgrounds
def night_image():
    rng = np.random.default_rng(5)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array(NIGHT, np.float32)[None, None, :] * np.ones((H, W, 1), np.float32)
    g = rng.normal(0, 4, (H // 4, W // 4)).astype(np.float32)
    base += np.kron(g, np.ones((4, 4), np.float32))[:H, :W, None] + rng.normal(0, 2, (H, W, 1))
    vig = (((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.75)) ** 2)[..., None]
    base *= 1 - 0.45 * np.clip(vig, 0, 1)
    rgba = np.dstack([np.clip(base, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType)


_R = np.random.default_rng(9)
STARS = [(float(x), float(y), float(r), float(p)) for x, y, r, p in
         zip(*[_R.uniform(a, b, 90) for a, b in ((0, W), (0, H * 0.8), (2, 5), (0, 6.3))])]


def stars(cv, t):
    for x, y, r, p in STARS:
        a = 0.45 + 0.4 * math.sin(t * 2.5 + p)
        cv.drawCircle(x, y, r, skia.Paint(Color=col((255, 236, 190), 255 * a), AntiAlias=True))


def push(cv, t, d, s0=1.0, s1=1.06, cx=W / 2, cy=H / 2):
    s = s0 + (s1 - s0) * t / max(d, 1e-3)
    cv.translate(cx, cy)
    cv.scale(s, s)
    cv.translate(-cx, -cy)


def diya(cv, x, y, t, s=1.0, seed=0):
    glow = skia.Paint(Color=col((255, 190, 80), 120), AntiAlias=True,
                      MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40 * s))
    cv.drawCircle(x, y - 40 * s, (90 + 6 * math.sin(t * 9 + seed)) * s, glow)
    bowl = skia.Path()
    bowl.moveTo(x - 60 * s, y - 10 * s)
    bowl.cubicTo(x - 50 * s, y + 30 * s, x + 50 * s, y + 30 * s, x + 60 * s, y - 10 * s)
    bowl.close()
    part(cv, bowl, (176, 84, 44), (110, 44, 20), w=5, seed=500 + seed)
    f = skia.Path()
    sway = 6 * math.sin(t * 7 + seed) * s
    f.moveTo(x - 14 * s, y - 12 * s)
    f.cubicTo(x - 18 * s, y - 40 * s, x + sway, y - 70 * s, x + sway, y - 86 * s)
    f.cubicTo(x + sway, y - 70 * s, x + 18 * s, y - 40 * s, x + 14 * s, y - 12 * s)
    f.close()
    part(cv, f, (255, 200, 70), (240, 110, 30), w=3.5, seed=510 + seed)


# ---------- manuscript (Hanuman Chalisa, public-domain text by Tulsidas)
POTHI = [("॥ श्री हनुमान चालीसा ॥", RED),
         ("जय हनुमान ज्ञान गुन सागर ।", INK), ("जय कपीस तिहुँ लोक उजागर ॥", INK),
         ("राम दूत अतुलित बल धामा ।", INK), ("अंजनि पुत्र पवनसुत नामा ॥", INK),
         ("जुग सहस्र जोजन पर भानू ।", INK), ("लील्यो ताहि मधुर फल जानू ॥", INK)]


def pothi(cv, t, glow=0.0, cy=980):
    page = skia.Path()
    page.addRRect(skia.RRect.MakeRectXY(skia.Rect(70, cy - 330, 1010, cy + 330), 18, 18))
    part(cv, page, (240, 216, 164), (190, 150, 90), w=7, seed=600)
    for inset, c, w in ((30, RED, 6), (44, GOLD_D, 3)):
        r = skia.Path()
        r.addRect(skia.Rect(70 + inset, cy - 330 + inset, 1010 - inset, cy + 330 - inset))
        ink(cv, r, w, rgb=c, seed=601 + inset)
    for k, (dx) in enumerate((-1, 1)):                                  # binding holes
        fill(cv, oval(540 + dx * 300, cy, 10, 10), INK, 200)
    if glow > 0:
        g = skia.Paint(Color=col((255, 200, 60), 200 * glow), AntiAlias=True,
                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(130, cy + 105, 950, cy + 290), 30, 30), g)
    y = cy - 255
    for i, (s, c) in enumerate(POTHI):
        deva(cv, s, 540, y, 58 if i == 0 else 52, color=c)
        y += 86 if i == 0 else 74


# ---------- extra characters
def vajra(cv, x, y, ang, s=1.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(ang)
    cv.scale(s, s)
    part(cv, capsule(60, 11, 11), GOLD, GOLD_D, w=4, seed=700)
    cv.translate(30, 0)
    for side in (-1, 1):
        cv.save()
        cv.scale(side, 1)
        cv.translate(30, 0)
        part(cv, oval(4, 0, 14, 14), GOLD, GOLD_D, w=4, seed=701)
        for k, dy in enumerate((-1, 0, 1)):
            p = skia.Path()
            p.moveTo(14, dy * 6)
            p.cubicTo(40, dy * 34, 60, dy * 26, 74, dy * 4 if dy else 0)
            ink(cv, p, 12, rgb=INK, seed=702 + k)
            ink(cv, p, 6, rgb=GOLD, seed=702 + k)
        cv.restore()
    cv.restore()


INDRA, INDRA_D = (238, 200, 146), (170, 120, 70)


def indra(cv, t, throw_at):
    """Indra, upper body, built facing +x (mirror outside). Returns hand position (local) for the vajra."""
    u = ease(max(0.0, min(1.0, (t - (throw_at - 0.5)) / 0.5)))
    a1 = -150 + 130 * u
    limb(cv, -30, -70, 110 + 5 * math.sin(t * 2), 80, -20, 70, 26, darker(INDRA), 801)           # far arm
    part(cv, oval(0, 0, 86, 116), INDRA, INDRA_D, seed=810)                                      # torso
    s = skia.Path()
    s.moveTo(-70, -80)
    s.cubicTo(-10, -20, 30, 40, 70, 90)
    ink(cv, s, 30, rgb=(40, 20, 16), seed=811)
    ink(cv, s, 22, rgb=(190, 50, 40), seed=811)
    neck = skia.Path()
    neck.moveTo(-40, -100)
    neck.cubicTo(-10, -60, 30, -60, 50, -100)
    ink(cv, neck, 10, rgb=GOLD, seed=812)
    cv.save()
    cv.translate(5, -130)
    cv.rotate(3 * math.sin(t * 1.7))
    part(cv, oval(10, -50, 62, 70), INDRA, INDRA_D, seed=820)                                    # head
    hair = skia.Path()
    hair.moveTo(-50, -40)
    hair.cubicTo(-70, 10, -60, 40, -30, 50)
    hair.cubicTo(-40, 10, -30, -20, -20, -40)
    hair.close()
    part(cv, hair, (40, 30, 30), (10, 10, 10), w=4, seed=821)
    cv.save()
    cv.translate(8, -112)
    for i, (w, h) in enumerate(((110, 34), (86, 32), (60, 30), (34, 28))):
        tier = skia.Path()
        y0 = -i * 30
        tier.moveTo(-w / 2, y0)
        tier.lineTo(w / 2, y0)
        tier.lineTo(w / 2 - 10, y0 - h)
        tier.lineTo(-w / 2 + 10, y0 - h)
        tier.close()
        part(cv, tier, GOLD, GOLD_D, w=4, seed=830 + i)
        fill(cv, oval(0, y0 - h / 2, 6, 6), RED)
    cv.restore()
    eye = skia.Path()
    eye.moveTo(14, -62)
    eye.cubicTo(28, -76, 52, -76, 66, -64)
    eye.cubicTo(52, -54, 28, -54, 14, -62)
    eye.close()
    fill(cv, eye, (250, 246, 236))
    cv.save()
    cv.clipPath(eye, skia.ClipOp.kIntersect, True)
    fill(cv, oval(50, -64, 8, 8), INK)
    cv.restore()
    ink(cv, eye, 5, seed=840)
    brow = skia.Path()
    brow.moveTo(10, -82)
    brow.cubicTo(30, -96, 56, -94, 70, -80)
    ink(cv, brow, 6, seed=841)
    ms = skia.Path()
    ms.moveTo(42, -22)
    ms.cubicTo(56, -30, 70, -26, 78, -14)
    ms.moveTo(42, -22)
    ms.cubicTo(30, -28, 20, -24, 16, -14)
    ink(cv, ms, 6, seed=842)
    part(cv, oval(-18, -30, 12, 12), GOLD, GOLD_D, w=3.5, seed=843)                               # earring
    ink(cv, skia.Path().moveTo(44, -112).lineTo(46, -90), 7, rgb=RED, seed=844)                  # tilak
    cv.restore()
    limb(cv, 30, -70, a1, 84, -25 + 20 * u, 74, 27, INDRA, 850)                                  # throwing arm
    return a1


def indra_scene(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    cv.save()
    push(cv, t, d, 1.0, 1.05)
    sun(cv, t, 250, 420)
    cv.save()
    cv.translate(420, 640)
    cv.rotate(-30)
    cv.scale(0.75, 0.75)
    hanuman(cv, t)
    cv.restore()
    throw = 1.0
    cv.save()
    cv.translate(800, 1180)
    cv.scale(-1.25, 1.25)
    a1 = indra(cv, t, throw)
    if t < throw:                                   # vajra still in hand
        a = math.radians(a1)
        vajra(cv, 30 + 158 * math.cos(a), -70 + 158 * math.sin(a), a1 + 90, 0.9)
    cv.restore()
    cloud(cv, 560, 1330, 1.6, 860)
    if throw <= t:                                  # vajra flies to Hanuman
        u = min(1.0, (t - throw) / 0.45)
        sx, sy, ex, ey = 760, 1000, 470, 610
        x, y = sx + (ex - sx) * u, sy + (ey - sy) * u
        bolt = skia.Path()
        bolt.moveTo(sx, sy)
        for k in range(1, 7):
            v = k / 6 * u
            bolt.lineTo(sx + (ex - sx) * v + (18 if k % 2 else -18), sy + (ey - sy) * v)
        cv.drawPath(bolt, skia.Paint(Color=col((255, 240, 150), 200), AntiAlias=True,
                                     Style=skia.Paint.kStroke_Style, StrokeWidth=10,
                                     MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
        vajra(cv, x, y, 50 + 400 * u, 0.9)
    cv.restore()
    fl = max(0.0, 1 - abs(t - (throw + 0.5)) / 0.22)
    if fl > 0:
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=col((255, 250, 235), 255 * fl)))


def fall_scene(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    u = t / d
    cv.save()
    sun(cv, t, 820, 330)
    cloud(cv, 120, 1250, 1.2, 870)
    cv.save()
    cv.translate(540, 560 + 600 * ease(min(1.0, u * 1.3)))
    cv.rotate(-30 + 160 * ease(min(1.0, u * 1.3)))
    cv.scale(1.3, 1.3)
    hanuman(cv, t)
    pulse = 0.5 + 0.5 * math.sin(t * 14)
    cv.drawCircle(191, -60, 46 + 6 * pulse, skia.Paint(Color=col((255, 70, 40), 120 + 80 * pulse), AntiAlias=True,
                                                       Style=skia.Paint.kStroke_Style, StrokeWidth=8,
                                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)))
    for k in range(4):                              # dizzy stars
        a = t * 5 + k * math.pi / 2
        star(cv, 110 + 120 * math.cos(a), -200 + 40 * math.sin(a), 16)
    cv.restore()
    cloud(cv, 700, 1500, 1.0, 880)
    cv.restore()


def star(cv, x, y, r):
    p = skia.Path()
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
    p.close()
    part(cv, p, (255, 214, 70), GOLD_D, w=3, seed=900)


TULSI_SKIN, TULSI_SKIN_D = (196, 134, 90), (120, 72, 40)
WHITE, WHITE_D = (246, 240, 226), (176, 160, 130)


SAFFRON, SAFFRON_D = (232, 128, 46), (160, 70, 20)
WOOD, WOOD_D = (140, 80, 40), (80, 40, 16)


def tulsidas_scene(cv, t, d):
    """Tulsidas, 3/4 view, seated, writing on a pothi by diya light (Kalighat puppet style)."""
    cv.drawImage(BG_PAPER, 0, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=col((60, 30, 14), 110)))       # dim room
    cv.save()
    push(cv, t, d, 1.0, 1.05, cx=500, cy=1050)
    # arched window with night sky and crescent moon
    arch = skia.Path()
    arch.moveTo(640, 900)
    arch.lineTo(640, 600)
    arch.cubicTo(640, 440, 960, 440, 960, 600)
    arch.lineTo(960, 900)
    arch.close()
    fill(cv, arch, (34, 42, 84))
    cv.save()
    cv.clipPath(arch, skia.ClipOp.kIntersect, True)
    moon = skia.Op(oval(850, 620, 46, 46), oval(872, 604, 42, 42), skia.PathOp.kDifference_PathOp)
    part(cv, moon, (250, 236, 190), (200, 170, 110), w=4, seed=940)
    for x, y in ((700, 560), (760, 700), (910, 780), (690, 820)):
        star(cv, x, y, 9)
    cv.restore()
    ink(cv, arch, 18, rgb=(150, 40, 30), seed=941)
    ink(cv, arch, 6, seed=942)
    # floor + mat
    ink(cv, skia.Path().moveTo(0, 1380).lineTo(W, 1380), 5, rgb=(70, 40, 20), seed=943, a=160)
    mat = skia.Path()
    mat.addRect(skia.Rect(110, 1350, 780, 1450))
    part(cv, mat, (196, 160, 96), (130, 96, 50), w=5, seed=944)
    for k in range(1, 9):
        ink(cv, skia.Path().moveTo(110 + 84 * k, 1352).lineTo(110 + 84 * k, 1448), 2, rgb=(130, 96, 50), seed=945)
    # lap (white dhoti) with saffron border
    lap = oval(430, 1320, 300, 100)
    part(cv, lap, WHITE, WHITE_D, seed=950)
    hem = skia.Path()
    hem.moveTo(150, 1350)
    hem.cubicTo(300, 1430, 560, 1430, 720, 1350)
    ink(cv, hem, 12, rgb=SAFFRON, seed=951)
    for k in range(4):
        ink(cv, skia.Path().moveTo(260 + 70 * k, 1280).cubicTo(280 + 70 * k, 1320, 270 + 70 * k, 1360, 290 + 70 * k, 1400),
            3, seed=952 + k, a=150)
    # left arm resting on the knee
    cv.save()
    cv.translate(318, 1040)
    cv.rotate(96)
    part(cv, capsule(165, 30, 26), TULSI_SKIN, TULSI_SKIN_D, seed=960)
    cv.translate(165, 0)
    cv.rotate(-62)
    part(cv, capsule(120, 26, 22), TULSI_SKIN, TULSI_SKIN_D, seed=961)
    part(cv, oval(132, 4, 26, 22), TULSI_SKIN, TULSI_SKIN_D, seed=962)
    cv.restore()
    # torso (bare chest) + janeu + uttariya
    torso = skia.Path()
    torso.moveTo(300, 1020)
    torso.cubicTo(292, 990, 330, 972, 362, 972)
    torso.lineTo(520, 972)
    torso.cubicTo(556, 972, 578, 1000, 566, 1034)
    torso.lineTo(532, 1270)
    torso.lineTo(322, 1270)
    torso.close()
    part(cv, torso, TULSI_SKIN, TULSI_SKIN_D, seed=970)
    ink(cv, skia.Path().moveTo(380, 1000).cubicTo(420, 1110, 470, 1190, 520, 1262), 4, rgb=(250, 244, 220), seed=971)
    pts = [(330 + (546 - 330) * u, 990 + (1262 - 990) * u + 18 * math.sin(u * 3)) for u in np.linspace(0, 1, 16)]
    part(cv, ribbon(pts, 64, 70), SAFFRON, SAFFRON_D, w=5, seed=972)
    back = [(326 - 50 * u, 994 + 170 * u) for u in np.linspace(0, 1, 10)]
    part(cv, ribbon(back, 56, 64), SAFFRON, SAFFRON_D, w=5, seed=973)
    # head (3/4 view, eyes lowered to the page)
    cv.save()
    cv.translate(450, 880)
    cv.rotate(6 + 1.5 * math.sin(t * 1.4))
    part(cv, oval(-74, 6, 18, 28), TULSI_SKIN, TULSI_SKIN_D, seed=980)                   # ear
    part(cv, oval(0, 0, 90, 106), TULSI_SKIN, TULSI_SKIN_D, seed=981)
    shikha = skia.Path()
    shikha.moveTo(-40, -98)
    shikha.cubicTo(-70, -140, -110, -120, -96, -86)
    shikha.cubicTo(-90, -70, -70, -84, -80, -96)
    ink(cv, shikha, 9, rgb=(60, 50, 50), seed=982)
    for ex, rx in ((12, 24), (62, 18)):                                                     # lowered almond eyes
        e = skia.Path()
        e.moveTo(ex - rx, -6)
        e.cubicTo(ex - rx / 2, -18, ex + rx / 2, -18, ex + rx, -8)
        e.cubicTo(ex + rx / 2, 0, ex - rx / 2, 0, ex - rx, -6)
        e.close()
        fill(cv, e, (250, 246, 236))
        cv.save()
        cv.clipPath(e, skia.ClipOp.kIntersect, True)
        fill(cv, oval(ex + rx * 0.35, -2, rx * 0.42, rx * 0.42), INK)
        cv.restore()
        ink(cv, e, 4.5, seed=983)
        lid = skia.Path()
        lid.moveTo(ex - rx, -8)
        lid.cubicTo(ex - rx / 2, -22, ex + rx / 2, -22, ex + rx + 2, -10)
        ink(cv, lid, 7, seed=984)
        brow = skia.Path()
        brow.moveTo(ex - rx - 2, -32)
        brow.cubicTo(ex - rx / 2, -44, ex + rx / 2, -44, ex + rx + 4, -34)
        ink(cv, brow, 6, rgb=(230, 226, 216), seed=985)
    nose = skia.Path()
    nose.moveTo(40, -16)
    nose.cubicTo(46, 10, 56, 26, 52, 40)
    nose.cubicTo(46, 46, 36, 44, 32, 38)
    ink(cv, nose, 4.5, seed=986)
    for k, c in ((-12, (250, 248, 236)), (0, RED), (12, (250, 248, 236))):                  # Vaishnav tilak
        ink(cv, skia.Path().moveTo(36 + k, -96).lineTo(36 + k * 0.7, -46), 6, rgb=c, seed=987)
    # beard: flowing white, attached along the jaw, with strands
    beard = skia.Path()
    beard.moveTo(-62, 30)
    beard.cubicTo(-56, 90, -10, 120, 10, 190)
    beard.cubicTo(20, 160, 40, 150, 44, 120)
    beard.cubicTo(70, 110, 86, 70, 84, 30)
    beard.cubicTo(70, 60, 50, 66, 34, 58)
    beard.cubicTo(10, 70, -30, 66, -62, 30)
    beard.close()
    part(cv, beard, WHITE, WHITE_D, w=5, seed=988)
    for k in range(5):
        st = skia.Path()
        st.moveTo(-40 + 22 * k, 60 + 4 * k)
        st.cubicTo(-30 + 20 * k, 100, -10 + 14 * k, 130, 4 + 8 * k, 160 - 6 * k)
        ink(cv, st, 2.5, rgb=(170, 160, 140), seed=989 + k)
    ms = skia.Path()
    ms.moveTo(44, 50)
    ms.cubicTo(30, 40, 8, 46, -6, 62)
    ms.moveTo(44, 50)
    ms.cubicTo(60, 44, 76, 50, 84, 62)
    ink(cv, ms, 10, rgb=(250, 248, 236), seed=995)
    ink(cv, ms, 3, rgb=(150, 140, 120), seed=995)
    cv.restore()
    mala = skia.Path()
    mala.moveTo(380, 1000)
    mala.cubicTo(400, 1110, 500, 1110, 524, 996)
    cv.drawPath(mala, skia.Paint(Color=col((110, 60, 30)), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                                 StrokeWidth=12, PathEffect=skia.DashPathEffect.Make([1, 15], 0),
                                 StrokeCap=skia.Paint.kRound_Cap))
    # low desk + pothi page with lines being written
    desk = skia.Path()
    desk.addRect(skia.Rect(620, 1230, 990, 1262))
    part(cv, desk, WOOD, WOOD_D, seed=1010)
    for x in (650, 960):
        lg = skia.Path()
        lg.addRect(skia.Rect(x - 12, 1262, x + 12, 1372))
        part(cv, lg, WOOD, WOOD_D, seed=1011)
    page = skia.Path()
    page.addRect(skia.Rect(650, 1196, 960, 1232))
    part(cv, page, (240, 216, 164), (190, 150, 90), w=4, seed=1012)
    prog = t / d
    for k in range(3):
        L = max(0.0, min(1.0, prog * 3 - k)) * 230
        if L > 0:
            ink(cv, skia.Path().moveTo(680, 1206 + 10 * k).lineTo(680 + L, 1206 + 10 * k), 3, rgb=(60, 40, 30), seed=1013)
    diya(cv, 900, 1180, t, 0.8, 4)
    # writing arm with lekhni (reed pen)
    wr = 5 * math.sin(t * 9)
    cv.save()
    cv.translate(548, 1040)
    cv.rotate(70 + wr * 0.3)
    part(cv, capsule(170, 30, 26), TULSI_SKIN, TULSI_SKIN_D, seed=1020)
    cv.translate(170, 0)
    cv.rotate(-78 - wr)
    part(cv, capsule(140, 26, 22), TULSI_SKIN, TULSI_SKIN_D, seed=1021)
    band = skia.Path()
    band.addRRect(skia.RRect.MakeRectXY(skia.Rect(112, -24, 126, 24), 4, 4))
    part(cv, band, (110, 60, 30), (60, 30, 10), w=3, seed=1022)
    cv.translate(150, 0)
    pen = skia.Path()
    pen.moveTo(-6, 26)
    pen.lineTo(40, -70)
    ink(cv, pen, 9, seed=1023)
    ink(cv, pen, 4, rgb=(200, 160, 90), seed=1023)
    part(cv, oval(4, 0, 28, 24), TULSI_SKIN, TULSI_SKIN_D, seed=1024)
    cv.restore()
    cv.restore()


def telescope_scene(cv, t, d):
    cv.drawImage(BG_NIGHT, 0, 0)
    stars(cv, t)
    cv.save()
    push(cv, t, d, 1.0, 1.08, cx=300, cy=1300)
    mars = 0.6 + 0.4 * math.sin(t * 3)
    cv.drawCircle(820, 420, 70, skia.Paint(Color=col((230, 90, 50), 90 * mars), AntiAlias=True,
                                          MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    part(cv, oval(820, 420, 34, 34), (210, 80, 50), (130, 40, 20), w=5, seed=1000)
    for x2 in (160, 300, 440):
        lg = skia.Path()
        lg.moveTo(300, 1180)
        lg.lineTo(x2, 1500)
        ink(cv, lg, 16, rgb=INK, seed=1001)
        ink(cv, lg, 9, rgb=(140, 90, 50), seed=1001)
    cv.save()
    cv.translate(300, 1180)
    cv.rotate(-57)
    tube = capsule(820, 40, 26)
    part(cv, tube, (170, 110, 60), (100, 56, 24), seed=1002)
    for x in (120, 300, 520, 760):
        b = skia.Path()
        b.addRect(skia.Rect(x, -44, x + 22, 44))
        part(cv, b, GOLD, GOLD_D, w=4, seed=1003)
    cv.restore()
    cv.restore()


def diagram(cv, t, labels, line_u=1.0, overshoot=0.0, ruler=None, alpha=1.0):
    """Earth bottom-left, Sun top-right, dotted line. labels = [(text, color, y, alpha, scale_y)]."""
    cv.drawImage(BG_NIGHT, 0, 0)
    stars(cv, t)
    ex, ey, sx, sy = 200, 1290, 860, 420
    cv.save()
    cv.translate(sx, sy)
    cv.scale(0.72, 0.72)
    cv.translate(-sx, -sy)
    sun(cv, t, sx, sy)
    cv.restore()
    earth = oval(ex, ey, 78, 78)
    fill(cv, earth, (52, 104, 170))
    cv.save()
    cv.clipPath(earth, skia.ClipOp.kIntersect, True)
    for lx, ly, rx, ry in ((-30, -30, 40, 26), (30, 20, 34, 30), (-40, 40, 24, 16)):
        fill(cv, oval(ex + lx + 4 * math.sin(t), ey + ly, rx, ry), (90, 150, 80))
    cv.restore()
    shade(cv, earth, (20, 40, 90), width=40, sigma=12, a=180)
    ink(cv, earth, 6, rgb=(240, 230, 200), seed=1100)
    end = 1.0 + overshoot
    x2, y2 = ex + (sx - ex) * line_u * end, ey + (sy - ey) * line_u * end
    ln = skia.Path()
    ln.moveTo(ex + 60, ey - 80)
    ln.lineTo(x2, y2)
    cv.drawPath(ln, skia.Paint(Color=col((250, 220, 140), 230), AntiAlias=True, Style=skia.Paint.kStroke_Style,
                               StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap,
                               PathEffect=skia.DashPathEffect.Make([4, 22], -t * 40)))
    if overshoot > 0:
        cv.drawCircle(x2, y2, 14, skia.Paint(Color=col((230, 60, 40)), AntiAlias=True))
    if ruler:
        rx, ry, rw = ruler
        r = skia.Path()
        r.addRect(skia.Rect(rx - rw / 2, ry - 18, rx + rw / 2, ry + 18))
        part(cv, r, (236, 200, 120), (160, 110, 40), w=4, seed=1110)
        for k in range(9):
            xx = rx - rw / 2 + rw * k / 8
            ink(cv, skia.Path().moveTo(xx, ry - 18).lineTo(xx, ry - (2 if k % 2 else -6)), 3, seed=1111)
        text(cv, "1 YOJAN", rx, ry + 52, 40, alpha)
    for s, c, y, a, sy_ in labels:
        if a <= 0:
            continue
        cv.save()
        cv.translate(1030, y)
        cv.scale(1, max(0.02, sy_))
        text(cv, s, 0, 0, 62, a, anchor="r", color=c)
        cv.restore()


GOLDT, BLUET = (255, 210, 90), (150, 210, 255)

# ---------- shots, per line
S = {}


def shot(line, weight=1.0):
    def deco(fn):
        S.setdefault(line, []).append((fn, weight))
        return fn
    return deco


@shot(1, 0.55)
def s1a(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    cv.save()
    push(cv, t, d, 1.04, 1.12)
    pothi(cv, t)
    diya(cv, 200, 1420, t, 1.0, 2)
    diya(cv, 880, 1420, t, 1.0, 3)
    cv.restore()


@shot(1, 0.45)
def s1b(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    cv.save()
    pothi(cv, t)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=col((30, 16, 8), 150)))
    disc = oval(540, 960, 400, 400)
    part(cv, disc, (120, 30, 24), (60, 10, 8), w=8, seed=1200)
    ink(cv, oval(540, 960, 370, 370), 5, rgb=GOLD, seed=1201)
    u = ease(min(1.0, t / (d * 0.8)))
    n = int(5_900_000_000 * u)
    text(cv, f"{n:,}", 540, 930, 104, color=GOLDT)
    text(cv, "VIEWS", 540, 1060, 60, color=CREAM)


@shot(2)
def s2(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    cv.save()
    sun(cv, t, 540, 560 - 140 * ease(t / d))
    push(cv, t, d, 1.0, 1.05)
    pothi(cv, t, glow=fade_in(t, 0.8, 0.8), cy=1150)
    cv.restore()


@shot(3)
def s3(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    cv.save()
    cv.translate(540, 960)
    s = 1.7 + 0.5 * ease(t / d)
    cv.scale(s, s)
    cv.translate(-540, -960)
    sun(cv, t, 540, 960)
    cv.restore()


@shot(4)
def s4(cv, t, d):
    cv.drawImage(BG_NIGHT, 0, 0)
    stars(cv, t)
    cv.save()
    cv.translate(540, 520)
    cv.scale(0.6, 0.6)
    cv.translate(-540, -520)
    sun(cv, t, 540, 520)
    cv.restore()
    for i, (s, y) in enumerate((("जुग सहस्र", 960), ("जोजन पर भानू", 1170))):
        u = max(0.0, min(1.0, (t - 0.1 - i * 1.0) / 1.0))
        cv.save()
        cv.clipRect(skia.Rect(0, y - 150, 90 + 900 * u + 40, y + 150))
        deva(cv, s, 540, y, 150, color=(255, 206, 80), stroke=6, stroke_color=INK)
        cv.restore()


@shot(5)
def s5(cv, t, d):
    fly_frame(cv, t, BG_PAPER)


@shot(6, 0.52)
def s6a(cv, t, d):
    indra_scene(cv, t, d)


@shot(6, 0.48)
def s6b(cv, t, d):
    fall_scene(cv, t, d)


@shot(7, 0.5)
def s7a(cv, t, d):
    diagram(cv, t, [("YUG = 12,000", GOLDT, 950, fade_in(t, 0.8), 1)], line_u=ease(min(1.0, t / 0.8)))


@shot(7, 0.5)
def s7b(cv, t, d):
    diagram(cv, t, [("YUG = 12,000", GOLDT, 950, 1, 1),
                    ("SAHASTRA = 1,000", GOLDT, 1040, fade_in(t, 0.0), 1),
                    ("YOJAN = 8 MILES", GOLDT, 1130, fade_in(t, 1.1), 1)],
            ruler=(760, 1270, 220) if t > 1.1 else None)


@shot(8)
def s8(cv, t, d):
    diagram(cv, t, [("= 96,000,000 MILES", GOLDT, 1000, fade_in(t, 0.2), 1),
                    ("NASA: 93,000,000", BLUET, 1100, fade_in(t, 2.2), 1)])


@shot(9, 0.5)
def s9a(cv, t, d):
    tulsidas_scene(cv, t, d)


@shot(9, 0.5)
def s9b(cv, t, d):
    telescope_scene(cv, t, d)


@shot(10)
def s10(cv, t, d):
    cv.drawImage(BG_NIGHT, 0, 0)
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=col((0, 0, 0), 120)))
    cv.save()
    j = 6 * math.sin(t * 60) * max(0.0, 1 - t / d)
    cv.translate(540 + j, 900)
    cv.scale(1.2, 1.2)
    cv.translate(-540, -900)
    sun(cv, t, 540, 900)
    cv.restore()
    cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Color=col((20, 10, 30), 150)))


@shot(11)
def s11(cv, t, d):
    flip = max(0.0, min(1.0, (t - 0.9) / 0.5))
    sy_ = abs(math.cos(math.pi * flip))
    s = "YUG = 12,000" if flip < 0.5 else "YUG = 4,32,000"
    c = GOLDT if flip < 0.5 else (255, 120, 90)
    diagram(cv, t, [(s, c, 1000, 1, sy_), ("?", (255, 120, 90), 1110, fade_in(t, 1.6), 1)])


@shot(12)
def s12(cv, t, d):
    rw = 220 + 140 * math.sin(t * 4)
    over = ease(max(0.0, min(1.0, (t - 2.3) / 1.2))) * 0.6
    diagram(cv, t, [("= 96,000,000 MILES", GOLDT, 1000, 1 - fade_in(t, 2.4, 0.6), 1)],
            ruler=(760, 1270, rw), overshoot=over)


@shot(13)
def s13(cv, t, d):
    cv.drawImage(BG_PAPER, 0, 0)
    cv.save()
    push(cv, t, d, 1.08, 1.0)
    cv.save()                                        # tiny Sun, giant Hanuman reaching for it
    cv.translate(880, 540)
    cv.scale(0.42, 0.42)
    cv.translate(-880, -540)
    sun(cv, t, 880, 540)
    cv.restore()
    cloud(cv, 40, 1560, 0.8, 1300)
    cv.save()
    cv.translate(500, 1100 + 12 * math.sin(t * 2))
    cv.rotate(-36)
    cv.scale(2.5, 2.5)
    hanuman(cv, t + 1.0, arm=(52, -62))
    cv.restore()
    cloud(cv, 700, 1700, 0.9, 1310)
    cv.restore()


# ---------- render
def main():
    global BG_PAPER, BG_NIGHT
    BG_PAPER, BG_NIGHT = paper_image(), night_image()
    tm = json.load(open(os.path.join(B, "timing.json")))
    segs, total = tm["segments"], tm["total"]
    plan = []                                        # (fn, start_frame, n_frames)
    for i, sg in enumerate(segs):
        a = 0.0 if i == 0 else sg["start"]
        b = segs[i + 1]["start"] if i + 1 < len(segs) else total
        shots = S[sg["id"]]
        ws = np.array([w for _, w in shots], float)
        edges = np.round((a + np.cumsum(np.r_[0, ws / ws.sum()]) * (b - a)) * FPS).astype(int)
        for j, (fn, _) in enumerate(shots):
            plan.append((fn, edges[j], edges[j + 1] - edges[j]))
    surf = skia.Surface(W, H)
    silent = os.path.join(B, "scenes_silent.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                           "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    thumbs = []
    for fn, f0, n in plan:
        d = n / FPS
        for f in range(n):
            with surf as cv:
                fn(cv, f / FPS, d)
            arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
            ff.stdin.write(arr.tobytes())
            if f == int(n * 0.6):
                thumbs.append((fn.__name__, PImage.fromarray(arr[..., :3]).resize((216, 384))))
        print(fn.__name__, f"{d:.2f}s")
    ff.stdin.close()
    ff.wait()
    cols = 8
    sheet = PImage.new("RGB", (216 * cols, 384 * math.ceil(len(thumbs) / cols)), (0, 0, 0))
    dr = ImageDraw.Draw(sheet)
    for k, (name, im) in enumerate(thumbs):
        sheet.paste(im, ((k % cols) * 216, (k // cols) * 384))
        dr.text(((k % cols) * 216 + 6, (k // cols) * 384 + 6), name, fill=(255, 255, 0))
    sheet.save(os.path.join(OUT, "scenes_sheet.jpg"), quality=88)
    prev = os.path.join(OUT, "scenes_preview.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", os.path.join(B, "narration.wav"),
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", prev])
    print("wrote", prev)


if __name__ == "__main__":
    main()
