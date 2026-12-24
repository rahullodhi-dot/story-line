"""Karaoke captions for Devanagari, drawn with PIL + raqm (correct conjuncts and matras).
libass in our ffmpeg build breaks Hindi shaping (dotted circles), so Hindi reels burn
captions here instead: same 1-3 word chunks and yellow active word as word_captions.py.
"""
import os, subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from core import FFMPEG
import word_captions as wc

FONT = "C:/Windows/Fonts/Nirmala.ttc"   # index 1 = Nirmala UI Bold
WHITE, YELLOW = (255, 255, 255, 255), (255, 215, 54, 255)


def _font(size):
    for idx in (1, 0):
        try:
            return ImageFont.truetype(FONT, size, index=idx, layout_engine=ImageFont.Layout.RAQM)
        except OSError:
            continue
    raise OSError(FONT)


def _render(group, active, W, size):
    """RGBA strip with the chunk centred; the active word is yellow and slightly larger."""
    words = [w["w"] for w in group]
    while True:   # shrink long chunks until they fit inside 92% of the width
        f, fb = _font(size), _font(int(size * 1.08))
        fonts = [fb if i == active else f for i in range(len(words))]
        space = size * 0.32
        widths = [ft.getlength(w, direction="ltr", language="hi") for w, ft in zip(words, fonts)]
        total = sum(widths) + space * (len(words) - 1)
        if total <= W * 0.92 or size <= 48:
            break
        size = int(size * 0.92)
    h = int(size * 2.1)
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = (W - total) / 2
    for i, (w, ft, wd) in enumerate(zip(words, fonts, widths)):
        d.text((x, h / 2), w, font=ft, fill=YELLOW if i == active else WHITE, anchor="lm",
               stroke_width=max(4, size // 12), stroke_fill=(0, 0, 0, 255), language="hi")
        x += wd + space
    return im


def burn(video, words, out, y=1480, size=96, mx=3, W=1080, H=1920, fps=30):
    groups = wc.chunk(words, mx)
    events = []   # (start, end, group index, active word)
    for gi, g in enumerate(groups):
        g_end = g[-1]["e"] + 0.15
        if gi + 1 < len(groups):
            g_end = min(g_end + 0.35, groups[gi + 1][0]["s"])
        for wi, w in enumerate(g):
            s = g[0]["s"] if wi == 0 else w["s"]
            e = g[wi + 1]["s"] if wi + 1 < len(g) else g_end
            if e > s:
                events.append((s, e, gi, wi))
    cache = {}
    cap = cv2.VideoCapture(video)
    tmp = out + ".tmp.mp4"
    p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-i", video, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                          "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", tmp], stdin=subprocess.PIPE)
    n, k = 0, 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        t = n / fps
        while k < len(events) and events[k][1] <= t:
            k += 1
        if k < len(events) and events[k][0] <= t:
            key = events[k][2:]
            if key not in cache:
                cache[key] = np.array(_render(groups[key[0]], key[1], W, size))
            strip = cache[key]
            y0 = int(y - strip.shape[0] / 2)
            a = strip[..., 3:4].astype(np.float32) / 255
            roi = fr[y0:y0 + strip.shape[0]].astype(np.float32)
            fr[y0:y0 + strip.shape[0]] = (roi * (1 - a) + strip[..., 2::-1].astype(np.float32) * a).astype(np.uint8)
        p.stdin.write(fr.tobytes())
        n += 1
    cap.release(); p.stdin.close(); p.wait()
    os.replace(tmp, out)
    return len(events)
