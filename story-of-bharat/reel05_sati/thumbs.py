"""Vertical 1080x1920 cover/thumbnail options for Reel 05."""
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "UPLOAD", "REEL05_Sati_Pratha")
W, H = 1080, 1920
BLACK = "C:/Windows/Fonts/seguibl.ttf"
IMPACT = "C:/Windows/Fonts/impact.ttf"
YEL, RED, WHITE = (255, 208, 60), (235, 45, 35), (255, 255, 255)


def scene(n, zoom=1.0, cx=0.5, cy=0.5):
    im = cv2.imread(os.path.join(HERE, "scenes", f"s{n:02d}.png"))
    h, w = im.shape[:2]
    m = np.zeros((h, w), np.uint8)
    cv2.circle(m, (int(w * 0.842), int(h * 0.912)), int(w * 0.035), 255, -1)
    im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
    s = max(W / w, H / h) * zoom
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.detailEnhance(im, sigma_s=6, sigma_r=0.08)
    bh, bw = im.shape[:2]
    x0 = int(np.clip(cx * bw - W / 2, 0, bw - W)); y0 = int(np.clip(cy * bh - H / 2, 0, bh - H))
    im = im[y0:y0 + H, x0:x0 + W]
    return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))


def shade(img, top=0.42, bottom=0.25):
    a = np.zeros((H, 1), np.float32)
    t = int(H * top); b = int(H * bottom)
    a[:t, 0] = np.linspace(0.85, 0, t)
    a[H - b:, 0] = np.linspace(0, 0.85, b)
    arr = np.asarray(img).astype(np.float32) * (1 - a[..., None])
    return Image.fromarray(arr.astype(np.uint8))


def text(d, s, y, size, fill, font=IMPACT, stroke=10):
    f = ImageFont.truetype(font, size)
    while d.textlength(s, font=f) > W - 70:
        size -= 6; f = ImageFont.truetype(font, size)
    x = (W - d.textlength(s, font=f)) / 2
    d.text((x + 6, y + 8), s, font=f, fill=(0, 0, 0))
    d.text((x, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


def make(name, n, lines, sub, zoom=1.12, cx=0.5, cy=0.45, bottom=None):
    img = shade(scene(n, zoom, cx, cy))
    d = ImageDraw.Draw(img)
    y = 120
    for s, size, col in lines:
        text(d, s, y, size, col); y += int(size * 1.08)
    if bottom:
        text(d, bottom[0], H - 300 - int(bottom[1] * 1.1), bottom[1], bottom[2])
    if sub:
        text(d, sub, H - 260, 92, WHITE, font=BLACK, stroke=8)
    p = os.path.join(OUT, name)
    img.save(p, quality=95)
    return p


ps = [
    make("THUMB_A_burned_alive.jpg", 3, [("BURNED ALIVE?", 200, YEL)], "SATI PRATHA", zoom=1.3, cx=0.52, cy=0.42,
         bottom=("WHY?", 230, RED)),
    make("THUMB_B_honour.jpg", 16, [("THEY CALLED IT", 130, WHITE), ("HONOUR", 250, YEL)], "THE TRUTH OF SATI", zoom=1.15, cx=0.45, cy=0.5),
    make("THUMB_C_158_years.jpg", 8, [("1 MAN.", 230, YEL), ("158 YEARS.", 200, RED)], "THE FIGHT AGAINST SATI", zoom=1.15, cx=0.5, cy=0.5),
]
sheet = np.hstack([cv2.resize(cv2.imread(p), (360, 640)) for p in ps])
cv2.imwrite(os.path.join(HERE, "thumbs_sheet.jpg"), sheet)
print("\n".join(ps))
