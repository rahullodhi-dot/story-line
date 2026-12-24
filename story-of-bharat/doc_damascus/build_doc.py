"""DAMASCUS STEEL WAS NEVER FROM DAMASCUS. 16:9 documentary (~7 min).

Same builder as doc_mughal: Ruhaan voice (already made, build/doc/line00-77.wav), dissolves,
chapter cards, calm music, karaoke captions. Script locked 2026-12-11 (DOC_SCRIPT.md).
Assets: ../damascus_assets/{stock,hist,gemini}; maps: damascus_maps.py (paper atlas style).
    python build_doc.py              (AUDIO_ONLY=1 for timing only; PREVIEW=1 for a 960x540 fast draft)
"""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
A = os.path.join(HERE, "..", "damascus_assets")
sys.path.insert(0, ENG); sys.path.insert(0, A)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

W, H, FPS = 1920, 1080, 30
ST, HI, GM = os.path.join(A, "stock"), os.path.join(A, "hist"), os.path.join(A, "gemini")


def V(name, start=0.0, xc=0.5, w=1.0): return ("vid", name, start, xc, 1.0, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)
def T(big, small="", w=1.0): return ("text", big, small, 0, 0, w)


# one entry per voice line (0-77); text comes from build/doc/lines_display.json
VIS = [
 # ---- 0 cold open
 [C("damascus_blade", "push")],                                  # 0 not made in Damascus
 [V("4121164", 1)],                                              # 1 clay pot, South Indian village
 [I("shamshir_persia", "pan-right", fit=1.3)],                   # 2 secret lost 200 years
 [V("8714035", 1, w=0.5), V("5735007", 1, w=0.5)],               # 3 knives online
 [V("7677321", 1)],                                              # 4 silk cushion legend
 [V("38104088", 1)],                                             # 5 Mysore, same clay pots
 [I("faraday_young", "push")],                                   # 6 Faraday wrong
 [V("5846394", 1)],                                              # 7 two Americans
 [V("4186969", 1)],                                              # 8 not in smith's hands
 # ---- 1 the clay pot
 [M("kodumanal")],                                               # 9
 [C("A1", "push")],                                              # 10 packs iron into pot
 [V("13280200", 1)],                                             # 11 carbon, wood or leaves
 [V("8189917", 1)],                                              # 12 seals pot, fire
 [V("33938964", 1)],                                             # 13 iron melts
 [C("A2", "push")],                                              # 14 cracks pot open
 [C("A3", "push")],                                              # 15 cake of steel
 [V("5846379", 1, w=0.45), C("damascus_blade", "pan", w=0.55)], # 16 hammered, pattern like water
 [V("30054161", 1, w=0.5), C("A2", "pull", w=0.5)],              # 17 archaeologists
 [M("konasamudram", w=0.55), C("A3", "pull", w=0.45)],           # 18 Telangana hoard
 [M("srilanka")],                                                # 19
 [V("36575613", 1)],                                             # 20 travel further
 # ---- 2 the sea road
 [M("sea_road")],                                                # 21 west by sea
 [V("36575613", 9)],                                             # 22 Persia, Syria
 [V("38104095", 1)],                                             # 23 heated gently
 [V("5846384", 1)],                                              # 24 too much heat
 [I("arabic_ms", "pan-right", fit=1.2)],                         # 25 muhannad
 [I("richard_battle", "pan-left", fit=1.3)],                     # 26 Europeans met blades
 [I("arabic_ms2", "push")],                                      # 27 market city
 [M("damascus")],                                                # 28 Damascus.
 [V("13617608", 1)],                                             # 29 a legend grew
 # ---- 3 the legend
 [I("richard_battle", "push")],                                  # 30 Richard meets Saladin
 [I("mace", "push")],                                            # 31 smashes a mace
 [V("7677808", 1)],                                              # 32 silk cushion
 [V("8102666", 1)],                                              # 33 veil falls in two
 [I("talisman_szyk", "pull")],                                   # 34 never history
 [I("walter_scott", "push", w=0.5), I("talisman_szyk", "pan-right", w=0.5, fit=1.2)],  # 35 Talisman 1825
 [C("shamshir_pulad", "push")],                                  # 36 did not need the myth
 [I("shamshir_met", "pan-right", fit=1.3)],                      # 37 hard, sharp, pattern
 [M("europe_q")],                                                # 38 why didn't Europe
 # ---- 4 the wrong name
 [M("london", w=0.5), I("royal_society", "push", w=0.5)],        # 39 1795 Royal Society
 [T("WOOTZ", "the name London heard")],                          # 40
 [T("UKKU", "a South Indian word for steel")],                   # 41
 [V("6566559", 1)],                                              # 42 name, not recipe
 [I("faraday_young2", "push")],                                  # 43 1819 Faraday
 [I("faraday_old", "push")],                                     # 44 electric motor
 [I("faraday_lab", "pan-right", fit=1.2, w=0.5), V("5121751", 1, w=0.5)],  # 45 Stodart, silver, platinum
 [I("faraday_lab2", "push")],                                    # 46 test pieces survive
 [I("faraday_letter", "pan-right", fit=1.2)],                    # 47 best Bombay wootz
 [V("7233696", 1)],                                              # 48 aluminium, it was not
 [V("1188938", 1)],                                              # 49 already too late
 [I("south_indian_wootz", "pan-left", fit=1.2)],                 # 50 last blades ~1750
 [T("1750  >  1819", "seventy years too late")],                 # 51
 # ---- 5 the secret dies
 [M("mysore")],                                                  # 52 Buchanan, Mysore
 [V("9718397", 1)],                                              # 53 sealed clay pots
 [I("tulwar", "push")],                                          # 54 patterned blades stopped
 [V("32168330", 1)],                                             # 55 pots same, fire same
 [V("12605103", 1)],                                             # 56 something else changed
 [V("30922259", 1)],                                             # 57 200 years
 # ---- 6 the answer in the soil
 [M("usa")],                                                     # 58 1990s
 [C("iowa_state", "push", w=0.5), V("38411001", 1, w=0.5)],      # 59 Verhoeven + Pendray
 [V("5846389", 1)],                                              # 60 copied pot, heat, hammering
 [C("damascus_blade", "pan", w=0.5), V("5735079", 1, w=0.5)],    # 61 patterned vs plain
 [V("31638147", 1)],                                             # 62 not in their hands
 [V("16123556", 1)],                                             # 63 in the iron
 [V("8852649", 1, w=0.5), T("40 in 1,000,000", "vanadium", w=0.5)],  # 64
 [T("V", "too little to see")],                                  # 65
 [M("ore")],                                                     # 66 Indian mines
 [V("13449112", 1)],                                             # 67 ore ran out
 [V("5846386", 1)],                                              # 68 lost what it needed
 [I("faraday_old", "pull")],                                     # 69 and Faraday?
 [T("1801", "vanadium found, then dismissed", w=0.5), T("1830", "rediscovered and accepted", w=0.5)],  # 70
 [V("11960802", 1, w=0.5), V("3568957", 1, w=0.5)],              # 71 India's earth
 # ---- ending
 [V("8714035", 6)],                                              # 72 next time you see a knife
 [V("5735109", 1, w=0.5), V("5735012", 1, w=0.5)],               # 73 welded layers
 [M("damascus")],                                                # 74 city in Syria
 [V("4121164", 6, w=0.5), T("UKKU", "steel", w=0.5)],            # 75
 [I("shamshir_scabbard", "push")],                               # 76 subscribe
 [V("34104319", 1)],                                             # 77 comments question
]
CHAPTERS = {0: "", 9: "I. The Clay Pot", 21: "II. The Sea Road", 30: "III. The Legend",
            39: "IV. The Wrong Name", 52: "V. The Secret Dies", 58: "VI. The Answer in the Soil"}
