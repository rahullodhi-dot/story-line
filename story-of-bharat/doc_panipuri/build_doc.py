"""WHO REALLY MAKES MONEY FROM PANI PURI? 16:9 documentary (~7 min).

Same builder as doc_damascus: Ruhaan voice (build/doc/line00-103.wav), dissolves, chapter cards, calm music,
karaoke captions, plus animated graphics and overlays (gfx.py) and soft synthesized sounds.
Assets: ../panipuri_assets/{stock,hist,gemini}; maps: panipuri_maps.py.
    python build_doc.py      (AUDIO_ONLY=1 timing only; PREVIEW=1 960x540 draft)
"""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
A = os.path.join(HERE, "..", "panipuri_assets")
sys.path.insert(0, ENG); sys.path.insert(0, A)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

W, H, FPS = 1920, 1080, 30
ST, HI, GM = os.path.join(A, "stock"), os.path.join(A, "hist"), os.path.join(A, "gemini")


def V(name, start=0.0, xc=0.5, w=1.0, yc=0.5): return ("vid", name, start, xc, yc, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)
def G(name, w=1.0): return ("gfx", name, 0, 0, 0, w)
def O(name, v): return ("ov", name, v, 0, 0, v[5])


# one entry per voice line (0-103), see SHOTS.md; O(overlay, visual) draws gfx.OV on top
TH = "../../thali_assets/stock/"
VIS = [
 # ---- hook
 [O("illus", C("G1"))],                                             # 0 seller gets a notice
 [G("notice")],                                                     # 1 forty lakh
 [O("cross", V("31373748", 1, w=0.5)), O("cross", V("31877279", 1, w=0.5))],  # 2 factory, restaurant
 [V("30505187", 1)],                                                # 3 roadside snack
 [G("phone")],                                                      # 4 payments, not tax
 [V("29214416", 1)],                                                # 5 smartest small business
 [V("31852375", 1)],                                                # 6 look at the next cart
 [O("miss", C("G2"))],                                              # 7 something is missing
 [G("clues0")],                                                     # 8 two clues
 # ---- business
 [V("40802139", 1)],                                                # 9 one bite
 [V("38107321", 1)],                                                # 10 how does it work
 [V("39014226", 1, w=0.45), G("puff", w=0.55)],                     # 11 steam
 [V("7430378", 1, w=0.5), V("38858153", 1, w=0.5)],                 # 12 sooji
 [V("30505187", 5)],                                                # 13 a few seconds
 [V("40802139", 8)],                                                # 14 eat it standing
 [V("37056813", 1)],                                                # 15 next customer
 [G("blank")], [G("calc")], [G("grid")],                            # 16-18
 [O("sales", V("31597264", 0))],                                    # 19 not profit
 [V("36899602", 1)],                                                # 20 most carts are small
 [M("bengaluru")],                                                  # 21
 [O("potato", V("29695906", 1, w=0.5)), O("onion", V("3794065", 1, w=0.5))],  # 22
 [O("gram", V("3755347", 1, w=0.45)), O("mint", V("19963110", 1, w=0.55))],   # 23
 [O("spice", V(TH + "4902129", 1))],                                # 24
 [G("led0")], [G("led1")], [G("fifty")], [G("coin")], [G("led2")],  # 25-29
 [V("31852375", 5)],                                                # 30 just a cart and a crowd
 [V("29695848", 1)],                                                # 31 prices rise
 [G("ten")],                                                        # 32
 [V("31852375", 11)],                                                # 33 people count
 [M("vadodara", w=0.45), G("vad", w=0.55)],                         # 34
 [O("vad25", V("34394881", 1))],                                    # 35 middle of the road
 [V("40177819", 1)],                                                # 36 police
 [G("two")],                                                        # 37
 [G("notice_back")],                                                # 38
 [M("karnataka")],                                                  # 39
 [V("36147818", 1)],                                                # 40 their phones
 [V("7710340", 1, w=0.4), G("list", w=0.6)],                        # 41
 [G("sign")],                                                       # 42
 [V("29906907", 1)],                                                # 43 strike
 [O("waive", C("vidhana_2"))],                                      # 44
 [V("17060680", 1, w=0.5), V("5226464", 1, w=0.5)],                 # 45 cash, beep
 [G("in")], [G("out")], [G("clue1a")], [G("clue1")],                # 46-49
 # ---- history
 [V("6981523", 1)],                                                 # 50
 [I("draupadi")],                                                   # 51
 [C("G3")], [C("G3", "pull")],                                      # 52-53
 [O("c17", I("potato_bot"))],                                       # 54
 [O("notyet", C("G3"))],                                            # 55
 [G("inventor0")], [G("cards")],                                     # 56-57
 [M("names0")], [M("names2")], [M("names4")], [M("names")],         # 58-61
 [V("35333284", 1, w=0.45), M("cities", w=0.55)],                   # 62
 [M("blr_routes")],                                                 # 63
 [G("clue2")],                                                      # 64
 [V("34543451", 1)],                                                # 65 far from home
 # ---- the missing piece
 [G("clues")],                                                      # 66
 [M("bengaluru2")],                                                 # 67
 [O("illus", C("G4"))],                                             # 68 Ajay
 [V("40205134", 1, w=0.45), M("ajay", w=0.55)],                     # 69
 [O("illus", C("G4", "pan", w=0.5)), V("15534764", 1, w=0.5)],      # 70
 [V("4112783", 1)],                                                 # 71 not his
 [O("spot", C("G4", "pull"))],                                      # 72
 [G("tag")], [G("clue1b")], [G("bar0")], [G("bar1")],               # 73-76
 [O("illus", C("G5"))],                                             # 77 room
 [V("36479389", 1, w=0.5), V("16456496", 1, w=0.5)],                # 78 grabs everything, runs
 [V("4440939", 1)],                                                 # 79
 [G("torn")],                                                       # 80
 [O("c38", V("6474732", 1))],                                       # 81
 [V("18745896", 1)],                                                # 82 rather stay home
 [V("3701084", 1)],                                                 # 83 pandemic
 [V("35333178", 1)],                                                # 84 go home
 [V("6185249", 1)],                                                 # 85 studies
 [O("illus", C("G4"))],                                             # 86 dream
 [O("illus", C("G6"))],                                             # 87 one small stall
 # ---- the other side
 [G("three")],                                                      # 88
 [M("andhra")],                                                     # 89
 [O("c412", V("16456496", 10))],                                     # 90 four to midnight
 [G("income")],                                                     # 91
 [V("39256493", 1)],                                                # 92 waited for a train
 [O("illus", C("G7"))],                                             # 93
 [M("walk", w=0.6), V("29726641", 1, w=0.4)],                       # 94
 [V("35333121", 1, w=0.6), V("35644820", 0, w=0.4)],                # 95
 # ---- ending
 [V("37056813", 8)],                                                # 96
 [G("notice_back")], [G("tag")],                                    # 97-98
 [G("bar2", w=0.6), V("31852375", 2, w=0.4)],                       # 99
 [G("inventor")], [G("nameless")],                                  # 100-101
 [V("31852375", 8)],                                                # 102
 [O("ask", V("30505187", 8))],                                      # 103
]
CHAPTERS = {50: "THE HISTORY", 66: "THE MISSING PIECE", 88: "THE OTHER SIDE"}
TITLE_AFTER = 8
TITLE = "WHO REALLY MAKES MONEY\nFROM PANI PURI?"
# soft sounds: (line, position inside the line 0-1, kind)
SFX = ([(1, .2, "thud"), (44, .37, "thud"), (55, .37, "thud"), (38, .28, "thud"), (48, .55, "ping"), (64, .3, "ping"), (74, .2, "ping")]
       + [(57, k, "thud") for k in (.34, .57, .76)] + [(4, k, "ping") for k in (.05, .22, .4, .57, .74)] + [(8, .06, "ping"), (8, .23, "ping")])


