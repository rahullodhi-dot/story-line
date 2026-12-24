"""YouTube thumbnails (1280x720) for the opium documentary: A poppy field, B Hong Kong harbour 1840s, C the farmer.
python thumbs.py -> out/thumbnails/"""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.join(HERE, "..", "opium_assets", "gemini")
OUT = os.path.join(HERE, "out", "thumbnails"); os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
GOLD, CREAM, RED, INK = (255, 190, 50), (250, 244, 230), (190, 28, 22), (12, 8, 6)


def font(s): return ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", s)


def img(name, zoom, xc, yc, bright, shift=0):
    a = cv2.imread(os.path.join(GM, name)); h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (int(.91 * w), int(.84 * h)), int(.032 * w), 255, -1)             # same clean-up as build_doc.py
    a = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
    if shift: a = cv2.copyMakeBorder(a, 0, 0, int(shift * w), 0, cv2.BORDER_REPLICATE)[:, :w]
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
    s = max(W / im.width, H / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - W) * xc), int((im.height - H) * yc)
    im = im.crop((x, y, x + W, y + H))
    for e, v in ((ImageEnhance.Brightness, bright), (ImageEnhance.Contrast, 1.12), (ImageEnhance.Color, 1.2)): im = e(im).enhance(v)
    return im


def shade(im, box, strength):
    """Dark gradient from one side: box = 'left' or 'bottom'."""
    n = W if box == "left" else H
    g = Image.new("L", (n, 1))
    for i in range(n):
        k = 1 - i / (n * .62) if box == "left" else (i / n - .45) / .55
        g.putpixel((i, 0), min(255, int(max(0, min(1, k)) * strength)))
    g = g.resize((W, H)) if box == "left" else g.rotate(-90, expand=True).resize((W, H))
    im.paste(Image.new("RGB", (W, H), INK), (0, 0), g); return ImageDraw.Draw(im)


def txt(d, x, y, s, size, fill, anchor="lm"):
    d.text((x, y), s, font=font(size), fill=fill, stroke_width=9, stroke_fill=INK, anchor=anchor)


def tag(d, x, y, s, size):
    w = font(size).getlength(s)
    d.rounded_rectangle([x, y - size * .75, x + w + 44, y + size * .75], 14, fill=RED); d.text((x + 22, y), s, font=font(size), fill=CREAM, anchor="lm")


im = img("G02_poppy.png", 1.05, .5, .5, 1.15); d = shade(im, "left", 330)
txt(d, 50, 200, "THIS FLOWER", 104, CREAM); txt(d, 50, 330, "BUILT", 104, CREAM); txt(d, 50, 460, "HONG KONG", 116, GOLD)
tag(d, 54, 590, "GROWN IN BIHAR", 40)
im.save(os.path.join(OUT, "YT_thumb_A_flower.jpg"), quality=93)

im = img("G00_hongkong.png", 1.05, .5, .4, 1.2); d = shade(im, "bottom", 235)
txt(d, 640, 85, "HONG KONG, 1842", 84, CREAM, "mm"); txt(d, 640, 600, "PAID FOR BY INDIAN OPIUM", 80, GOLD, "mm")
im.save(os.path.join(OUT, "YT_thumb_B_harbour.jpg"), quality=93)

im = img("G00_ramdin.png", 1.05, .45, .4, 1.2); d = shade(im, "bottom", 235)
txt(d, 640, 530, "HE GREW IT.", 100, CREAM, "mm"); txt(d, 640, 640, "WHO GOT RICH?", 100, GOLD, "mm")
im.save(os.path.join(OUT, "YT_thumb_C_farmer.jpg"), quality=93)

s = Image.new("RGB", (1290, 740), (40, 40, 40))
for i, n in enumerate(("A_flower", "B_harbour", "C_farmer")):
    t = Image.open(os.path.join(OUT, f"YT_thumb_{n}.jpg"))
    s.paste(t.resize((640, 360)), ((i % 2) * 650, (i // 2) * 370)); s.paste(t.resize((200, 112)), (655 + i * 212, 400))
s.save(os.path.join(OUT, "thumbs_sheet.jpg"), quality=90)
