"""Reel 10 - Banaras (11 crore visits in 2024). Based on Reel 09. Same look as Reel 06 (Chai-Samosa):
Pexels footage + Wikimedia/Met art + a few Gemini paintings + animated maps
+ ElevenLabs Ruhaan voice + karaoke captions + big top text.

    python build_reels.py A        (or B)
Env: TTS=kokoro for a free draft; SPEED (ElevenLabs 0.7-1.2, default 1.1).
"""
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
import maps10  # noqa: E402

PY = sys.executable
W, H, FPS = 1080, 1920, 30
ST, HI = os.path.join(HERE, "stock"), os.path.join(HERE, "hist")


def V(name, start=0.0, xc=0.5, speed=1.0, w=1.0): return ("vid", name, start, xc, speed, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)   # image filling the frame


# (caption, spoken, big text, visuals). Spoken text must match lines.json (ElevenLabs cache).
# Big text uses a backslash-N for a line break (ASS).
SP = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8"))
LINES = [
 ("More visits than Germany's entire population.", SP[0], "MORE VISITS THAN\\NGERMANY'S POPULATION",
  [V("30721565", 3.0, 0.55, w=0.45), M("germany", w=0.55)]),
 ("That's what Banaras got in 2024. 11 crore. Why?", SP[1], "11 CRORE IN 2024.\\NWHY?",
  [V("31199546", 0.5, 0.5, w=0.5), V("31167600", 0.5, 0.5, w=0.5)]),
 ("Five reasons. The last one only opened in 2021.", SP[2], "5 REASONS",
  [V("34981439", 0.5, 0.5, w=0.5), V("36119995", 1.0, 0.5, w=0.5)]),
 ("One. It's one of the oldest living cities on earth.", SP[3], "1. OLDEST\\NLIVING CITY",
  [V("36084510", 2.0, 0.5, w=0.5), I("benares_old_photo_0", "pan-right", w=0.5, fit=1.6)]),
 ("Mark Twain called it older even than legend.", SP[4], '"...OLDER EVEN\\NTHAN LEGEND"',
  [I("twain_1890s_0", "push", w=0.45), I("benares_paint2_4", "pan-left", w=0.55, fit=1.5)]),
 ("Two. Every evening, the Ganga aarti lights up Dashashwamedh Ghat.", SP[5], "2. GANGA AARTI",
  [V("39594628", 1.0, 0.5, w=0.5), V("35211616", 2.0, 0.5, w=0.5)]),
 ("Three. Hindus believe dying in Kashi brings moksha.", SP[6], "3. MOKSHA",
  [V("35572992", 0.5, 0.5, w=0.55), V("28867327", 1.0, 0.5, w=0.45)]),
 ("On its 80-plus ghats, life and death happen in the open.", SP[7], "80+ GHATS",
  [V("20143633", 1.0, 0.5, w=0.5), V("18821579", 5.0, 0.5, w=0.5)]),
 ("Four. About 10 km away, at Sarnath, the Buddha gave his first sermon.", SP[8], "4. SARNATH",
  [V("37388783", 0.5, 0.5, w=0.5), V("34316646", 1.0, 0.5, w=0.5)]),
 ("And five. In 2019, Banaras logged nearly 68 lakh visits.", SP[9], "2019: 68 LAKH",
  [V("36825003", 1.0, 0.5, w=0.55), V("35680979", 1.0, 0.5, w=0.45)]),
 ("Then, in December 2021, a new corridor linked Kashi Vishwanath temple to the Ganga.", SP[10], "5. THE CORRIDOR\\N(2021)",
  [C("corridor2_0", "push", w=0.5, xc=0.45), C("vishwanath_temple_2", "push", w=0.5, xc=0.5)]),
 ("Since then, visits have soared.", SP[11], "",
  [V("31199542", 0.5, 0.5)]),
 ("By 2024? 11 crore.", SP[12], "2024: 11 CRORE",
  [V("16668745", 2.0, 0.5, w=0.6), V("30721565", 3.0, 0.55, w=0.4)]),
]
LEAD, GAP, TAIL = 0.05, 0.25, float(os.environ.get("TAIL", "0.15"))
TTS = os.environ.get("TTS", "eleven")
SPEED = os.environ.get("SPEED", "1.1" if TTS == "eleven" else "1.08")
MUSIC = os.path.join(ROOT, "story-of-bharat", "bgMusic", os.environ.get("MUSIC", "px_indian-classical-kiravale.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.16"))
B = os.path.join(HERE, "build_reel"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 voice
spoken = [l[1] or l[0] for l in LINES]
json.dump(spoken, open(os.path.join(B, "lines.json"), "w"))
if TTS == "eleven":
    run([PY, os.path.join(ENG, "tts_eleven.py"), os.path.join(B, "lines.json"), B, "", "", SPEED])
else:
    run([PY, os.path.join(ENG, "tts.py"), os.path.join(B, "lines.json"), B, "bm_george", "en-gb", SPEED])

# ---------- 2 narration + timing
parts, t, segs = [np.zeros(int(LEAD * 24000), np.float32)], LEAD, []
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
json.dump(timing, open(os.path.join(B, "timing.json"), "w"), indent=1)
print(f"narration {total:.2f}s")
if os.environ.get("AUDIO_ONLY"):
    sys.exit(0)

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
    if first + n * fps / FPS * speed >= cnt:
        first = max(0, int(cnt - n * fps / FPS * speed) - 2)
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    idx, fr = first - 1, None
    for f in range(n):
        want = first + int(f * fps / FPS * speed)
        while idx < want:
            ok, nf = cap.read()
            if not ok: break
            idx += 1; fr = nf
        yield cover(fr, xc, 1.0 + 0.06 * ease(f / max(n - 1, 1)))


def cover_frames(name, move, xc, n):
    im = cv2.imread(os.path.join(HI, name + ".jpg"))
    for f in range(n):
        k = ease(f / max(n - 1, 1))
        z = 1.0 + 0.12 * k if move == "push" else 1.12 - 0.12 * k
        yield cover(im, xc, z)


def img_frames(name, move, fit, n):
    im = cv2.imread(os.path.join(HI, name + ".jpg"))
    h, w = im.shape[:2]
    bg = cover(im, 0.5, 1.0)
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 6, H // 6)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.45).astype(np.uint8)
    s0 = min(W * 0.94 / w, H * 0.80 / h) * fit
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
        yield maps10.MAPS[name](f / max(n - 1, 1))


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
        elif v[0] == "cover": gen = cover_frames(v[1], v[2], v[3], n)
        else: gen = map_frames(v[1], n)
        for fr in gen:
            p.stdin.write((fr.astype(np.float32) * vig).astype(np.uint8).tobytes())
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
for i, l in enumerate(LINES):
    if not l[2]:
        continue
    s = 0.0 if i == 0 else segs[i]["start"] + 0.05
    e = segs[i + 1]["start"] if i + 1 < len(segs) else total
    n = max(len(x) for x in l[2].split("\\N"))
    size = 190 if n <= 5 else (150 if n <= 9 else (112 if n <= 16 else 96))
    ev.append(f"Dialogue: 1,{wc.t_ass(s)},{wc.t_ass(e)},Big,,0,0,0,,"
              r"{\an5\pos(540,380)\fs" + str(size) + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + l[2])
open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
final = os.path.join(OUT, "REEL10_Banaras.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total:.2f}s")
