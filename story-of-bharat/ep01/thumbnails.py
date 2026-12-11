"""YouTube thumbnails (1280x720) for Ep1 full video: A = globe/island, B = sea fossil on Everest."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from core import *  # noqa
from geo import Globe
from kit import paint_globe, space, place

OUT = os.path.join(HERE, "out", "thumbnails"); os.makedirs(OUT, exist_ok=True)
def heavy(size):
    for f in ("seguibl.ttf", "arialbd.ttf"):
        if os.path.exists(FD + f): return ImageFont.truetype(FD + f, size)

def outlined(d, xy, text, f, fill, stroke=(10, 8, 6), sw=10, anchor="lm"):
    d.text(xy, text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)

# ---------- A: globe
G = Globe(560, cx=1380, cy=560)
cv = space(1.0)
paint_globe(cv, G, 80, -18, 70, india_glow=0.75)
c = place(G, 80, 501, -18, 70)
if c: blob(cv, c[0], c[1], 260, (255, 140, 60), 0.35)
img = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)
outlined(d, (90, 300), "INDIA WAS", heavy(140), (245, 238, 220))
outlined(d, (90, 470), "AN ISLAND", heavy(160), (255, 176, 60))
d.rounded_rectangle([90, 590, 760, 680], radius=18, fill=(150, 32, 26))
d.text((425, 635), "80 MILLION YEARS AGO", font=heavy(52), fill=(255, 245, 230), anchor="mm")
if c:
    tip = (c[0] - 10, c[1] + 110); s0 = (c[0] - 200, c[1] + 330)
    d.line([s0, tip], fill=(255, 176, 60), width=14)
    a = math.atan2(tip[1] - s0[1], tip[0] - s0[0])
    d.polygon([tip, (tip[0] - 50 * math.cos(a - 0.5), tip[1] - 50 * math.sin(a - 0.5)), (tip[0] - 50 * math.cos(a + 0.5), tip[1] - 50 * math.sin(a + 0.5))], fill=(255, 176, 60))
img.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "YT_thumbnail_A_island.jpg"), quality=92)

# ---------- B: sea fossil on Everest
cv = PAPER.copy()
cv *= np.linspace(0.55, 1.0, H, dtype=np.float32)[:, None, None]
import random
rng = random.Random(3)
ridge = [(0, H)] + [(x, 760 - (520 * math.exp(-((x - 1350) / 330) ** 2)) - abs(math.sin(x / 90)) * 60 - rng.uniform(0, 25)) for x in range(0, W + 1, 24)] + [(W, H)]
comp(cv, mk(lambda d: d.polygon(ridge, fill=255)), (70, 52, 40), 1)
snow = [(x, y) for x, y in ridge[1:-1] if y < 420]
if snow:
    comp(cv, mk(lambda d: d.polygon([(snow[0][0], 430)] + snow + [(snow[-1][0], 430)], fill=255)), (240, 240, 245), 0.9)
img = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
cx, cy, r = 1350, 330, 150
d.ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20], fill=(150, 32, 26))
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 180, 120))
pts = []
for i in range(300):
    th = i / 300 * 4.2 * math.pi; rr = (r - 15) * math.exp(0.19 * (th - 4.2 * math.pi)); pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
d.line(pts, fill=(70, 45, 25), width=12, joint="curve")
outlined(d, (80, 300), "SEA FOSSILS", heavy(150), (245, 238, 220))
outlined(d, (80, 470), "ON EVEREST?", heavy(150), (255, 176, 60))
d.rounded_rectangle([80, 590, 700, 680], radius=18, fill=(150, 32, 26))
d.text((390, 635), "HOW INDIA WAS BORN", font=heavy(50), fill=(255, 245, 230), anchor="mm")
img.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "YT_thumbnail_B_fossil.jpg"), quality=92)
print("ok")
