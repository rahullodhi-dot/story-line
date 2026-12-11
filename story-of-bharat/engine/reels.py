"""Vertical 1080x1920 reel from a 16:9 part: blurred bg + centred video + hook title on top + big subtitles below.
usage: python reels.py <video.mp4> <subs.srt> <out.mp4> "<hook line 1>" "<hook line 2>" "<part label>" """
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from core import FFMPEG, FD
import burn_subs

RW, RH = 1080, 1920
VY = 640  # top of the 1080x608 video

def overlay_png(path, l1, l2, label):
    im = Image.new("RGBA", (RW, RH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if os.environ.get("REEL_HINDI"):
        L = ImageFont.Layout.RAQM
        fb = ImageFont.truetype(FD + "Nirmala.ttc", 74, index=1, layout_engine=L); fi = ImageFont.truetype(FD + "Nirmala.ttc", 38, index=0, layout_engine=L)
        fs = ImageFont.truetype(FD + "Nirmala.ttc", 34, index=1, layout_engine=L)
    else:
        fb = ImageFont.truetype(FD + "georgiab.ttf", 74); fi = ImageFont.truetype(FD + "georgiai.ttf", 38)
        fs = ImageFont.truetype(FD + "georgiab.ttf", 34)
    d.rounded_rectangle([60, 270, RW - 60, 600], radius=26, fill=(236, 224, 194, 238), outline=(48, 32, 22, 255), width=4)
    d.text((RW / 2, 345), label, font=fs, fill=(150, 32, 26), anchor="mm")
    d.text((RW / 2, 430), l1, font=fb, fill=(40, 26, 18), anchor="mm")
    d.text((RW / 2, 520), l2, font=fb, fill=(150, 32, 26), anchor="mm")
    cta = os.environ.get("REEL_CTA", "Full episode on YouTube  ·  Iitihasink")
    d.text((RW / 2, 1560), cta, font=fi, fill=(236, 224, 194), anchor="mm")
    im.save(path)

def ass_vertical(srt, ass):
    burn_subs.MAXC = 28
    n = burn_subs.build_ass(srt, ass)
    txt = open(ass, encoding="utf-8").read()
    txt = txt.replace("PlayResX: 1920", f"PlayResX: {RW}").replace("PlayResY: 1080", f"PlayResY: {RH}")
    fnt = os.environ.get("SUB_FONT", "Segoe UI Semibold")
    txt = txt.replace(f"{fnt},50,", f"{fnt},60,").replace(",2,80,80,46,1", ",2,60,60,455,1")
    open(ass, "w", encoding="utf-8").write(txt)
    return n

if __name__ == "__main__":
    video, srt, out, l1, l2, label = sys.argv[1:7]
    folder = os.path.dirname(os.path.abspath(video))
    base = os.path.splitext(os.path.basename(out))[0]
    png, ass = base + "_ov.png", base + "_v.ass"
    overlay_png(os.path.join(folder, png), l1, l2, label)
    ass_vertical(srt, os.path.join(folder, ass))
    fc = (f"[0:v]scale=-2:{RH},crop={RW}:{RH},boxblur=24:2,eq=brightness=-0.28:saturation=0.8[bg];"
          f"[0:v]scale={RW}:-2[fg];[bg][fg]overlay=0:{VY}[v1];[v1][1:v]overlay=0:0,ass={ass}:shaping=complex[v]")
    subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", "-i", os.path.basename(video), "-i", png, "-filter_complex", fc,
                           "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", os.path.abspath(out)], cwd=folder)
    print("reel ->", out)