GAP, LEAD, TAIL, CARD = 0.35, 0.3, 3.8, 2.0
MUSIC = os.environ.get("MUSIC", os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.11"))
B = os.path.join(HERE, "build", "doc")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
PREVIEW = bool(os.environ.get("PREVIEW"))
if PREVIEW:
    W, H = 960, 540
XF = int(0.4 * FPS)
BLACK_AFTER, BLACK = 71, 1.8          # "But that money isn't his." then black, no music

CAPS = json.load(open(os.path.join(B, "lines_display.json"), encoding="utf-8"))
SPOKEN = json.load(open(os.path.join(B, "lines.json"), encoding="utf-8"))
assert len(CAPS) == len(SPOKEN) == len(VIS) == 104, (len(CAPS), len(SPOKEN), len(VIS))


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 narration + timeline (voice already made; chapter cards are silent gaps)
sr = 24000
parts, t, segs, timeline = [np.zeros(int(LEAD * sr), np.float32)], LEAD, [], []
for li in range(104):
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
    pad = GAP if li < 103 else TAIL
    parts.append(np.zeros(int(pad * sr), np.float32)); t += pad
    timeline.append(("line", li, seg_start, t))
    if li == BLACK_AFTER:
        timeline.append(("black", 0, t, t + BLACK)); quiet = (t - 0.1, t + BLACK)
        parts.append(np.zeros(int(BLACK * sr), np.float32)); t += BLACK
total = t
sf.write(os.path.join(B, "narration.wav"), np.concatenate(parts), sr)
timing = {"total_duration": round(total, 3), "lead_in": LEAD, "tail_out": TAIL, "segments": segs}
json.dump(timing, open(os.path.join(B, "timing.json"), "w"), indent=1)
print(f"narration {total:.1f}s = {total / 60:.2f} min")
if os.environ.get("AUDIO_ONLY"):
    sys.exit(0)

import gfx  # noqa: E402
import panipuri_maps  # noqa: E402

# ---------- 2 frames
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.6, 1)[..., None]


