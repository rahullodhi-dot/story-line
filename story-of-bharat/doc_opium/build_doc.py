"""HOW INDIAN OPIUM BUILT HONG KONG: 16:9 documentary (~8.4 min).

Same builder as doc_panipuri: Ruhaan voice (build/doc/line00-105.wav), dissolves, chapter cards, calm music,
karaoke captions, animated maps (opium_maps.py) and graphics (opium_gfx.py), soft synthesized sounds.
Assets: ../opium_assets/{stock,hist,gemini}. Flow clips from other accounts go in stock/ as F1..F8.mp4:
any F*.mp4 that exists replaces the still on its shot (see FLOW below).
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
A = os.path.join(HERE, "..", "opium_assets")
sys.path.insert(0, ENG); sys.path.insert(0, A)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

W, H, FPS = 1920, 1080, 30
ST, HI, GM = os.path.join(A, "stock"), os.path.join(A, "hist"), os.path.join(A, "gemini")
# Flow clips made on other accounts land in test15/assets/flow_user/: copy them next to the stock clips
import glob, shutil  # noqa: E402
for _f in glob.glob(os.path.join(HERE, "test15", "assets", "flow_user", "*.mp4")):
    if not os.path.exists(os.path.join(ST, os.path.basename(_f))):
        shutil.copy(_f, ST)


def V(name, start=0.0, xc=0.5, w=1.0, yc=0.5): return ("vid", name, start, xc, yc, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)
def G(name, w=1.0): return ("gfx", name, 0, 0, 0, w)
def O(name, v): return ("ov", name, v, 0, 0, v[5])
def il(v): return O("illus", v)


def FLOW(fid, still, w=1.0):
    """Use the Flow clip F<n>.mp4 when it has been made, else the Gemini still."""
    return V(fid, 0, w=w) if os.path.exists(os.path.join(ST, fid + ".mp4")) else il(C(still, "push", w=w))


VIS = [
 # ---- cold open
 [V("flow_hongkong", 0, w=0.5), M("hook", w=0.5)],                  # 0 Hong Kong became British... your country grew it
 [il(C("G02_poppy"))],                                               # 1 poppy fields in Bihar
 [V("wan_humen", 0)],                                                # 2 20,000 chests destroyed
 [V("flow_sepoys", 0)],                                              # 3 Indian soldiers
 [V("2856781", 2)],                                                  # 4 a giant bank, born in Hong Kong
 [il(C("G01_coins", w=0.48)), G("hidden", w=0.52)],                  # 5 rich men, names on a hospital and a dock
 [G("question")],                                                    # 6 who got rich, who paid
 [V("37099166", 1)],                                                 # 7 one farmer, one flower
 # ---- 1 the flower
 [il(C("G00_ramdin"))],                                              # 8 meet Ramdin
 [M("patna")],                                                       # 9 near Patna, 1830s
 [V("wan_ramdin", 0)],                                               # 10 field turns white
 [FLOW("W1", "G03_pod")],                                            # 11 cuts the pods
 [il(C("G04_scrape"))],                                              # 12 scrapes the sap
 [il(C("G05_wheat", "pan"))],                                        # 13 why not wheat
 [il(C("G00_ramdin", "push", xc=0.55))],                             # 14 not much of a choice
 [O("dept", I("eic_arms"))],                                         # 15 Opium Department
 [FLOW("F1", "G06_ledger")],                                         # 16 cash in advance
 [O("price", C("G06_ledger", "pull"))],                              # 17 price the Company fixes
 [il(C("G00_ramdin", "pull"))],                                      # 18 sell to no one else
 [O("src_sherwill", I("sherwill_exam", w=0.5)), M("factories", w=0.5)],  # 19 two factories
 [M("to_patna")],                                                    # 20 sap goes to Patna
 [O("src_sherwill", I("sherwill_ball"))],                            # 21 roll it into balls
 [V("flow_litho", 0)],                                               # 22 shelves like a fort
 [il(C("G07_chests", w=0.5)), FLOW("F2", "G07_chests", w=0.5) if os.path.exists(os.path.join(ST, "F2.mp4")) else M("river", w=0.5)],  # 23 chests down the river
 [il(C("G07_chests", "pull"))],                                      # 24 not for Britain or India
 [G("black")],                                                       # 25 so who was it for
 # ---- 2 the problem
 [O("src_canton", I("canton", "pan-right"))],                        # 26 a whole nation to buy a drug
 [FLOW("F7", "G01_coins") if os.path.exists(os.path.join(ST, "F7.mp4")) else V("20231457", 1)],  # 27 a cup of tea
 [I("tea_clipper")],                                                 # 28 hooked on Chinese tea
 [il(C("G09_refuse"))],                                              # 29 China wants nothing
 [M("silver_in")],                                                   # 30 pays in silver
 [FLOW("F8", "G01_coins")],                                          # 31 bleeding silver
 [O("src_den", I("den"))],                                           # 32 one thing people will pay for
 [G("opium")],                                                       # 33 Opium.
 [O("banned", I("daoguang"))],                                       # 34 China has banned it
 [il(C("G10_official"))],                                            # 35 a clever way around the law
 [O("cross", I("clipper"))],                                         # 36 doesn't carry it itself
 [FLOW("F3", "G10_official")],                                       # 37 auction in Calcutta
 [I("red_rover")],                                                   # 38 traders smuggle it
 [M("silver_out", w=0.45), V("flow_hongkong", 1, w=0.55)],          # 39 silver flows back, a harbour of its own
 # ---- 3 the chest
 [il(C("G12_chest"))],                                               # 40 what does a chest look like
 [G("chest40", w=0.45), G("weight", w=0.55)],                        # 41 forty balls, 65 kg
 [M("route")],                                                       # 42 across the Bay of Bengal
 [I("anonyma")],                                                     # 43 Straits of Malacca
 [O("src_huggins", I("lintin", "pan-right"))],                       # 44 Lintin, floating warehouses
 [O("src_canton", I("canton", w=0.45)), V("flow_lintin", 0, w=0.55)],  # 45 pay in Canton, boats at night
 [G("c40k")],                                                        # 46 40,000 chests
 [M("sources")],                                                     # 47 Patna, Ghazipur, Malwa, Bombay
 [M("delta_pre")],                                                   # 48 something else on that coast
 [I("hk_allom", "pan-left", w=0.5), FLOW("F4", "G00_hongkong", w=0.5)],  # 49 rocky island, ships shelter
 [O("lt_hk", M("delta"))],                                           # 50 its name is Hong Kong
 [il(C("G01_coins", "push", xc=0.4))],                               # 51 the money is huge
 [G("bars", w=0.5), G("rupee7", w=0.5)],                             # 52 second-biggest income, 1 in 7
 [I("gov_calcutta")],                                                # 53 paying for an empire
 [I("whampoa")],                                                     # 54 China pushes back
 # ---- 4 the beach
 [I("daoguang", w=0.45), O("lt_lin", I("lin", w=0.55))],            # 55 the emperor sends Lin Zexu
 [O("src_canton", I("canton"))],                                     # 56 surrounds the traders
 [G("c20k")],                                                        # 57 20,000 chests
 [il(C("G14_lin"))],                                                 # 58 something no one expects
 [G("sellburn")],                                                    # 59 doesn't sell, doesn't burn
 [O("src_humen", C("humen_model", w=0.6)), M("humen", w=0.4)],       # 60 trenches at Humen
 [V("wan_humen", 0, w=0.7), O("src_humen", C("humen_model2", "push", w=0.3))],  # 61 dissolve the opium
 [V("32909557", 1)],                                                 # 62 washed out to sea
 [G("tonnes")],                                                      # 63 1,000 tonnes, gone
 [O("src_nemesis", I("nemesis"))],                                   # 64 a disaster, a reason
 # ---- 5 the war
 [O("src_nemesis", C("nemesis", "push", xc=0.72))],                  # 65 Britain sends warships
 [il(C("G00_sepoys", "push", xc=0.45))],                             # 66 many soldiers are Indian
 [M("troops")],                                                      # 67 Madras, Bengal
 [O("lt_war", V("flow_sepoys", 0, w=0.7)), il(C("G00_sepoys", "pull", w=0.3))],                                 # 68 wading ashore
 [FLOW("F5", "G00_sepoys") if os.path.exists(os.path.join(ST, "F5.mp4")) else O("src_nemesis", C("nemesis", "pull", xc=0.4))],  # 69 guns and steamships
 [O("src_nanking", I("nanking", "pan-right"))],                      # 70 Treaty of Nanking
 [M("ports")],                                                       # 71 five ports
 [G("dollars")],                                                     # 72 21 million
 [il(C("G00_hongkong"))],                                            # 73 hands over the island
 [O("hk1842", I("hk1845"))],                                         # 74 Hong Kong.
 [M("recap")],                                                       # 75 grown, packed, shipped
 [FLOW("F6", "G00_hongkong", w=0.7) if os.path.exists(os.path.join(ST, "F6.mp4")) else V("flow_hongkong", 0, w=0.7), I("hk_allom", "pan-right", w=0.3)],  # 76 a British city begins
 [M("sources")],                                                     # 77 not the only one getting rich
 # ---- 6 who got rich
 [il(C("G16_wharf"))],                                               # 78 look at Bombay
 [il(C("G16_wharf", "pull", w=0.45)), O("lt_jj", I("jejeebhoy", w=0.55))],  # 79 Jejeebhoy, cotton and opium
 [O("lt_jardine", I("jardine"))],                                    # 80 partner William Jardine
 [I("east_point", "pan-right")],                                     # 81 biggest fortunes to British firms
 [I("jejeebhoy2")],                                                  # 82 one of the richest men in Bombay
 [G("jjname")],                                                      # 83 JJ Hospital
 [O("lt_sassoon", I("sassoon"))],                                    # 84 the Sassoon family
 [I("sassoon", "pull", w=0.45), M("sassoon", w=0.55)],               # 85 biggest opium traders
 [O("dock", I("dock"))],                                             # 86 Sassoon Dock, 1875
 [V("5564235", 1)],                                                  # 87 fishermen still land their catch
 [O("lt_tata", I("tata", w=0.5)), il(C("G16_wharf", "push", w=0.5, xc=0.3))],  # 88 young Jamsetji Tata
 [I("hk_allom", w=0.5), M("bank", w=0.5)],                           # 89 a new bank, 1865
 [il(C("G17_board", w=0.25)), G("founders", w=0.75)],                # 90 founding committee
 [G("hsbc", w=0.5), V("2856781", 4, w=0.5)],                         # 91 HSBC
 [G("rich")],                                                        # 92 who got rich
 [G("paid")],                                                        # 93 and who paid
 # ---- 7 who paid
 [O("src_den", I("den2"))],                                          # 94 families in China
 [O("src_den", I("den", "pull"))],                                   # 95 hollowed out homes
 [il(C("G00_ramdin"))],                                              # 96 and Ramdin
 [V("wan_ramdin", 1)],                                               # 97 took the advance
 [il(C("G18_village"))],                                             # 98 no dock, no bank
 [O("ends", G("timeline"))],                                         # 99 1913
 [M("ghazipur")],                                                    # 100 Ghazipur never closed
 [V("7033914", 1)],                                                  # 101 morphine and codeine
 [O("still", M("ghazipur"))],                                        # 102 still running
 [V("40449672", 1, w=0.5), V("37099166", 2, w=0.5)],                # 103 Hong Kong skyline ... a flower
 [G("endcard")],                                                     # 104 Story of Bharat
 [O("next", C("G19_indigo"))],                                       # 105 next: indigo
]
N = len(VIS)
CHAPTERS = {26: "THE PROBLEM", 40: "THE CHEST", 55: "THE BEACH", 65: "THE WAR", 78: "WHO GOT RICH", 94: "WHO PAID"}
TITLE_AFTER = 7
TITLE = "HOW INDIAN OPIUM\nBUILT HONG KONG"
SFX = [(0, .45, "thud"), (6, .05, "thud"), (6, .55, "thud"), (33, .1, "thud"), (63, .75, "thud"), (102, .1, "thud"),
       (46, .2, "ping"), (52, .6, "ping"), (57, .2, "ping"), (72, .2, "ping")]


GAP, LEAD, TAIL, CARD = 0.35, 0.3, 3.8, 1.6
MUSIC = os.environ.get("MUSIC", os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.11"))
B = os.path.join(HERE, "build", "doc")
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
PREVIEW = bool(os.environ.get("PREVIEW"))
if PREVIEW:
    W, H = 960, 540
XF = int(0.4 * FPS)
BLACK_AFTER, BLACK = 93, 1.2          # "And who paid?" then black, no music

CAPS = json.load(open(os.path.join(B, "lines_display.json"), encoding="utf-8"))
SPOKEN = json.load(open(os.path.join(B, "lines.json"), encoding="utf-8"))
assert len(CAPS) == len(SPOKEN) == N, (len(CAPS), len(SPOKEN), N)


def run(cmd):
    subprocess.check_call(cmd)


# ---------- 1 narration + timeline (voice already made; chapter cards are silent gaps)
sr = 24000
parts, t, segs, timeline = [np.zeros(int(LEAD * sr), np.float32)], LEAD, [], []
for li in range(N):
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
    pad = GAP if li < N - 1 else TAIL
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

import opium_gfx as gfx  # noqa: E402
import opium_maps  # noqa: E402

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
        fr = opium_maps.MAPS[name](f / max(n - 1, 1))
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
final = os.path.join(OUT, "OPIUM_HongKong_Documentary" + ("_preview" if PREVIEW else "") + ".mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total / 60:.2f} min")
