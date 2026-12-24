"""YouTube thumbnails (1280x720) for the Damascus steel documentary. Three options, A/B/C.
A = patterned blade full-bleed, "NOT FROM DAMASCUS".
B = split: patterned blade | Tamil smith with clay pot, "DAMASCUS STEEL?" / "BORN IN INDIA".
C = hoard of steel cakes in clay, "THE LOST INDIAN STEEL".
"""
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "..", "damascus_assets")
OUT = os.path.join(HERE, "out", "thumbnails"); os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
GOLD, CREAM, RED, INK = (255, 184, 60), (248, 240, 225), (170, 30, 24), (12, 8, 6)


def font(size):
    for f in ("seguibl.ttf", "arialbd.ttf"):
        p = "C:/Windows/Fonts/" + f
        if os.path.exists(p):
            return ImageFont.truetype(p, size)


def cover(path, w, h, xc=0.5, yc=0.5):
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * xc); y = int((im.height - h) * yc)
    return im.crop((x, y, x + w, y + h))


def grade(im, bright=0.8, contrast=1.25, sat=1.1):
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    return ImageEnhance.Color(im).enhance(sat)


def shade_left(im, frac=0.62, strength=210):
    """Dark gradient on the left so big text reads on any background."""
    g = Image.new("L", (W, 1))
    for x in range(W):
        g.putpixel((x, 0), int(max(0, 1 - x / (W * frac)) * strength))
    im.paste(Image.new("RGB", (W, H), INK), (0, 0), g.resize((W, H)))
    return im


def txt(d, xy, s, size, fill, anchor="lm", sw=8):
    d.text(xy, s, font=font(size), fill=fill, stroke_width=sw, stroke_fill=INK, anchor=anchor)


def tag(d, x, y, s, size=46, fill=RED):
    f = font(size); w = f.getlength(s)
    d.rounded_rectangle([x, y - size * 0.75, x + w + 44, y + size * 0.75], radius=14, fill=fill)
    d.text((x + 22, y), s, font=f, fill=CREAM, anchor="lm")


# ---------- A: blade full-bleed
im = grade(cover(os.path.join(A, "hist", "damascus_blade.jpg"), W, H, 0.55, 0.5), 0.85, 1.35, 1.0)
im = shade_left(im, 0.7, 200)
d = ImageDraw.Draw(im)
txt(d, (60, 250), "NOT FROM", 150, CREAM)
txt(d, (60, 410), "DAMASCUS", 158, GOLD)
tag(d, 64, 560, "THE STEEL'S INDIAN SECRET")
im.save(os.path.join(OUT, "YT_thumb_A_blade.jpg"), quality=92)

# ---------- B: split blade | Tamil smith
left = grade(cover(os.path.join(A, "hist", "damascus_blade.jpg"), W // 2, H, 0.5, 0.5), 0.8, 1.35, 1.0)
right = grade(cover(os.path.join(A, "gemini", "A1.png"), W // 2, H, 0.45, 0.5), 0.95, 1.15, 1.15)
im = Image.new("RGB", (W, H)); im.paste(left, (0, 0)); im.paste(right, (W // 2, 0))
band = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(band)
for y in range(H):
    bd.line([(0, y), (W, y)], fill=int(max(0, (y - H * 0.45) / (H * 0.55)) * 230))
im.paste(Image.new("RGB", (W, H), INK), (0, 0), band)
d = ImageDraw.Draw(im)
d.line([(W // 2, 0), (W // 2, H)], fill=GOLD, width=8)
txt(d, (W // 4, 600), "DAMASCUS?", 94, CREAM, "mm", 8)
txt(d, (W * 3 // 4, 600), "INDIA!", 136, GOLD, "mm", 9)
tag(d, W // 2 - 190, 70, "THE REAL ORIGIN", 44)
im.save(os.path.join(OUT, "YT_thumb_B_split.jpg"), quality=92)

# ---------- C: hoard of steel cakes
im = grade(cover(os.path.join(A, "gemini", "A3.png"), W, H, 0.6, 0.5), 0.8, 1.2, 1.1)
im = shade_left(im, 0.68, 215)
d = ImageDraw.Draw(im)
txt(d, (60, 240), "THE LOST", 140, CREAM)
txt(d, (60, 395), "INDIAN STEEL", 128, GOLD)
tag(d, 64, 545, "BEHIND DAMASCUS SWORDS")
im.save(os.path.join(OUT, "YT_thumb_C_cakes.jpg"), quality=92)

# contact sheet for review
sheet = Image.new("RGB", (W, H * 3 // 2 + 10), (40, 40, 40))
for i, n in enumerate(["YT_thumb_A_blade.jpg", "YT_thumb_B_split.jpg", "YT_thumb_C_cakes.jpg"]):
    t = Image.open(os.path.join(OUT, n)).resize((W // 2 - 5, H // 2 - 5), Image.LANCZOS)
    sheet.paste(t, ((i % 2) * (W // 2 + 5), (i // 2) * (H // 2 + 5)))
small = Image.open(os.path.join(OUT, "YT_thumb_A_blade.jpg")).resize((246, 138), Image.LANCZOS)   # phone-feed size
sheet.paste(small, (W // 2 + 20, H // 2 + 20))
sheet.save(os.path.join(OUT, "thumbs_sheet.jpg"), quality=88)
print("ok")
