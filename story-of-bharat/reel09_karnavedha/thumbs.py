"""Documentary thumbnail variants, 1280x720. Writes out/thumb_*.jpg and a mobile-size preview sheet."""
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
HI, OUT = os.path.join(HERE, "hist"), os.path.join(HERE, "out")
W, H = 1280, 720
BLACK = "C:/Windows/Fonts/seguibl.ttf"
GOLD, WHITE, RED = (255, 196, 40), (255, 255, 255), (230, 40, 30)


def load(name):
    return Image.open(os.path.join(HI, name + ".jpg")).convert("RGB")


def cover(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int(min(max(cx * im.width - w / 2, 0), im.width - w))
    y = int(min(max(cy * im.height - h / 2, 0), im.height - h))
    return im.crop((x, y, x + w, y + h))


def text(d, xy, s, size, fill, anchor="la", stroke=10):
    f = ImageFont.truetype(BLACK, size)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return d.textbbox(xy, s, font=f, anchor=anchor, stroke_width=stroke)


def grade(im, sat=1.25, con=1.15, bri=1.0):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    return ImageEnhance.Brightness(im).enhance(bri)


def vignette(im, strength=0.55):
    yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    v = 1 - strength * (((xx - im.width / 2) / (im.width / 2)) ** 2 + ((yy - im.height / 2) / (im.height / 2)) ** 2)
    a = np.asarray(im).astype(np.float32) * np.clip(v, 0.25, 1)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def arrow(d, x0, y0, x1, y1, col=RED, w=16):
    d.line([(x0, y0), (x1, y1)], fill=(0, 0, 0), width=w + 10)
    d.line([(x0, y0), (x1, y1)], fill=col, width=w)
    ang = np.arctan2(y1 - y0, x1 - x0); s = 46
    tri = [(x1 + s * np.cos(ang), y1 + s * np.sin(ang)),
           (x1 + s * 0.9 * np.cos(ang + 2.5), y1 + s * 0.9 * np.sin(ang + 2.5)),
           (x1 + s * 0.9 * np.cos(ang - 2.5), y1 + s * 0.9 * np.sin(ang - 2.5))]
    d.polygon(tri, fill=col, outline=(0, 0, 0))


def t1():
    """King's stretched earlobe + heavy kundal, big question."""
    im = grade(cover(load("g4_king_kundal"), W, H, cx=0.42, cy=0.45, zoom=1.25), 1.3, 1.2)
    im = vignette(im, 0.45)
    d = ImageDraw.Draw(im)
    text(d, (W - 40, 70), "ONLY FOR", 96, WHITE, "ra")
    text(d, (W - 40, 175), "GIRLS?", 150, GOLD, "ra", 12)
    arrow(d, 1110, 390, 960, 500)
    # badge
    d.rounded_rectangle([W - 330, H - 120, W - 30, H - 35], 16, fill=RED, outline=(0, 0, 0), width=5)
    text(d, (W - 180, H - 78), "2,000 YEARS", 46, WHITE, "mm", 5)
    return im


def t2():
    """Real 2,000-year-old gold kundal on black, the hero object."""
    bg = Image.new("RGB", (W, H), (8, 6, 4))
    k = grade(load("met_kundal_pair"), 1.2, 1.15, 1.1)
    k = cover(k, 700, 720, cx=0.5, cy=0.5, zoom=1.0)
    bg.paste(k, (0, 0))
    im = vignette(bg, 0.35)
    d = ImageDraw.Draw(im)
    text(d, (1240, 120), "INDIAN MEN", 92, WHITE, "ra")
    text(d, (1240, 235), "WORE THIS", 92, WHITE, "ra")
    text(d, (1240, 370), "2,000", 170, GOLD, "ra", 12)
    text(d, (1240, 530), "YEARS AGO", 92, GOLD, "ra")
    return im


def t3():
    """Karna giving away kavach-kundal + big kundal inset."""
    im = grade(cover(load("g1_karna_gives"), W, H, cx=0.35, cy=0.4, zoom=1.15), 1.25, 1.15)
    im = vignette(im, 0.5)
    k = cover(grade(load("met_kundal"), 1.2, 1.2, 1.1), 420, 420, zoom=1.0)
    m = Image.new("L", (420, 420), 0); ImageDraw.Draw(m).ellipse([0, 0, 419, 419], fill=255)
    ring = Image.new("RGB", (440, 440), GOLD)
    rm = Image.new("L", (440, 440), 0); ImageDraw.Draw(rm).ellipse([0, 0, 439, 439], fill=255)
    im.paste(ring, (800, 230), rm); im.paste(k, (810, 240), m)
    d = ImageDraw.Draw(im)
    text(d, (40, 40), "ONLY FOR", 92, WHITE)
    text(d, (40, 140), "GIRLS?", 140, GOLD, stroke=12)
    return im


def t4():
    """New king portrait (g7): face left, empty dark right for text; no badge, bottom-right kept clear."""
    src = cv2.imread(os.path.join(HERE, "gemini", "g7_king_thumb.png"))
    h, w = src.shape[:2]
    m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (int(0.912 * w), int(0.846 * h)), int(0.022 * w), 255, -1)
    src = cv2.inpaint(src, m, 7, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(src, cv2.COLOR_BGR2RGB))
    im = grade(cover(im, W, H, cx=0.46, cy=0.5, zoom=1.08), 1.25, 1.18)
    # lift the kundal so it is the brightest thing
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    kx, ky = 300, 470
    g = np.exp(-(((xx - kx) / 120) ** 2 + ((yy - ky) / 140) ** 2))[..., None]
    a = a * (1 + 0.18 * g)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im = vignette(im, 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([700, 40, 1260, 400], fill=(0, 0, 0, 70))
    text(d, (1235, 70), "ONLY FOR", 100, WHITE, "ra", 10)
    text(d, (1235, 180), "GIRLS?", 165, GOLD, "ra", 12)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    ims = {"t1": t1(), "t4": t4(), "t3": t3()}
    for k, im in ims.items():
        im.save(os.path.join(OUT, f"thumb_{k}.jpg"), quality=92)
    # preview: full size row + mobile-size (246x138) row
    big = Image.new("RGB", (3 * 640 + 40, 360 + 20 + 138 + 20), (30, 30, 30))
    for i, (k, im) in enumerate(ims.items()):
        big.paste(im.resize((640, 360), Image.LANCZOS), (10 + i * 650, 10))
        big.paste(im.resize((246, 138), Image.LANCZOS), (10 + i * 650, 390))
    big.save(os.path.join(OUT, "thumb_preview.jpg"), quality=90)
    print("ok")


if __name__ == "__main__":
    main()
