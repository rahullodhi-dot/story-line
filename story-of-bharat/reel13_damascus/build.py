"""Reel 13 - Damascus steel, summary of the documentary (9:16, ~52 s).

No new voice: 12 lines cut from the documentary's ElevenLabs take (doc_damascus/build/doc/lineNN.wav).
Visuals: ../damascus_assets (stock, hist, gemini) + the atlas maps rendered natively at 1080x1920.
    python build.py
"""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
A = os.path.join(HERE, "..", "damascus_assets")
DOC = os.path.join(HERE, "..", "doc_damascus", "build", "doc")
sys.path.insert(0, ENG); sys.path.insert(0, A)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

W, H, FPS = 1080, 1920, 30
import damascus_maps as dm  # noqa: E402
pm = dm.pm
pm.W, pm.H = W, H                       # vertical atlas plates: view()/frame_decor()/title_box() read these at call time
ST, HI, GM = os.path.join(A, "stock"), os.path.join(A, "hist"), os.path.join(A, "gemini")


def V(name, start=0.0, xc=0.5, w=1.0): return ("vid", name, start, xc, 0, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def C(name, move="push", xc=0.5, w=1.0): return ("cover", name, move, xc, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)


# (doc line index, big text, visuals)
LINES = [
    (0, "NOT DAMASCUS", [C("damascus_blade", "push", 0.45, w=0.55), V("5846394", 1, 0.5, w=0.45)]),
    (1, "SOUTH INDIA", [V("4121164", 1, 0.5, w=0.5), C("A1", "push", 0.42, w=0.5)]),
    (2, "LOST", [I("shamshir_met", "push")]),
    (10, "", [C("A1", "pull", 0.35, w=0.5), V("8189917", 1, 0.5, w=0.5)]),
    (15, "STEEL CAKE", [C("A3", "push", 0.5)]),
    (21, "BY SEA", [M("sea_road")]),
    (27, "", [C("richard_battle", "push", 0.45, w=0.5), C("arabic_ms2", "push", 0.5, w=0.5)]),
    (28, "DAMASCUS", [M("damascus")]),
    (58, "1990s", [C("iowa_state", "push", 0.5)]),
    (64, "40 IN A MILLION", [V("8852649", 1, 0.5, w=0.5), V("16123556", 1, 0.5, w=0.5)]),
    (71, "INDIA'S EARTH", [V("11960802", 1, 0.5, w=0.5), V("3568957", 1, 0.5, w=0.5)]),
    (75, "UKKU", [V("4121164", 6, 0.5)]),
]
LEAD, GAP, TAIL = 0.05, 0.18, 0.3
MUSIC = os.path.join(ROOT, "story-of-bharat", "bgMusic", os.environ.get("MUSIC", "px_indian-classical-kiravale.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.14"))
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

CAPS = json.load(open(os.path.join(DOC, "lines_display.json"), encoding="utf-8"))
SPOKEN = json.load(open(os.path.join(DOC, "lines.json"), encoding="utf-8"))


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 narration + timing (reuse doc wavs)
parts, t, segs, sr = [np.zeros(int(LEAD * 24000), np.float32)], LEAD, [], 24000
for i, (li, _, _) in enumerate(LINES):
    a, sr = sf.read(os.path.join(DOC, f"line{li:02d}.wav"), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
    parts.append(a)
    segs.append({"id": i + 1, "caption": CAPS[li], "vo": SPOKEN[li], "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
    t += len(a) / sr
    pad = GAP if i < len(LINES) - 1 else TAIL
    parts.append(np.zeros(int(pad * sr), np.float32)); t += pad
total = t
sf.write(os.path.join(B, "narration.wav"), np.concatenate(parts), sr)
timing = {"total_duration": round(total, 3), "lead_in": LEAD, "tail_out": TAIL, "segments": segs}
os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
json.dump(timing, open(os.path.join(HERE, "audio", "timing.json"), "w"), indent=1)
json.dump({"title": "Damascus steel", "takes": [{"take": "R", "lines": [{"id": i + 1, "text": CAPS[l[0]], "spoken": SPOKEN[l[0]]}
                                                                       for i, l in enumerate(LINES)]}]},
          open(os.path.join(HERE, "script.json"), "w"), indent=1)
print(f"narration {total:.2f}s")
assert total <= 55, "reel over the 55 s hard max"
if os.environ.get("AUDIO_ONLY"):
    sys.exit(0)

# ---------- 2 shots
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.55, 1)[..., None]


def ease(k): return k * k * (3 - 2 * k)


def cover(fr, xc, z=1.0):
    h, w = fr.shape[:2]
    s = max(W / w, H / h) * z
    cx = min(max(xc * w, W / 2 / s), w - W / 2 / s)
    M_ = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - h / 2 * s]])
    return cv2.warpAffine(fr, M_, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def vid_frames(name, start, xc, n):
    cap = cv2.VideoCapture(os.path.join(ST, name + ".mp4"))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30; cnt = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    first = int(start * fps)
    if first + n * fps / FPS >= cnt:
        first = max(0, int(cnt - n * fps / FPS) - 2)
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    idx, fr = first - 1, None
    for f in range(n):
        want = first + int(f * fps / FPS)
        while idx < want:
            ok, nf = cap.read()
            if not ok: break
            idx += 1; fr = nf
        yield cover(fr, xc, 1.0 + 0.06 * ease(f / max(n - 1, 1)))


_IMG = {}


def load(name):
    if name not in _IMG:
        for p in (os.path.join(HI, name + ".jpg"), os.path.join(GM, name + ".png")):
            if os.path.exists(p):
                im = cv2.imread(p)
                if max(im.shape[:2]) > 3000:
                    k = 3000 / max(im.shape[:2]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
                _IMG[name] = im; break
        else:
            raise SystemExit(f"missing image {name}")
    return _IMG[name]


def cover_frames(name, move, xc, n):
    im = load(name)
    for f in range(n):
        k = ease(f / max(n - 1, 1))
        z = 1.0 + 0.10 * k if move == "push" else 1.10 - 0.10 * k
        yield cover(im, xc, z)


def img_frames(name, move, fit, n):
    im = load(name)
    h, w = im.shape[:2]
    bg = cover(im, 0.5, 1.0)
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 6, H // 6)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.45).astype(np.uint8)
    s0 = min(W * 0.94 / w, H * 0.80 / h) * fit
    for f in range(n):
        k = ease(f / max(n - 1, 1))
        z = 1.0 + 0.10 * k if move == "push" else 1.10 - 0.10 * k
        s = s0 * z
        M_ = np.float32([[s, 0, W / 2 - w / 2 * s], [0, s, H / 2 - h / 2 * s]])
        fg = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        mask = cv2.warpAffine(np.full((h, w), 255, np.uint8), M_, (W, H), flags=cv2.INTER_LINEAR)
        m = (mask.astype(np.float32) / 255)[..., None]
        yield (fg * m + bg * (1 - m)).astype(np.uint8)


_TALL = {}


def m_sea_road_v(t):
    """Vertical sea road: a tall, low-detail west base so South India and Damascus both fit in 9:16."""
    if "b" not in _TALL:
        _TALL["b"] = pm.Base("dm_west_tall_v1", 22, 84, -28, 52, 26, state_labels=False)
    b = _TALL["b"]
    fr, P = dm._pan(b, t, (57.5, 22), (56.5, 23), 0.95, 0.9)
    rk = pm.ease((t - 0.1) / 0.75)

    def dr(d):
        for lo, la, txt, sz in [r for r in dm.WEST_REG if r[2] not in ("SYRIA", "INDIA")]:
            pm.region_label(d, *P(lo, la), txt, sz, pm.ease(t / 0.2))
        pm.route(d, pm.interp(P, dm.SEA_WPS, 300), rk)
        pm.city(d, *P(76.0, 10.9), "SOUTH INDIA", pm.ease(t / 0.12), dx=-120, dy=60)
        pm.city(d, *P(36.3, 33.5), "DAMASCUS", pm.ease((t - 0.85) / 0.1), big=True, dx=140, dy=-52)
        pm.title_box(d, "THE SEA ROAD", pm.ease(t / 0.15))
    return pm.frame_decor(pm.draw(fr, dr))


VMAPS = {"sea_road": m_sea_road_v}


def map_frames(name, n):
    fn = VMAPS.get(name, dm.MAPS[name])
    for f in range(n):
        yield fn(f / max(n - 1, 1))


def gen(v, n):
    if v[0] == "vid": return vid_frames(v[1], v[2], v[3], n)
    if v[0] == "img": return img_frames(v[1], v[2], v[3], n)
    if v[0] == "cover": return cover_frames(v[1], v[2], v[3], n)
    return map_frames(v[1], n)


if os.environ.get("MAPTEST"):                       # quick look at the vertical maps only
    for nm in ("sea_road", "damascus"):
        cv2.imwrite(os.path.join(B, f"vmap_{nm}.jpg"), VMAPS.get(nm, dm.MAPS[nm])(1.0))
    sys.exit(0)

raw_v = os.path.join(B, "video.mp4")
p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                      "-pix_fmt", "yuv420p", raw_v], stdin=subprocess.PIPE)
edges = [0] + [int(round(segs[i + 1]["start"] * FPS)) for i in range(len(segs) - 1)] + [int(round(total * FPS))]
for i, (li, _, vis) in enumerate(LINES):
    n_line = edges[i + 1] - edges[i]
    ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
    cuts = np.round(np.cumsum(np.r_[0, ws]) * n_line).astype(int)
    for j, v in enumerate(vis):
        for fr in gen(v, cuts[j + 1] - cuts[j]):
            p.stdin.write((fr.astype(np.float32) * vig).astype(np.uint8).tobytes())
    print("shot", i + 1, n_line, [v[1] for v in vis], flush=True)
