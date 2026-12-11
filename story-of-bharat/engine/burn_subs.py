"""Burn readable subtitles into videos. Splits long SRT cues into short one-line chunks (timed by character share).
usage: python burn_subs.py <video.mp4> <subs.srt> <out.mp4>"""
import os, re, subprocess, sys
from core import FFMPEG

MAXC = 44

def sec(s):
    h, m, r = s.strip().split(":"); s2, ms = r.split(","); return int(h) * 3600 + int(m) * 60 + int(s2) + int(ms) / 1000

def ass_t(x):
    cs = int(round(x * 100)); return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"

def chunks(text):
    text = re.sub(r"\.\.\.", "…", text)
    sents = re.split(r"(?<=[.!?…:;])\s+", text.strip())
    out = []
    for s in sents:
        words, cur = s.split(), ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > MAXC:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur: out.append(cur)
    # avoid tiny trailing chunk
    merged = []
    for c in out:
        if merged and len(c) < 12 and len(merged[-1]) + 1 + len(c) <= MAXC + 8 and not merged[-1].endswith((".", "?", "!", "…")):
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged

def build_ass(srt, ass):
    events = []
    for blk in open(srt, encoding="utf-8").read().strip().split("\n\n"):
        lines = blk.split("\n"); a, b = (sec(x) for x in lines[1].split(" --> "))
        cs = chunks(" ".join(lines[2:])); total = sum(len(c) + 4 for c in cs); t = a
        for c in cs:
            d = (b - a) * (len(c) + 4) / total
            events.append((t, t + d - 0.04, c)); t += d
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Segoe UI Semibold,50,&H00FFFFFF,&H00FFFFFF,&H50100C0A,&H00000000,0,0,0,0,100,100,0.5,0,3,12,0,2,80,80,46,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    head = head.replace("Segoe UI Semibold", os.environ.get("SUB_FONT", "Segoe UI Semibold"))
    with open(ass, "w", encoding="utf-8") as f:
        f.write(head)
        for a, b, c in events:
            f.write(f"Dialogue: 0,{ass_t(a)},{ass_t(b)},Sub,,0,0,0,,{c}\n")
    return len(events)

if __name__ == "__main__":
    video, srt, out = sys.argv[1:4]
    folder = os.path.dirname(os.path.abspath(video))
    ass = os.path.splitext(os.path.basename(out))[0] + ".ass"
    n = build_ass(srt, os.path.join(folder, ass))
    subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", "-i", os.path.basename(video), "-vf", f"ass={ass}:shaping=complex",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "copy", "-movflags", "+faststart", os.path.abspath(out)], cwd=folder)
    print("burned", n, "cues ->", out)
