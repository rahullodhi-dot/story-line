"""Vertical 1080x1920 covers for Reel 06 (Chai-Samosa) and Reel 07 (Saat Phere), from the stock footage."""
import os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
SOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SOB, "reel05_sati"))
W, H = 1080, 1920
YEL, RED, WHITE = (255, 208, 60), (235, 45, 35), (255, 255, 255)
exec(open(os.path.join(SOB, "reel05_sati", "thumbs.py"), encoding="utf-8").read().split("def make(")[0].split("def scene(")[0])
src = open(os.path.join(SOB, "reel05_sati", "thumbs.py"), encoding="utf-8").read()
exec("def shade(" + src.split("def shade(")[1].split("def make(")[0])


def frame(path, t, xc=0.5, zoom=1.0):
    cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
    h, w = fr.shape[:2]; s = max(W / w, H / h) * zoom
    fr = cv2.resize(fr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    bh, bw = fr.shape[:2]
    x0 = int(np.clip(xc * bw - W / 2, 0, bw - W)); y0 = (bh - H) // 2
    fr = cv2.detailEnhance(fr[y0:y0 + H, x0:x0 + W], sigma_s=6, sigma_r=0.06)
    return Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))


def make(out, clip, t, xc, top, sub, bottom=None, zoom=1.0):
    img = shade(frame(clip, t, xc, zoom)); d = ImageDraw.Draw(img); y = 130
    for s, size, col in top:
        text(d, s, y, size, col); y += int(size * 1.08)
    if bottom:
        text(d, bottom[0], H - 300 - int(bottom[1] * 1.1), bottom[1], bottom[2])
    if sub:
        text(d, sub, H - 260, 92, WHITE, font=BLACK, stroke=8)
    img.save(out, quality=95); return out


S6, S7 = os.path.join(SOB, "reel06_chai_samosa", "stock"), os.path.join(SOB, "reel07_saat_phere", "stock")
U6, U7 = os.path.join(SOB, "UPLOAD", "REEL06_Chai_Samosa"), os.path.join(SOB, "UPLOAD", "REEL07_Saat_Phere")
ps = [
    make(os.path.join(U6, "THUMB_A_not_indian.jpg"), os.path.join(S6, "samosa_fry1.mp4"), 2, 0.5,
         [("NOT INDIAN?", 210, YEL)], "THE SAMOSA'S SECRET", bottom=("WHY?", 230, RED), zoom=1.1),
    make(os.path.join(U6, "THUMB_B_foreign_combo.jpg"), os.path.join(S6, "chai_with_snack.mp4"), 3, 0.33,
         [("CHAI + SAMOSA", 170, WHITE), ("FOREIGN?", 240, YEL)], "INDIAN FOOD HISTORY"),
    make(os.path.join(U7, "THUMB_A_why_7.jpg"), os.path.join(S7, "fire_flowers.mp4"), 5, 0.5,
         [("WHY 7", 250, YEL), ("PHERAS?", 220, WHITE)], "NOT 5. NOT 9.", zoom=1.05),
    make(os.path.join(U7, "THUMB_B_7th_step.jpg"), os.path.join(S7, "holding_hands.mp4"), 4, 0.5,
         [("THE 7TH STEP", 170, YEL), ("SECRET", 230, WHITE)], "SAAT PHERE KA MATLAB"),
]
cv2.imwrite(os.path.join(HERE, "thumbs_sheet.jpg"), np.hstack([cv2.resize(cv2.imread(p), (360, 640)) for p in ps]))
print("\n".join(ps))