p.stdin.close(); p.wait()

# ---------- 3 audio (music ducked under the voice)
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-i", raw_v, "-i", os.path.join(B, "narration.wav"), "-stream_loop", "-1", "-i", MUSIC,
     "-filter_complex",
     f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=0.3[m0];[1:a]asplit[v][sc];"
     "[m0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[m];"
     "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])

# ---------- 4 captions + big text
ass = os.path.join(B, "caps.ass")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
wc.build_ass(words, ass, W, H, y=1480, size=88)
big_style = "Style: Big,Segoe UI Black,190,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1\n"
txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
ev = []
for i, (_, big, vis) in enumerate(LINES):
    if not big:
        continue
    s = 0.0 if i == 0 else segs[i]["start"] + 0.05
    e = segs[i + 1]["start"] if i + 1 < len(segs) else total
    size = 190 if len(big) <= 5 else (150 if len(big) <= 9 else 108)
    ev.append(f"Dialogue: 1,{wc.t_ass(s)},{wc.t_ass(e)},Big,,0,0,0,,"
              r"{\an5\pos(540," + ("1180" if vis[0][0] == "map" else "420") + r")\fs" + str(size) + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + big)
open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
final = os.path.join(OUT, "REEL13_Damascus_Steel.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total:.2f}s")