def ease(k): return k * k * (3 - 2 * k)


def cover(fr, xc, z=1.0, yc=0.5):
    h, w = fr.shape[:2]
    s = max(W / w, H / h) * z
    cx = min(max(xc * w, W / 2 / s), w - W / 2 / s)
    cy = min(max(yc * h, H / 2 / s), h - H / 2 / s)
    M_ = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(fr, M_, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def vid_frames(name, start, xc, yc, n):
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
        yield cover(fr, xc, 1.0 + 0.05 * ease(f / max(n - 1, 1)), yc)


_IMG = {}
MARK = (0.91, 0.84)


def load(name):
    if name not in _IMG:
        for p in (os.path.join(HI, name + ".jpg"), os.path.join(GM, name + ".png")):
            if os.path.exists(p):
                im = cv2.imread(p)
                if p.endswith(".png"):                  # paint out the small Gemini mark
                    h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8)
                    cv2.circle(m, (int(MARK[0] * w), int(MARK[1] * h)), int(0.032 * w), 255, -1)
                    im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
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
        fr = panipuri_maps.MAPS[name](f / max(n - 1, 1))
        fr = np.asarray(fr) if not isinstance(fr, np.ndarray) else fr
        if fr.shape[2] == 4: fr = fr[..., :3]
        if fr.shape[1] != W: fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        yield fr


FONT_B = "C:/Windows/Fonts/georgiab.ttf"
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


def gfx_frames(name, n):
    for f in range(n):
        fr = gfx.G[name](f / max(n - 1, 1), n / FPS)
        yield fr if W == 1920 else cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)


def ov_frames(name, v, n):
    """Draws a gfx overlay (always laid out at 1920x1080) over another visual."""
    for f, fr in enumerate(gen_visual(v, n)):
        if W != 1920: fr = cv2.resize(fr, (1920, 1080))
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        gfx.OV[name](ImageDraw.Draw(im, "RGBA"), im, f / max(n - 1, 1), n / FPS)
        fr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        yield fr if W == 1920 else cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)


