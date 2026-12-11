"""Reel 09 A/B - Karnavedha. Same look as Reel 06 (Chai-Samosa):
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
import maps9  # noqa: E402

PY = sys.executable
W, H, FPS = 1080, 1920, 30
ST, HI = os.path.join(HERE, "stock"), os.path.join(HERE, "hist")
REEL = (sys.argv[1] if len(sys.argv) > 1 else "A").upper()


def V(name, start=0.0, xc=0.5, speed=1.0, w=1.0): return ("vid", name, start, xc, speed, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)   # image filling the frame


# (caption, spoken or None, big text, visuals)
REELS = {
 "A": [
  ("Earrings only for girls? Then why did Karna, Ram and Krishna wear them?", None, "ONLY FOR GIRLS?",
   [C("met_kundal", "push", w=0.45), I("karna_0", "push", w=0.3), I("rama_1", "pull", w=0.25)]),
  ("Kings and gods, carved in stone. Many with heavy kundal.", None, "KUNDAL",
   [I("hoysala_kundal_1", "push", w=0.5), I("shiva_kundal_3", "pull", w=0.5)]),
  ("Karna was born with his. Most people got theirs through Karnavedha, a Hindu sanskar.",
   "Karna was born with his. Most people got theirs through Karna-vaydha, a Hindu sanskar.", "KARNAVEDHA",
   [C("g1_karna_gives", "push", w=0.5, xc=0.4), V("8855212", 1.0, 0.5, w=0.5)]),
  ("Done for boys and girls alike.", None, "BOYS & GIRLS",
   [V("6386598", 1.0, 0.5)]),
  ("Its rules even appear in a surgery book, around two thousand years old.", None, "2,000 YEARS",
   [I("sushruta_manuscript_0", "push")]),
  ("The Sushruta Samhita.", None, "",
   [M("kashi", w=0.6), I("sushruta_statue_2", "push", w=0.4)]),
  ("Pierce the ears on an auspicious day.", None, "",
   [V("34579325", 0.5, 0.5)]),
  ("For a boy, the right ear first. For a girl, the left.", None, "RIGHT EAR FIRST",
   [V("7477554", 0.5, 0.5)]),
  ("Why? To protect the child from evil influences. And for beauty.", None, "PROTECTION",
   [V("8810905", 0.5, 0.5, w=0.5), V("10835737", 0.5, 0.5, w=0.5)]),
  ("Look at the earlobes on old statues. Stretched long.", None, "STRETCHED",
   [I("buddha_ears2_3", "push")]),
  ("Some earrings were so heavy, they stretched the lobe almost to the shoulders.", None, "",
   [C("g4_king_kundal", "push", xc=0.3)]),
  ("And a stretched lobe could split.", None, "SPLIT",
   [V("8844353", 0.5, 0.5)]),
  ("Sushruta's book gives fifteen ways to repair it.", None, "15 WAYS",
   [I("sushruta_manuscript_0", "pan-right", w=0.5, fit=1.6), V("7584846", 0.5, 0.5, w=0.5)]),
  ("But his book hides something bigger. A way to rebuild a cut-off nose.", None, "A NEW NOSE",
   [C("g5_sushruta_leaf", "push", xc=0.6)]),
  ("One day, London would copy India's nose surgery.", None, "LONDON?",
   [M("pune_london", w=0.6), I("gentlemans_magazine_0", "push", w=0.4)]),
  ("How? It starts with a war, and a bullock driver who lost his nose.", None, "HOW?",
   [I("seringapatam_0", "push", w=0.5), C("g6_pune_1793", "push", w=0.5, xc=0.35)]),
  ("Subscribe, and watch the next part.", None, "NEXT PART",
   [I("gentlemans_magazine_0", "push")]),
 ],
 "B": [
  ("Did you know a London surgeon copied a nose surgery from India?", None, "LONDON COPIED INDIA?",
   [V("7299420", 0.3, 0.5, w=0.5), I("gentlemans_magazine_0", "push", w=0.5)]),
  ("Want to know why?", None, "",
   [I("carpue_5", "push")]),
  ("Around two thousand years ago, an Indian book described how to rebuild a nose.", None, "2,000 YEARS AGO",
   [I("sushruta_manuscript_0", "pull")]),
  ("The Sushruta Samhita.", None, "",
   [M("kashi", w=0.6), I("sushruta_statue_2", "push", w=0.4)]),
  ("Measure the wound with a leaf.", None, "A LEAF",
   [C("g5_sushruta_leaf", "push", xc=0.6)]),
  ("Cut skin from the cheek. Shape a new nose.", None, "",
   [V("7584846", 0.5, 0.5, w=0.5), V("7585009", 0.5, 0.5, w=0.5)]),
  ("Put in two small tubes, so the patient can breathe.", None, "",
   [V("6998087", 0.5, 0.5)]),
  ("Centuries later, Indians were still rebuilding noses.", None, "",
   [I("kashi_ghats_0", "pan-right", fit=1.5)]),
  ("1792. The third Mysore war.", "Seventeen ninety-two. The third Mysore war.", "1792",
   [I("seringapatam_0", "push", w=0.5), I("tipu_war_1", "pull", w=0.5)]),
  ("A bullock driver named Cowasjee is captured. His nose is cut off.", None, "COWASJEE",
   [I("seringapatam_2", "pan-left", fit=1.5)]),
  ("Near Pune, a local craftsman builds him a new one, from his forehead.", None, "",
   [M("mysore_pune", w=0.5), C("g6_pune_1793", "push", w=0.5, xc=0.35)]),
  ("Two British surgeons watch. In 1794, a London magazine prints the story.",
   "Two British surgeons watch. In seventeen ninety-four, a London magazine prints the story.", "1794",
   [C("g6_pune_1793", "pull", w=0.45, xc=0.45), I("gentlemans_magazine_0", "push", w=0.55)]),
  ("In 1814, a London surgeon copies it. Europe calls it the Indian method.",
   "In eighteen fourteen, a London surgeon copies it. Europe calls it the Indian method.", "THE INDIAN METHOD",
   [I("carpue_0", "push", w=0.5), I("carpue_5", "pull", w=0.5)]),
  ("Why copy it? Europe's old method, from Italy, had fallen out of use.", None, "",
   [I("tagliacozzi_2", "push")]),
  ("A bullock driver's new nose taught London what India already knew.", None, "INDIA KNEW",
   [M("pune_london", w=0.5), I("gentlemans_magazine_0", "push", w=0.5)]),
 ],
}
LINES = REELS[REEL]
LEAD, GAP, TAIL = 0.05, 0.2, float(os.environ.get("TAIL", "0.4"))
TTS = os.environ.get("TTS", "eleven")
SPEED = os.environ.get("SPEED", "1.1" if TTS == "eleven" else "1.08")
MUSIC = os.path.join(ROOT, "story-of-bharat", "bgMusic", os.environ.get("MUSIC", "px_indian-classical-kiravale.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.16"))
B = os.path.join(HERE, "build", f"reel{REEL}"); os.makedirs(B, exist_ok=True)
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
        yield maps9.MAPS[name](f / max(n - 1, 1))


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
    size = 190 if len(l[2]) <= 5 else (150 if len(l[2]) <= 9 else (112 if len(l[2]) <= 16 else 88))
    ev.append(f"Dialogue: 1,{wc.t_ass(s)},{wc.t_ass(e)},Big,,0,0,0,,"
              r"{\an5\pos(540,380)\fs" + str(size) + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + l[2])
open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
final = os.path.join(OUT, f"REEL09{REEL}_Karnavedha.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total:.2f}s")
