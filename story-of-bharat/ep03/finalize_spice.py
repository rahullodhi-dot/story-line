"""Join Spice Saga parts -> full video + chapters + thumbnail, copy into UPLOAD/EP03_The_Spice_Saga."""
import os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "engine"))
from core import FFMPEG, FD
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
O = os.path.join(HERE, "out"); S = os.path.join(O, "with_subtitles")
PARTS = [("SPICE_Part1_Black_Pepper", "Black Pepper"), ("SPICE_Part2_Turmeric_Ginger", "Turmeric & Ginger"), ("SPICE_Part3_Cardamom", "Cardamom"),
         ("SPICE_Part4_Chilli", "Chilli"), ("SPICE_Part5_The_Spice_Wars", "The Spice Wars")]
dur = lambda p: float(subprocess.check_output([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())
lst = os.path.join(O, "concat_spice.txt")
open(lst, "w").write("\n".join(f"file '{os.path.join(S, p + '_SUBS.mp4')}'" for p, _ in PARTS))
FULL = os.path.join(O, "SPICE_SAGA_FULL_SUBS.mp4")
subprocess.check_call([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", FULL])
off, ch = 0.0, []
for p, n in PARTS:
    ch.append(f"{int(off) // 60}:{int(off) % 60:02} {n}"); off += dur(os.path.join(S, p + "_SUBS.mp4"))
print("full", round(dur(FULL), 1)); print("\n".join(ch))

def heavy(s):
    for f in ("seguibl.ttf", "arialbd.ttf"):
        if os.path.exists(FD + f): return ImageFont.truetype(FD + f, s)
from PIL import ImageEnhance
bg = ImageEnhance.Brightness(Image.open(os.path.join(HERE, "plates", "g_route", "f00150.jpg")).convert("RGB")).enhance(1.6)
img = Image.new("RGB", (1920, 1080)); img.paste(bg.crop((380, 0, 1920, 866)).resize((1920, 1080)), (0, 0))
sh = Image.new("L", (1920, 1080), 0); ImageDraw.Draw(sh).rectangle([0, 0, 1000, 1080], fill=140)
img.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(120)))
d = ImageDraw.Draw(img)
d.text((80, 300), "THEY CAME", font=heavy(160), fill=(245, 238, 220), stroke_width=12, stroke_fill=(10, 8, 6), anchor="lm")
d.text((80, 480), "FOR PEPPER", font=heavy(170), fill=(255, 176, 60), stroke_width=12, stroke_fill=(10, 8, 6), anchor="lm")
d.rounded_rectangle([80, 620, 900, 720], radius=20, fill=(150, 32, 26))
d.text((490, 670), "HOW SPICES CHANGED INDIA", font=heavy(50), fill=(255, 245, 230), anchor="mm")
TH = os.path.join(O, "SPICE_SAGA_thumbnail.jpg"); img.resize((1280, 720), Image.LANCZOS).save(TH, quality=92)

UP = os.path.join(ROOT, "UPLOAD", "EP03_The_Spice_Saga"); L = os.path.join(UP, "1_LONG_VIDEO_YouTube_Facebook")
os.makedirs(L, exist_ok=True); os.makedirs(os.path.join(UP, "2_PARTS_16x9"), exist_ok=True); os.makedirs(os.path.join(UP, "3_REELS_SHORTS_9x16"), exist_ok=True)
shutil.copy2(FULL, L); shutil.copy2(TH, L)
open(os.path.join(L, "chapters.txt"), "w").write("\n".join(ch) + "\n")
for i, (p, _) in enumerate(PARTS, 1):
    shutil.copy2(os.path.join(S, p + "_SUBS.mp4"), os.path.join(UP, "2_PARTS_16x9"))
    shutil.copy2(os.path.join(O, "reels", f"REEL_SPICE_Part{i}.mp4"), os.path.join(UP, "3_REELS_SHORTS_9x16"))
print("ok", UP)