TITLE_AFTER = 8                     # big title card after the cold open
TITLE = "DAMASCUS STEEL\nThe Indian secret behind the legend"
# on-screen text (line index, text) in the upper third, shown for the whole line
OVERLAY = {0: "NOT FROM DAMASCUS", 8: "THEN WHERE?", 25: "muhannad = \"Indian\"",
           47: "Bombay = today's Mumbai"}

GAP, LEAD, TAIL, CARD = 0.45, 0.4, 4.5, 2.6
MUSIC = os.environ.get("MUSIC", os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.11"))
B = os.path.join(HERE, "build", "doc")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
PREVIEW = bool(os.environ.get("PREVIEW"))
if PREVIEW:
    W, H = 960, 540
XF = int(0.4 * FPS)
END_CARD = "What else came from India,\nwithout the world knowing?"

CAPS = json.load(open(os.path.join(B, "lines_display.json"), encoding="utf-8"))
SPOKEN = json.load(open(os.path.join(B, "lines.json"), encoding="utf-8"))
assert len(CAPS) == len(SPOKEN) == len(VIS) == 78, (len(CAPS), len(SPOKEN), len(VIS))


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 narration + timeline (voice already made; chapter cards are silent gaps)
sr = 24000
parts, t, segs, timeline = [np.zeros(int(LEAD * sr), np.float32)], LEAD, [], []
for li in range(78):
    titles = []
    if li in CHAPTERS and CHAPTERS[li]: titles.append(CHAPTERS[li])
    if li == TITLE_AFTER + 1: titles.insert(0, TITLE)
    for ti in titles:
        timeline.append(("card", ti, t, t + CARD))
        parts.append(np.zeros(int(CARD * sr), np.float32)); t += CARD
    a, sr = sf.read(os.path.join(B, f"line{li:02d}.wav"), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.1 * sr)]
    seg_start = t
    parts.append(a)
    segs.append({"id": li + 1, "caption": CAPS[li], "vo": SPOKEN[li], "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
    t += len(a) / sr
    pad = GAP if li < 77 else TAIL
    if li == 7: pad = 0.25          # "...not in the fire." straight into "And not in the hands"
    parts.append(np.zeros(int(pad * sr), np.float32)); t += pad
    timeline.append(("line", li, seg_start, t))
total = t
sf.write(os.path.join(B, "narration.wav"), np.concatenate(parts), sr)
timing = {"total_duration": round(total, 3), "lead_in": LEAD, "tail_out": TAIL, "segments": segs}
json.dump(timing, open(os.path.join(B, "timing.json"), "w"), indent=1)
print(f"narration {total:.1f}s = {total / 60:.2f} min")
if os.environ.get("AUDIO_ONLY"):
    sys.exit(0)

import damascus_maps  # noqa: E402

# ---------- 2 frames
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.6, 1)[..., None]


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
    speed = 0.85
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
        yield cover(fr, xc, 1.0 + 0.05 * ease(f / max(n - 1, 1)))


_IMG = {}


def load(name):
    if name not in _IMG:
        for p in (os.path.join(HI, name + ".jpg"), os.path.join(GM, name + ".png")):
            if os.path.exists(p):
                im = cv2.imread(p)
                if max(im.shape[:2]) > 3000:            # huge scans: shrink once, keeps warps fast
                    k = 3000 / max(im.shape[:2]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
                _IMG[name] = im; break
        else:
            if not PREVIEW:
                raise SystemExit(f"missing image {name}")
            print("WARNING missing image", name, "(plain paper in preview)"); _IMG[name] = paper()
    return _IMG[name]


def cover_frames(name, move, xc, n):
    im = load(name)
    for f in range(n):
        k = ease(f / max(n - 1, 1))
        if move == "pan":
            yield cover(im, 0.3 + 0.4 * k, 1.12)
            continue
        z = 1.0 + 0.10 * k if move == "push" else 1.10 - 0.10 * k
        yield cover(im, xc, z)


def img_frames(name, move, fit, n):
    im = load(name)
    h, w = im.shape[:2]
    bg = cover(im, 0.5, 1.0)
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 8, H // 8)), (0, 0), 5)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.4).astype(np.uint8)
    s0 = min(W * 0.9 / w, H * 0.86 / h) * fit
    for f in range(n):
        k = ease(f / max(n - 1, 1))
        z, dx = 1.0, 0.0
        if move == "push": z = 1.0 + 0.08 * k
        elif move == "pull": z = 1.08 - 0.08 * k
        elif move == "pan-left": dx = (0.5 - k) * max(0, w * s0 - W) * 0.9
        elif move == "pan-right": dx = (k - 0.5) * max(0, w * s0 - W) * 0.9
        s = s0 * z
        M_ = np.float32([[s, 0, W / 2 - w / 2 * s - dx], [0, s, H / 2 - h / 2 * s]])
        fg = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        mask = cv2.warpAffine(np.full((h, w), 255, np.uint8), M_, (W, H), flags=cv2.INTER_LINEAR)
        m = (mask.astype(np.float32) / 255)[..., None]
        yield (fg * m + bg * (1 - m)).astype(np.uint8)


def map_frames(name, n):
    for f in range(n):
        fr = damascus_maps.MAPS[name](f / max(n - 1, 1))
        fr = np.asarray(fr) if not isinstance(fr, np.ndarray) else fr
        if fr.shape[2] == 4: fr = fr[..., :3]
        if fr.shape[1] != W: fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        yield fr


FONT_B = "C:/Windows/Fonts/georgiab.ttf"; FONT = "C:/Windows/Fonts/georgia.ttf"
PAPER = None


def paper():
    """Aged-paper background for text cards (same family as the atlas maps)."""
    global PAPER
    if PAPER is None:
        rng = np.random.default_rng(7)
        base = np.full((H, W, 3), (196, 216, 228), np.float32)          # BGR warm paper
        noise = cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 6)
        noise = cv2.resize(noise, (W, H))[..., None] * 18
        grain = rng.normal(0, 4, (H, W, 1)).astype(np.float32)
        PAPER = np.clip(base + noise + grain, 0, 255).astype(np.uint8)
    return PAPER


def text_frames(big, small, n):
    sc = W / 1920
    im = Image.fromarray(cv2.cvtColor(paper(), cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    sz = int(170 * sc)
    while ImageFont.truetype(FONT_B, sz).getlength(big) > W * 0.8: sz -= 6
    f1 = ImageFont.truetype(FONT_B, sz); f2 = ImageFont.truetype(FONT, int(54 * sc))
    d.text((W / 2, H / 2 - 40 * sc), big, font=f1, anchor="mm", fill=(70, 40, 25))
    if small:
        d.text((W / 2, H / 2 + 110 * sc), small, font=f2, anchor="mm", fill=(120, 70, 40))
    d.line([(W / 2 - 140 * sc, H / 2 + 60 * sc), (W / 2 + 140 * sc, H / 2 + 60 * sc)], fill=(150, 40, 30), width=max(2, int(3 * sc)))
    card = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    for f in range(n):
        z = 1.0 + 0.05 * ease(f / max(n - 1, 1))
        M_ = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        yield cv2.warpAffine(card, M_, (W, H), borderMode=cv2.BORDER_REFLECT)


def card_frames(title, n, bg_src):
    sc = W / 1920
    bg = cv2.GaussianBlur(cv2.resize(bg_src, (W // 8, H // 8)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.25).astype(np.uint8)
    lines = title.split("\n")
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    big = len(lines) > 1
    sz = int((110 if big else 84) * sc)
    while ImageFont.truetype(FONT_B, sz).getlength(lines[0]) > W * 0.86: sz -= 4
    f1 = ImageFont.truetype(FONT_B, sz); f2 = ImageFont.truetype(FONT, int(52 * sc))
    d.text((W / 2, H / 2 - (40 if big else 0) * sc), lines[0], font=f1, anchor="mm", fill=(236, 176, 58))
    if big:
        d.text((W / 2, H / 2 + 80 * sc), lines[1], font=f2, anchor="mm", fill=(240, 230, 210))
    yl = H / 2 + (150 if big else 70) * sc
    d.line([(W / 2 - 160 * sc, yl), (W / 2 + 160 * sc, yl)], fill=(236, 176, 58), width=3)
    card = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    for f in range(n):
        a = min(1.0, f / 10, (n - 1 - f) / 10)
        yield (card.astype(np.float32) * a + bg.astype(np.float32) * (1 - a)).astype(np.uint8)


def gen_visual(v, n):
    if v[0] == "vid": return vid_frames(v[1], v[2], v[3], n)
    if v[0] == "img": return img_frames(v[1], v[2], v[3], n)
    if v[0] == "cover": return cover_frames(v[1], v[2], v[3], n)
    if v[0] == "text": return text_frames(v[1], v[2], n)
    return map_frames(v[1], n)


raw_v = os.path.join(B, "video.mp4")
p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast" if PREVIEW else "medium",
                      "-pix_fmt", "yuv420p", raw_v], stdin=subprocess.PIPE)
prev = np.zeros((H, W, 3), np.uint8)
written = 0
for k, ent in enumerate(timeline):
    end_f = int(round(ent[3] * FPS)) if k < len(timeline) - 1 else int(round(total * FPS))
    n_tot = end_f - written
    if ent[0] == "card":
        gens = [card_frames(ent[1], n_tot, prev)]
    else:
        vis = VIS[ent[1]]
        ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
        cuts = list(np.round(np.cumsum(np.r_[0, ws]) * n_tot).astype(int))
        gens = [gen_visual(v, cuts[j + 1] - cuts[j]) for j, v in enumerate(vis)]
    f_local = 0
    for g in gens:
        for fr in g:
            fr = (fr.astype(np.float32) * vig).astype(np.uint8)
            if f_local < XF and k > 0:
                a = ease((f_local + 1) / XF)
                fr = (fr.astype(np.float32) * a + prev.astype(np.float32) * (1 - a)).astype(np.uint8)
            p.stdin.write(fr.tobytes()); f_local += 1
            last = fr
    prev = last
    written = end_f
    print("seg", k + 1, "/", len(timeline), ent[0], n_tot, flush=True)
p.stdin.close(); p.wait()

# ---------- 3 audio mix
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-i", raw_v, "-i", os.path.join(B, "narration.wav"),
     "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
     f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3[m0];"
     "[1:a]asplit[v][sc];[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m];"
     "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-vf", f"fade=t=out:st={total - 1.0:.2f}:d=1.0",
     "-c:v", "libx264", "-crf", "18", "-preset", "veryfast" if PREVIEW else "medium", "-c:a", "aac", "-b:a", "192k",
     "-t", f"{total:.3f}", raw])

# ---------- 4 captions (bottom) + on-screen text + end-card text
sc = W / 1920
ass = os.path.join(B, "caps.ass")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
wc.build_ass(words, ass, W, H, y=int(975 * sc), size=int(58 * sc))
big_style = (f"Style: Big,Segoe UI Black,{int(96 * sc)},&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,{max(2, int(7 * sc))},4,5,40,40,0,1\n"
             f"Style: End,Georgia,{int(64 * sc)},&H00DCE6F0,&H00DCE6F0,&H00101010,&H96000000,1,0,0,0,100,100,0,0,1,4,2,5,80,80,0,1\n")
txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
for li, s in OVERLAY.items():
    txt += (f"Dialogue: 1,{wc.t_ass(segs[li]['start'])},{wc.t_ass(segs[li]['end'] + 0.2)},Big,,0,0,0,,"
            + "{\\an5\\pos(%d,%d)\\fscx110\\fscy110\\t(0,160,\\fscx100\\fscy100)\\fad(0,150)}" % (W // 2, int(170 * sc)) + s + "\n")
end_s = segs[-1]["end"] + 0.3
txt += (f"Dialogue: 1,{wc.t_ass(end_s)},{wc.t_ass(total - 0.2)},End,,0,0,0,,"
        + "{\\an5\\pos(%d,%d)\\fad(400,300)}" % (W // 2, int(470 * sc)) + END_CARD.replace("\n", r"\N") + "\n")
open(ass, "w", encoding="utf-8").write(txt)
final = os.path.join(OUT, "DAMASCUS_Documentary" + ("_preview" if PREVIEW else "") + ".mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total / 60:.2f} min")
