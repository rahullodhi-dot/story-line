"""Reel 05 - Sati Pratha. Gemini scenes + Kokoro voice + camera moves + big text + karaoke captions."""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
sys.path.insert(0, ENG)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

PY = sys.executable
W, H, FPS = 1080, 1920, 30
# (caption text, spoken text, big on-screen text, camera move)
# (caption text, spoken text or None, big on-screen text, camera move, scene image)
LINES = [
    ("Did you know widows in India were once burned alive?", None, "BURNED ALIVE?", "push", 3),
    ("Want to know why it really happened?", None, "WHY?", "push-fast", 1),
    ("In parts of Bengal and Rajasthan, when a husband died,", None, "", "pan-left", 2),
    ("his wife was expected to burn on his pyre. They called it Sati.", None, "SATI", "push", 4),
    ("It was sold as a widow's greatest honour.", None, "HONOUR?", "pull", 16),
    ("But historians point to something darker. In Bengal, a widow could inherit her husband's property.",
     None, "PROPERTY", "push", 17),
    ("Many didn't choose. Some were held down with bamboo poles.", None, "", "pan-right", 5),
    ("Drums were beaten so no one could hear them scream.", None, "", "pull", 6),
    ("British records counted thousands of cases in Bengal alone.", None, "THOUSANDS", "push", 7),
    ("It's said a young Ram Mohan Roy watched his own sister-in-law burn.", None, "", "push", 8),
    ("He spent years fighting it.", None, "", "pan-left", 9),
    ("He proved the scriptures never demanded it.", None, "", "pull", 10),
    ("On 4th December 1829, Sati was banned.",
     "On the fourth of December, eighteen twenty-nine, Sati was banned.", "BANNED", "push", 11),
    ("Angry families appealed all the way to London. They lost.", None, "", "pan-right", 12),
    ("But in 1987, eighteen-year-old Roop Kanwar died on her husband's pyre in Rajasthan.",
     "But in nineteen eighty-seven, eighteen-year-old Roop Kanwar died on her husband's pyre in Rajasthan.", "1987", "pull", 13),
    ("Only then did India make even glorifying Sati a crime.", None, "A CRIME", "push", 14),
    ("One man started this fight. India took 158 years to finish it.",
     "One man started this fight. India took one hundred and fifty-eight years to finish it.", "158 YEARS", "push-slow", 15),
]
LEAD, GAP, TAIL = 0.05, 0.22, 0.35
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 voice
spoken = [l[1] or l[0] for l in LINES]
json.dump(spoken, open(os.path.join(B, "lines.json"), "w"))
run([PY, os.path.join(ENG, "tts.py"), os.path.join(B, "lines.json"), B, "bm_george", "en-gb", "1.12"])

# ---------- 2 narration + timing
parts, t, segs, sr = [], LEAD, [], 24000
parts.append(np.zeros(int(LEAD * sr), np.float32))
for i, l in enumerate(LINES):
    a, sr = sf.read(os.path.join(B, f"line{i:02d}.wav"), dtype="float32")
    # trim Kokoro's leading/trailing silence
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
json.dump({"title": "Sati", "takes": [{"take": "R", "lines": [{"id": i + 1, "text": l[0], "spoken": spoken[i]} for i, l in enumerate(LINES)]}]},
          open(os.path.join(HERE, "script.json"), "w"), indent=1)
print(f"narration {total:.2f}s")

# ---------- 3 shots
def prep(path):
    im = cv2.imread(path)
    h, w = im.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    cv2.circle(mask, (int(w * 0.842), int(h * 0.912)), int(w * 0.035), 255, -1)
    im = cv2.inpaint(im, mask, 7, cv2.INPAINT_TELEA)
    s = max(W / w, H / h) * 1.15
    big = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4)
    big = cv2.detailEnhance(big, sigma_s=6, sigma_r=0.08)
    return big


# vignette for a filmic finish
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
vig = np.clip(vig, 0.55, 1)[..., None]

clips = []
for i, l in enumerate(LINES):
    move = l[3]
    big = prep(os.path.join(HERE, "scenes", f"s{l[4]:02d}.png"))
    bh, bw = big.shape[:2]
    cover = max(W / bw, H / bh)              # scale at which big exactly covers the frame
    start = 0.0 if i == 0 else segs[i]["start"]
    end = segs[i + 1]["start"] if i + 1 < len(segs) else total
    n = int(round(end * FPS)) - int(round(start * FPS))
    out = os.path.join(B, f"shot{i:02d}.mp4"); clips.append(out)
    p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(n):
        k = f / max(n - 1, 1)
        e = k * k * (3 - 2 * k)
        z, dx = 1.0, 0.0
        if move == "push": z = 1.0 + 0.09 * e
        elif move == "push-fast": z = 1.0 + 0.16 * (1 - (1 - k) ** 3)
        elif move == "push-slow": z = 1.0 + 0.06 * e
        elif move == "pull": z = 1.10 - 0.10 * e
        elif move == "pan-left": z, dx = 1.08, (0.5 - e) * 0.07
        elif move == "pan-right": z, dx = 1.08, (e - 0.5) * 0.07
        sc = cover * z
        cx = bw / 2 + dx * bw
        cy = bh / 2
        M = np.float32([[sc, 0, W / 2 - cx * sc], [0, sc, H / 2 - cy * sc]])
        fr = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = (fr.astype(np.float32) * vig).astype(np.uint8)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    print("shot", i + 1, move, n, "frames")

# ---------- 4 join + audio
lst = os.path.join(B, "list.txt")
open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
music = os.path.join(ROOT, "story-of-bharat", "ep04", "reel3_cine", "audio", "bg_new.mp3")
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
     "-i", os.path.join(B, "narration.wav"), "-stream_loop", "-1", "-i", music,
     "-filter_complex", "[2:a]volume=0.11[m];[1:a]volume=1.0[v];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])

# ---------- 5 captions + big text
ass = os.path.join(B, "caps.ass")
wj = os.path.join(B, "caps.words.json")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
json.dump(words, open(wj, "w"), indent=1)
wc.build_ass(words, ass, W, H, y=1480, size=88)
big_style = "Style: Big,Segoe UI Black,190,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1\n"
txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
ev = []
for i, l in enumerate(LINES):
    if not l[2]:
        continue
    s = 0.0 if i == 0 else segs[i]["start"] + 0.05
    e = segs[i + 1]["start"] if i + 1 < len(segs) else total
    size = 190 if len(l[2]) <= 5 else (150 if len(l[2]) <= 9 else 112)
    ev.append(f"Dialogue: 1,{wc.t_ass(s)},{wc.t_ass(e)},Big,,0,0,0,,"
              r"{\an5\pos(540,380)\fs" + str(size) + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + l[2])
open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
final = os.path.join(OUT, "REEL05_Sati_Pratha.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total:.2f}s")
