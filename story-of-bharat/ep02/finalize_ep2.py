"""Join Ep2 parts -> full video, chapters, thumbnail, and collect all upload files into UPLOAD/ (EP01 + EP02)."""
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "engine"))
from core import FFMPEG, FD
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
O = os.path.join(HERE, "out"); S = os.path.join(O, "with_subtitles")
PARTS = [("EP02_Part1_Bharat_Ka_Pehla_Insaan", "भारत का पहला इंसान"), ("EP02_Part2_Africa_Se_Bharat", "अफ़्रीका से भारत तक"),
         ("EP02_Part3_Bhimbetka", "भीमबेटका की गुफ़ाएँ"), ("EP02_Part4_Aapke_DNA_Ki_Kahani", "आपके DNA की कहानी")]
dur = lambda p: float(subprocess.check_output([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

# 1. full video
lst = os.path.join(O, "concat_ep2.txt")
open(lst, "w", encoding="utf-8").write("\n".join(f"file '{os.path.join(S, p + '_SUBS.mp4')}'" for p, _ in PARTS))
FULL = os.path.join(O, "EP02_FULL_Bharat_Ka_Pehla_Insaan_SUBS.mp4")
subprocess.check_call([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", FULL])
off, ch = 0.0, []
for p, name in PARTS:
    ch.append(f"{int(off) // 60}:{int(off) % 60:02} {name}"); off += dur(os.path.join(S, p + "_SUBS.mp4"))
print("full", round(dur(FULL), 1), "s"); print("\n".join(ch))

# 2. thumbnail
def hb(s): return ImageFont.truetype(FD + "Nirmala.ttc", s, index=1, layout_engine=ImageFont.Layout.RAQM)
bg = Image.open(os.path.join(HERE, "plates", "hook", "f00080.jpg")).convert("RGB")
bg = bg.crop((280, 0, 1920, 922)).resize((1920, 1080))
img = Image.new("RGB", (1920, 1080)); img.paste(bg, (0, 0))
shade = Image.new("L", (1920, 1080), 0); ImageDraw.Draw(shade).rectangle([0, 0, 1050, 1080], fill=170)
img.paste((0, 0, 0), (0, 0), shade.filter(ImageFilter.GaussianBlur(120)))
d = ImageDraw.Draw(img)
d.text((80, 300), "भारत का पहला", font=hb(150), fill=(245, 238, 220), stroke_width=10, stroke_fill=(10, 8, 6), anchor="lm")
d.text((80, 490), "इंसान कौन?", font=hb(170), fill=(255, 176, 60), stroke_width=12, stroke_fill=(10, 8, 6), anchor="lm")
d.rounded_rectangle([80, 640, 860, 740], radius=20, fill=(150, 32, 26))
d.text((470, 690), "15 लाख साल पुराना रहस्य", font=hb(56), fill=(255, 245, 230), anchor="mm")
TH = os.path.join(O, "EP02_thumbnail.jpg"); img.resize((1280, 720), Image.LANCZOS).save(TH, quality=92)

# 3. collect upload folder
UP = os.path.join(ROOT, "UPLOAD")
def put(src, dst_dir, name=None):
    os.makedirs(dst_dir, exist_ok=True)
    if os.path.exists(src): shutil.copy2(src, os.path.join(dst_dir, name or os.path.basename(src)))
    else: print("MISSING", src)
E2 = os.path.join(UP, "EP02_Bharat_Ka_Pehla_Insaan")
put(FULL, os.path.join(E2, "1_LONG_VIDEO_YouTube_Facebook"))
put(TH, os.path.join(E2, "1_LONG_VIDEO_YouTube_Facebook"))
open(os.path.join(E2, "1_LONG_VIDEO_YouTube_Facebook", "chapters.txt"), "w", encoding="utf-8").write("\n".join(ch) + "\n")
for i, (p, _) in enumerate(PARTS, 1):
    put(os.path.join(S, p + "_SUBS.mp4"), os.path.join(E2, "2_PARTS_16x9"))
    put(os.path.join(O, "reels", f"REEL_EP02_Part{i}.mp4"), os.path.join(E2, "3_REELS_SHORTS_9x16"))
E1o = os.path.join(ROOT, "ep01", "out"); E1 = os.path.join(UP, "EP01_When_India_Was_an_Island")
put(os.path.join(E1o, "with_subtitles", "EP01_FULL_When_India_Was_an_Island_SUBS.mp4"), os.path.join(E1, "1_LONG_VIDEO_YouTube_Facebook"))
put(os.path.join(E1o, "thumbnails", "YT_thumbnail_A_island.jpg"), os.path.join(E1, "1_LONG_VIDEO_YouTube_Facebook"))
put(os.path.join(E1o, "thumbnails", "YT_thumbnail_B_fossil.jpg"), os.path.join(E1, "1_LONG_VIDEO_YouTube_Facebook"))
put(os.path.join(E1o, "EP01_FULL_chapters.txt"), os.path.join(E1, "1_LONG_VIDEO_YouTube_Facebook"), "chapters.txt")
put(os.path.join(E1o, "UPLOAD_TEXT.md"), E1)
for n in ("EP01_Part1_The_Sea_at_the_Top_of_the_World", "EP01_Part2_The_Great_Escape", "EP01_Part3_The_Collision", "EP01_Part4_The_Birth_of_Bharat"):
    put(os.path.join(E1o, "with_subtitles", n + "_SUBS.mp4"), os.path.join(E1, "2_PARTS_16x9"))
for i in range(1, 5):
    put(os.path.join(E1o, "reels", f"REEL_Part{i}.mp4"), os.path.join(E1, "3_REELS_SHORTS_9x16"))
    put(os.path.join(E1o, "thumbnails", f"REEL_Part{i}_cover.jpg"), os.path.join(E1, "3_REELS_SHORTS_9x16"))
print("upload folder:", UP)
