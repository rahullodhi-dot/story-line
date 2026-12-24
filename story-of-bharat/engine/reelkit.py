"""Shared vertical-reel builder (generalised from Reel 10 build_reel.py).

Usage from a reel folder:
    import reelkit
    reelkit.build(HERE, LINES, MAPS, "REEL11_Thali.mp4", stock_dir, hist_dir)
LINES = [(caption, spoken, big_text, [visuals], optional big-text size, optional big-text y (380))].
Visual helpers: V (Pexels video), I (image fit on blurred bg), M (map), C (image cover),
T (text card on a dark background, drawn by a function in MAPS).
Big text may carry ASS override tags; "\\N" is a line break.
Env: TTS=kokoro for a free draft, SPEED, AUDIO_ONLY=1, MUSIC, MUSIC_VOL.
"""
import json, os, re, subprocess, sys

import cv2
import numpy as np
import soundfile as sf

ENG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(ENG))
sys.path.insert(0, ENG)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

PY = sys.executable
W, H, FPS = 1080, 1920, 30


def V(name, start=0.0, xc=0.5, speed=1.0, w=1.0): return ("vid", name, start, xc, speed, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)


def _run(cmd):
    subprocess.check_call(cmd)


def ease(k): return k * k * (3 - 2 * k)


def punch_shake(fr, t, dur, fx):
    """Fast zoom-in (punch) that settles over 0.5 s, and a short decaying screen shake, at given positions in a line."""
    if not fx:
        return fr
    z, dx, dy = 1.0, 0.0, 0.0
    for pos in fx.get("punch", ()):
        u = t - pos * dur
        if u >= 0:
            z += 0.10 * min(1, u / 0.08) * (1 - 0.6 * min(1, max(0, u - 0.08) / 0.5))
    for pos in fx.get("shake", ()):
        u = t - pos * dur
        if 0 <= u < 0.45:
            a = 22 * np.exp(-u * 9)
            dx += a * np.sin(u * 95); dy += a * 0.7 * np.cos(u * 77)
    if z == 1.0 and dx == 0 and dy == 0:
        return fr
    M = np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def build(HERE, LINES, MAPS, out_name, ST, HI, sfx=()):
    """sfx: optional [(line number from 1, position inside the line 0-1, mono samples at 24 kHz)]."""
    LEAD, GAP, TAIL = 0.05, float(os.environ.get("GAP", "0.25")), float(os.environ.get("TAIL", "0.15"))
    TTS = os.environ.get("TTS", "eleven")
    SPEED = os.environ.get("SPEED", "1.1" if TTS == "eleven" else "1.08")
    MUSIC = os.path.join(ROOT, "story-of-bharat", "bgMusic", os.environ.get("MUSIC", "px_indian-classical-kiravale.mp3"))
    MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.16"))
    B = os.path.join(HERE, "build_reel"); os.makedirs(B, exist_ok=True)
    OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

    # ---------- 1 voice
    spoken = [l[1] or l[0] for l in LINES]
    json.dump(spoken, open(os.path.join(B, "lines.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if TTS == "eleven":
        _run([PY, os.path.join(ENG, "tts_eleven.py"), os.path.join(B, "lines.json"), B, os.environ.get("VOICE", ""), "", SPEED])
    else:
        _run([PY, os.path.join(ENG, "tts.py"), os.path.join(B, "lines.json"), B, "bm_george", "en-gb", SPEED])

    # ---------- 2 narration + timing (line-edge silence trimmed)
    parts, t, segs = [np.zeros(int(LEAD * 24000), np.float32)], LEAD, []
    sr = 24000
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
    mix = np.concatenate(parts)                      # voice + soft sounds; captions still read the clean narration
    for li, k, snd in sfx:
        s0 = int((segs[li - 1]["start"] + k * (segs[li - 1]["end"] - segs[li - 1]["start"])) * sr)
        snd = np.asarray(snd, np.float32)[:len(mix) - s0]; mix[s0:s0 + len(snd)] += snd
    sf.write(os.path.join(B, "voice_sfx.wav"), np.clip(mix, -1, 1), sr)
    timing = {"total_duration": round(total, 3), "lead_in": LEAD, "tail_out": TAIL, "segments": segs}
    json.dump(timing, open(os.path.join(B, "timing.json"), "w"), indent=1)
    print(f"narration {total:.2f}s")
    for s in segs:
        print(f"  {s['id']:>2} {s['end'] - s['start']:5.2f}s  {s['vo']}")
    if os.environ.get("AUDIO_ONLY"):
        return None

    # ---------- 3 shots
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = np.clip(1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.55, 1)[..., None]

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

    def load(name):
        for ext in (".jpg", ".png"):
            p = os.path.join(HI, name + ext)
            if os.path.exists(p):
                return cv2.imread(p)
        raise FileNotFoundError(name)

    def cover_frames(name, move, xc, n):
        im = load(name)
        for f in range(n):
            k = ease(f / max(n - 1, 1))
            z = 1.0 + 0.12 * k if move == "push" else 1.12 - 0.12 * k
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
            yield MAPS[name](f / max(n - 1, 1))

    clips = []
    frame_edges = [0] + [int(round(segs[i + 1]["start"] * FPS)) for i in range(len(segs) - 1)] + [int(round(total * FPS))]
    only = os.environ.get("SHOTS")
    only = {int(x) for x in only.split(",")} if only else None
    for i, l in enumerate(LINES):
        n_line = frame_edges[i + 1] - frame_edges[i]
        vis = l[3]
        ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
        cuts = np.round(np.cumsum(np.r_[0, ws]) * n_line).astype(int)
        out = os.path.join(B, f"shot{i:02d}.mp4"); clips.append(out)
        if only is not None and (i + 1) not in only and os.path.exists(out):
            continue
        p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        fx = l[6] if len(l) > 6 else {}        # {"punch": [pos 0-1, ...], "shake": [pos 0-1, ...]} inside the line
        fi = 0
        for j, v in enumerate(vis):
            n = cuts[j + 1] - cuts[j]
            if v[0] == "vid": gen = vid_frames(v[1], v[2], v[3], v[4], n)
            elif v[0] == "img": gen = img_frames(v[1], v[2], v[3], n)
            elif v[0] == "cover": gen = cover_frames(v[1], v[2], v[3], n)
            else: gen = map_frames(v[1], n)
            vg = 0.8 + 0.2 * vig if v[0] == "map" else vig      # drawn scenes: lighter dark corners
            for fr in gen:
                fr = punch_shake(fr, fi / FPS, n_line / FPS, fx); fi += 1
                p.stdin.write((fr.astype(np.float32) * vg).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
        print("shot", i + 1, n_line, "frames", [v[1] for v in vis])

    # ---------- 4 join + audio (music ducked under the voice)
    lst = os.path.join(B, "list.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    raw = os.path.join(B, "raw.mp4")
    _run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
          "-i", os.path.join(B, "voice_sfx.wav"), "-stream_loop", "-1", "-i", MUSIC,
          "-filter_complex",
          f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=0.3[m0];[1:a]asplit[v][sc];"
          "[m0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[m];"
          "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
          "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])

    # ---------- 5 captions + big text
    ass = os.path.join(B, "caps.ass")
    HINDI = os.environ.get("LANG_CAPS") == "hi"     # Hindi: no Whisper match, words timed by letter share inside each line
    words = wc.align(timing, [] if HINDI else wc.recognise(os.path.join(B, "narration.wav")))
    json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
    wc.build_ass(words, ass, W, H, y=1480, size=88, **({"font": "Nirmala UI", "bold": -1} if HINDI else {}))
    big_style = "Style: Big,Segoe UI Black,190,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1\n"
    txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
    ev = []
    for i, l in enumerate(LINES):
        if not l[2]:
            continue
        s = 0.0 if i == 0 else segs[i]["start"] + 0.05
        e = segs[i + 1]["start"] if i + 1 < len(segs) else total
        n = max(len(re.sub(r"\{[^}]*\}", "", x)) for x in l[2].split("\\N"))
        size = l[4] if len(l) > 4 else (190 if n <= 5 else (150 if n <= 9 else (112 if n <= 16 else 96)))
        ev.append(f"Dialogue: 1,{wc.t_ass(s)},{wc.t_ass(e)},Big,,0,0,0,,"
                  r"{\an5\pos(540," + str(l[5] if len(l) > 5 else 380) + r")\fs" + str(size) + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + l[2])
    open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
    final = os.path.join(OUT, out_name)
    if HINDI:   # libass breaks Devanagari shaping: burn only the big text with ASS, captions with PIL + raqm
        t_ = open(ass, encoding="utf-8").read().split("\n")
        open(ass, "w", encoding="utf-8").write("\n".join(l for l in t_ if ",Cap,," not in l))
        wc.burn(raw, ass, final)
        import hindi_caps  # NO_CAPS=1 keeps only the big text
        if not os.environ.get("NO_CAPS"): hindi_caps.burn(final, words, final)
    else:
        wc.burn(raw, ass, final)
    print("DONE", final, f"{total:.2f}s")
    return final
