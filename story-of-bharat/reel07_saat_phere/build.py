"""Reel 07 - Saat Phere. Pexels footage + Wikimedia paintings/photos + animated maps + Kokoro + karaoke captions."""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
sys.path.insert(0, ENG); sys.path.insert(0, HERE)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402
import maps7  # noqa: E402

PY = sys.executable
W, H, FPS = 1080, 1920, 30
ST, HI = os.path.join(HERE, "stock"), os.path.join(HERE, "hist")


def V(name, start=0.0, xc=0.5, speed=1.0, w=1.0): return ("vid", name, start, xc, speed, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)


# (caption, spoken or None, big text (str, or list = one per visual), visuals)
LINES = [
    ("Why do Hindu couples take exactly seven pheras?", None, "WHY 7?",
     [V("fire_flowers", 3.0, 0.5, w=0.5), V("couple_fire_ritual", 1.0, 0.35, w=0.5)]),
    ("Not five. Not nine.", None, ["NOT 5", "NOT 9"],
     [V("fire_tray", 0.5, 0.42), V("pour_fire", 10.0, 0.45)]),
    ("The answer is over two thousand years old.", None, "2,000 YEARS",
     [I("manuscript", "push", fit=1.3)]),
    ("Ancient texts said: walk seven steps with someone, and you become friends for life.", None, ["", "FRIENDS FOR LIFE"],
     [M("ganga", w=0.55), V("feet_attire", 2.0, 0.38, w=0.45)]),
    ("So the bride and groom take seven steps by the sacred fire. Each step is a promise.", None, ["", "7 PROMISES"],
     [V("ceremony_rituals", 20.0, 0.72, w=0.5), V("ghee_fire_pit", 2.0, 0.5, w=0.5)]),
    ("Step one: food. Step two: strength.", None, ["1 · FOOD", "2 · STRENGTH"],
     [V("rituals_fire_ceremony", 2.0, 0.5), I("s2_bhishma", "push")]),
    ("Step three: wealth. Step four: happiness.", None, ["3 · WEALTH", "4 · HAPPINESS"],
     [I("s3_lakshmi", "push"), I("s4_musicians", "pan-left", fit=1.5)]),
    ("Step five: children. Step six: a life together through every season.", None, ["5 · CHILDREN", "6 · SEASONS"],
     [I("s5_papa", "push", w=0.38), I("s6_shiva_parvati", "pull", w=0.62)]),
    ("And step seven? The most important one.", None, "7",
     [V("couple_fire_ritual", 6.0, 0.35)]),
    ("The groom says: \"Be my friend.\"", "The groom says: Be my friend.", "BE MY FRIEND",
     [V("holding_hands", 3.0, 0.5)]),
    ("Even Indian law says: the marriage becomes binding when the seventh step is taken.", None, "",
     [I("law_card", "push", w=0.45), I("law_card_hl", "push", w=0.55)]),
    ("Seven steps. One friendship. For life.", None, "FOR LIFE",
     [V("couple_walking", 1.0, 0.45, w=0.5), V("couple_hand_in_hand", 0.5, 0.5, w=0.5)]),
]
LEAD, GAP, TAIL = 0.05, 0.2, 0.3
SPEED = os.environ.get("SPEED", "1.08")
MUSIC = os.path.join(ROOT, "story-of-bharat", "bgMusic", os.environ.get("MUSIC", "px_indian-classical-kiravale.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.16"))
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 voice
spoken = [l[1] or l[0] for l in LINES]
json.dump(spoken, open(os.path.join(B, "lines.json"), "w"))
run([PY, os.path.join(ENG, "tts.py"), os.path.join(B, "lines.json"), B, "bm_george", "en-gb", SPEED])

