"""Burn subtitles by drawing them with PIL (RAQM shaping -> correct Hindi/Devanagari).
usage: python burn_subs_pil.py <video.mp4> <subs.srt> <out.mp4> [--vertical]"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from core import FFMPEG, FD
import burn_subs

def probe(video):
    ffprobe = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
    out = subprocess.check_output([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                   "-of", "csv=p=0", video]).decode().strip().split(",")
    w, h = int(out[0]), int(out[1]); a, b = out[2].split("/"); return w, h, float(a) / float(b)

def events(srt, maxc):
    burn_subs.MAXC = maxc
    ev = []
    for blk in open(srt, encoding="utf-8").read().strip().split("\n\n"):
        lines = blk.split("\n"); a, b = (burn_subs.sec(x) for x in lines[1].split(" --> "))
        cs = burn_subs.chunks(" ".join(lines[2:])); total = sum(len(c) + 4 for c in cs); t = a
        for c in cs:
            d = (b - a) * (len(c) + 4) / total; ev.append((t, t + d - 0.04, c)); t += d
    return ev

def render_sub(text, f, pad_x=22, pad_y=12):
    l, tp, r, bt = f.getbbox(text)
    w, h = r - l + 2 * pad_x, bt - tp + 2 * pad_y
    im = Image.new("RGBA", (w, h), (12, 10, 8, 175))
    ImageDraw.Draw(im).text((pad_x - l, pad_y - tp), text, font=f, fill=(255, 255, 255, 255))
    return im

if __name__ == "__main__":
    video, srt, out = sys.argv[1:4]
    vertical = "--vertical" in sys.argv
    W, H, fps = probe(video)
    size, maxc, bottom = (60, 26, 455) if vertical else (50, 44, 46)
    f = ImageFont.truetype(FD + "Nirmala.ttc", size, index=1, layout_engine=ImageFont.Layout.RAQM)
    ev = events(srt, maxc); cache = {}
    dec = subprocess.Popen([FFMPEG, "-v", "error", "-i", video, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-i", video, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    n, fs = 0, W * H * 3
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs: break
        t = n / fps; n += 1
        cur = next((c for a, b, c in ev if a <= t < b), None)
        if cur:
            if cur not in cache: cache[cur] = render_sub(cur, f)
            s = cache[cur]
            img = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
            img.alpha_composite(s, ((W - s.width) // 2, H - bottom - s.height))
            buf = img.convert("RGB").tobytes()
        enc.stdin.write(buf)
    enc.stdin.close(); dec.wait(); assert enc.wait() == 0
    print("burned", len(ev), "cues ->", out)