def card_frames(title, n, bg_src):
    sc = W / 1920
    bg = cv2.GaussianBlur(cv2.resize(bg_src, (W // 8, H // 8)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.25).astype(np.uint8)
    lines = title.split("\n")
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    big = len(lines) > 1
    sz = int((96 if big else 100) * sc)
    f1 = ImageFont.truetype(FONT_B, sz)
    for j, s in enumerate(lines):
        d.text((W / 2, H / 2 + (j - (len(lines) - 1) / 2) * sz * 1.3 - 30 * sc), s, font=f1, anchor="mm", fill=(236, 176, 58))
    yl = H / 2 + (150 if big else 70) * sc
    d.line([(W / 2 - 160 * sc, yl), (W / 2 + 160 * sc, yl)], fill=(236, 176, 58), width=3)
    card = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    for f in range(n):
        a = min(1.0, f / 10, (n - 1 - f) / 10)
        yield (card.astype(np.float32) * a + bg.astype(np.float32) * (1 - a)).astype(np.uint8)


def gen_visual(v, n):
    if v[0] == "vid": return vid_frames(v[1], v[2], v[3], v[4], n)
    if v[0] == "img": return img_frames(v[1], v[2], v[3], n)
    if v[0] == "cover": return cover_frames(v[1], v[2], v[3], n)
    if v[0] == "gfx": return gfx_frames(v[1], n)
    if v[0] == "ov": return ov_frames(v[1], v[2], n)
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
    elif ent[0] == "black":
        gens = [gfx_frames("black", n_tot)]
    else:
        vis = VIS[ent[1]]
        ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
        cuts = list(np.round(np.cumsum(np.r_[0, ws]) * n_tot).astype(int))
        gens = [gen_visual(v, cuts[j + 1] - cuts[j]) for j, v in enumerate(vis)]
    f_local = 0
    kinds = [v[0] for v in VIS[ent[1]]] if ent[0] == "line" else [""]
    for g, kd in zip(gens, kinds):
        vg = 0.75 + 0.25 * vig if kd in ("gfx", "map") else vig          # drawn scenes: lighter dark corners
        for fr in g:
            fr = (fr.astype(np.float32) * vg).astype(np.uint8)
            if f_local < XF and k > 0 and ent[0] != "black":
                a = ease((f_local + 1) / XF)
                fr = (fr.astype(np.float32) * a + prev.astype(np.float32) * (1 - a)).astype(np.uint8)
            p.stdin.write(fr.tobytes()); f_local += 1
            last = fr
    prev = last
    written = end_f
    print("seg", k + 1, "/", len(timeline), ent[0], n_tot, flush=True)
p.stdin.close(); p.wait()

# ---------- 3 soft sounds + audio mix
def snd(kind):
    x = np.arange(int(sr * (0.5 if kind == "thud" else 0.35))) / sr
    if kind == "thud": return 0.5 * np.sin(2 * np.pi * (70 - 40 * x) * x) * np.exp(-x * 14)
    return 0.10 * (np.sin(2 * np.pi * 1320 * x) + 0.6 * np.sin(2 * np.pi * 1980 * x)) * np.exp(-x * 16)


sfx = np.zeros(int(total * sr) + sr, np.float32)
span = {e[1]: (e[2], e[3]) for e in timeline if e[0] == "line"}
for li, k, kind in SFX:
    i = int((span[li][0] + k * (span[li][1] - span[li][0])) * sr); s = snd(kind); sfx[i:i + len(s)] += s
sf.write(os.path.join(B, "sfx.wav"), sfx, sr)
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-i", raw_v, "-i", os.path.join(B, "narration.wav"),
     "-stream_loop", "-1", "-i", MUSIC, "-i", os.path.join(B, "sfx.wav"), "-filter_complex",
     f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3,volume=0:enable='between(t,{quiet[0]:.2f},{quiet[1]:.2f})'[m0];"
     "[1:a]asplit[v][sc];[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m];"
     "[v][m][3:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-vf", f"fade=t=out:st={total - 1.0:.2f}:d=1.0",
     "-c:v", "libx264", "-crf", "18", "-preset", "veryfast" if PREVIEW else "medium", "-c:a", "aac", "-b:a", "192k",
     "-t", f"{total:.3f}", raw])

# ---------- 4 captions (bottom) + on-screen text + end-card text
sc = W / 1920
ass = os.path.join(B, "caps.ass")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
for w in words:                          # a recognised word can start inside the pause: keep it in its own line
    w["s"] = max(w["s"], segs[w["seg"]]["start"]); w["e"] = max(w["e"], w["s"] + 0.05)
json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
wc.build_ass(words, ass, W, H, y=int(975 * sc), size=int(58 * sc))
final = os.path.join(OUT, "PANIPURI_Documentary" + ("_preview" if PREVIEW else "") + ".mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total / 60:.2f} min")
