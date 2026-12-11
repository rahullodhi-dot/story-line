"""Profile logo variants (800x800), safe for circle crop on YouTube / Instagram / Facebook."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1600  # draw at 2x, downscale for smooth edges
INK = (44, 28, 20); PARCH = (232, 214, 176); RED = (156, 34, 26); SAFF = (214, 124, 36)

def paper(base, seed=3, dark=False):
    rng = np.random.default_rng(seed)
    img = np.ones((S, S, 3), np.float32) * np.array(base, np.float32)
    low = np.asarray(Image.fromarray((rng.random((12, 12)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), np.float32) / 255
    img *= (0.9 + 0.14 * low)[..., None]
    img += rng.normal(0, 3 if dark else 4, (S, S, 1))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    v = 1 - 0.35 * (((xx - S / 2) / (S / 2)) ** 2 + ((yy - S / 2) / (S / 2)) ** 2)
    return Image.fromarray(np.clip(img * v[..., None], 0, 255).astype(np.uint8))

def fort(d, ox, oy, s, fill):
    P = lambda x, y: (ox + x * s, oy + y * s)
    d.rectangle([*P(-330, -150), *P(330, 10)], fill=fill)
    def merlons(x0, x1, y, mw=22, gap=14, mh=22):
        x = x0
        while x + mw <= x1:
            d.rectangle([*P(x, y - mh), *P(x + mw, y)], fill=fill); x += mw + gap
    merlons(-330, 330, -150)
    for tx, top, wd in [(-330, -225, 80), (-170, -205, 64), (170, -205, 64), (330, -225, 80)]:
        d.polygon([P(tx - wd / 2 - 6, 10), P(tx - wd / 2, top), P(tx + wd / 2, top), P(tx + wd / 2 + 6, 10)], fill=fill)
        merlons(tx - wd / 2 - 4, tx + wd / 2 + 4, top, 18, 10, 18)
    d.rectangle([*P(-80, -290), *P(80, -140)], fill=fill)
    merlons(-84, 84, -290, 18, 10, 18)
    d.rectangle([*P(-30, -340), *P(30, -306)], fill=fill)
    d.pieslice([*P(-38, -382), *P(38, -308)], 180, 360, fill=fill)
    d.line([P(0, -380), P(0, -450)], fill=fill, width=int(6 * s))

def flag(d, x, y, s, fill):
    top = [(x + u * 90 * s, y + math.sin(u * 3) * 10 * s * u) for u in (i / 10 for i in range(11))]
    d.polygon(top + [(px, py + 46 * s) for px, py in reversed(top)], fill=fill)

def save(img, name):
    img.resize((800, 800), Image.LANCZOS).save(os.path.join(HERE, name))

# A: dark ink badge, red sun, parchment fort
img = paper(INK, dark=True); d = ImageDraw.Draw(img)
c = S // 2
d.ellipse([c - 470, c - 520, c + 470, c + 420], fill=RED)
glow = Image.new("L", (S, S), 0); ImageDraw.Draw(glow).ellipse([c - 520, c - 570, c + 520, c + 470], fill=90)
img.paste(Image.new("RGB", (S, S), (200, 70, 40)), (0, 0), glow.filter(ImageFilter.GaussianBlur(60)))
d = ImageDraw.Draw(img); d.ellipse([c - 470, c - 520, c + 470, c + 420], fill=RED)
d.rectangle([0, c + 250, S, S], fill=INK)
pts = [(0, c + 260)] + [(x, c + 250 - 70 * max(0, 1 - ((x - c) / 700) ** 2)) for x in range(0, S + 1, 20)] + [(S, c + 260)]
d.polygon(pts + [(S, S), (0, S)], fill=INK)
fort(d, c, c + 240, 0.95, PARCH)
flag(d, c, c + 240 - 450 * 0.95, 0.95, SAFF)
save(img, "logo_A_fort_sun.png")

# B: parchment, Devanagari letter in ink with red seal ring
img = paper(PARCH); d = ImageDraw.Draw(img)
d.ellipse([c - 560, c - 560, c + 560, c + 560], outline=INK, width=26)
d.ellipse([c - 505, c - 505, c + 505, c + 505], outline=RED, width=10)
f = ImageFont.truetype("C:/Windows/Fonts/Nirmala.ttc", 820, index=1, layout_engine=ImageFont.Layout.RAQM)
d.text((c, c - 30), "इ", font=f, fill=INK, anchor="mm")
d.ellipse([c + 250, c + 250, c + 330, c + 330], fill=RED)  # ink drop
save(img, "logo_B_letter.png")

# preview: both inside circle crop
prev = Image.new("RGB", (1700, 820), (255, 255, 255))
for i, n in enumerate(["logo_A_fort_sun.png", "logo_B_letter.png"]):
    im = Image.open(os.path.join(HERE, n)); m = Image.new("L", (800, 800), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 799, 799], fill=255)
    prev.paste(im, (20 + i * 860, 10), m)
prev.save(os.path.join(HERE, "preview_circle.png"))
print("done")