# ---------- 2 narration + timing
parts, t, segs, sr = [np.zeros(int(LEAD * 24000), np.float32)], LEAD, [], 24000
for i, l in enumerate(LINES):
    a, sr = sf.read(os.path.join(B, f"line{i:02d}.wav"), dtype="float32")
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
    parts.append(a)
    segs.append({"id": i + 1, "caption": l[0], "vo": spoken[i], "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
    t += len(a) / sr
    pad = GAP if i < len(LINES) - 1 else TAIL
    parts.append(np.zeros(int(pad * sr), np.float32)); t += pad
total = t
sf.write(os.path.join(B, "narration.wav"), np.concatenate(parts), sr)
timing = {"total_duration": round(total, 3), "lead_in": LEAD, "tail_out": TAIL, "segments": segs}
os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
json.dump(timing, open(os.path.join(HERE, "audio", "timing.json"), "w"), indent=1)
json.dump({"title": "Saat Phere", "takes": [{"take": "R", "lines": [{"id": i + 1, "text": l[0], "spoken": spoken[i]} for i, l in enumerate(LINES)]}]},
          open(os.path.join(HERE, "script.json"), "w"), indent=1)
print(f"narration {total:.2f}s")

# ---------- 3 shots
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.55, 1)[..., None]


def ease(k): return k * k * (3 - 2 * k)


def cover(fr, xc, z=1.0):
    h, w = fr.shape[:2]
    s = max(W / w, H / h) * z
    cx = min(max(xc * w, W / 2 / s), w - W / 2 / s)
    M_ = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - h / 2 * s]])
    return cv2.warpAffine(fr, M_, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def vid_frames(name, start, xc, speed, n):
    cap = cv2.VideoCapture(os.path.join(ST, name + ".mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS); cnt = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    first = int(start * fps)
    if first + n * fps / FPS * speed >= cnt:          # clip too short from this start: back up
        first = max(0, int(cnt - n * fps / FPS * speed) - 2)
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    idx, cur, fr = first - 1, None, None
    for f in range(n):
        want = first + int(f * fps / FPS * speed)
        while idx < want:
            ok, nf = cap.read()
            if not ok: break
            idx += 1; fr = nf
        k = f / max(n - 1, 1)
        yield cover(fr, xc, 1.0 + 0.06 * ease(k))


def img_frames(name, move, fit, n):
    im = cv2.imread(os.path.join(HI, name + ".jpg"))
    h, w = im.shape[:2]
    bg = cover(im, 0.5, 1.0)
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 6, H // 6)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.45).astype(np.uint8)
    s0 = min(W * 0.94 / w, H * 0.80 / h) * fit       # fit inside frame, fit>1 lets wide images overflow for a pan
    for f in range(n):
        k = ease(f / max(n - 1, 1))
        z, dx = 1.0, 0.0
        if move == "push": z = 1.0 + 0.10 * k
        elif move == "pull": z = 1.10 - 0.10 * k
        elif move == "pan-left": dx = (0.5 - k) * max(0, w * s0 - W) * 0.9
        elif move == "pan-right": dx = (k - 0.5) * max(0, w * s0 - W) * 0.9
        s = s0 * z
        M_ = np.float32([[s, 0, W / 2 - w / 2 * s - dx], [0, s, H / 2 - h / 2 * s]])
        fg = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        mask = cv2.warpAffine(np.full((h, w), 255, np.uint8), M_, (W, H), flags=cv2.INTER_LINEAR)
        m = (mask.astype(np.float32) / 255)[..., None]
        yield (fg * m + bg * (1 - m)).astype(np.uint8)


def map_frames(name, n):
    for f in range(n):
        yield maps7.m_ganga(f / max(n - 1, 1))


clips = []
frame_edges = [0] + [int(round(segs[i + 1]["start"] * FPS)) for i in range(len(segs) - 1)] + [int(round(total * FPS))]
for i, l in enumerate(LINES):
    n_line = frame_edges[i + 1] - frame_edges[i]
    vis = l[3]
    ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
    cuts = np.round(np.cumsum(np.r_[0, ws]) * n_line).astype(int)
    out = os.path.join(B, f"shot{i:02d}.mp4"); clips.append(out)
    p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for j, v in enumerate(vis):
        n = cuts[j + 1] - cuts[j]
        if v[0] == "vid": gen = vid_frames(v[1], v[2], v[3], v[4], n)
        elif v[0] == "img": gen = img_frames(v[1], v[2], v[3], n)
        else: gen = map_frames(v[1], n)
        for fr in gen:
            fr = (fr.astype(np.float32) * vig).astype(np.uint8)
            p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    print("shot", i + 1, n_line, "frames", [v[1] for v in vis])

# ---------- 4 join + audio (music ducked under the voice)
lst = os.path.join(B, "list.txt")
open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
     "-i", os.path.join(B, "narration.wav"), "-stream_loop", "-1", "-i", MUSIC,
     "-filter_complex",
     f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=0.3[m0];[1:a]asplit[v][sc];"
     "[m0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[m];"
     "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])

# ---------- 5 captions + big text
ass = os.path.join(B, "caps.ass")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
wc.build_ass(words, ass, W, H, y=1480, size=88)
big_style = "Style: Big,Segoe UI Black,190,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1\n"
txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
ev = []
def big(text, s, e):
    size = 190 if len(text) <= 5 else (150 if len(text) <= 9 else 112)
    ev.append(f"Dialogue: 1,{wc.t_ass(s)},{wc.t_ass(e)},Big,,0,0,0,,"
              r"{\an5\pos(540,380)\fs" + str(size) + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + text)
for i, l in enumerate(LINES):
    s0 = 0.0 if i == 0 else segs[i]["start"] + 0.05
    e0 = segs[i + 1]["start"] if i + 1 < len(segs) else total
    if isinstance(l[2], list):
        ws = np.array([v[5] for v in l[3]], float); ws /= ws.sum(); edges = s0 + np.cumsum(np.r_[0, ws]) * (e0 - s0)
        for j, tx in enumerate(l[2]):
            if tx: big(tx, edges[j], edges[j + 1])
    elif l[2]:
        big(l[2], s0, e0)
open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
final = os.path.join(OUT, "REEL07_Saat_Phere.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total:.2f}s")
