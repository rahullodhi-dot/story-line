"""KUNDAL - The Story of the Indian Earring. 16:9 documentary (~9 min).

Calmer than the reels: Ruhaan voice at speed 1.0, longer gaps, 0.45s dissolves
between lines, chapter title cards, approved long-video music.
    python build_doc.py            (env TTS=kokoro for a free draft; AUDIO_ONLY=1)
"""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
sys.path.insert(0, ENG); sys.path.insert(0, HERE)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402
import maps9  # noqa: E402

PY = sys.executable
W, H, FPS = 1920, 1080, 30
maps9.set_size(W, H)
ST, HI = os.path.join(HERE, "stock"), os.path.join(HERE, "hist")


def V(name, start=0.0, xc=0.5, w=1.0): return ("vid", name, start, xc, 1.0, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)
def CH(title): return ("CHAPTER", title)


S = None  # spoken = caption
SCRIPT = [
 # ---- 0 cold open
 ("Earrings only for girls? Then why did Karna, Ram and Krishna all wear them?", S,
  [C("met_kundal", w=0.4), I("karna_1", w=0.3), I("krishna2_0", "pull", w=0.3)]),
 ("Kings and gods, carved in stone. Many with heavy kundal.", S, [I("hoysala_kundal_1", w=0.5), I("hoysala_kundal_2", "pull", w=0.5)]),
 ("Today, people call men's earrings a trend. It isn't.", S, [V("31485217", 2)]),
 ("A surgeon wrote down rules for piercing a child's ear.", S, [I("sushruta_manuscript_0", "pan-right", fit=1.4)]),
 ("About two thousand years ago.", S, [I("sushruta_statue_0")]),
 ("And India's skill in rebuilding a human nose...", S, [C("g5_sushruta_leaf")]),
 ("would one day be copied in London.", S, [V("5372949", 1, w=0.5), I("gentlemans_magazine_0", w=0.5)]),
 ("But first, the warrior who cut off his own earrings.", S, [C("g1_karna_gives", "pull")]),
 CH("KUNDAL\nThe Story of the Indian Earring"),
 CH("I. The Warrior's Earrings"),
 ("In the Mahabharata, one warrior was born different.", S, [I("kurukshetra_0", "pan-right", fit=1.3)]),
 ("Karna. Son of Kunti, and of Surya, the Sun god.", S, [I("surya_3", w=0.5), V("5446620", 1, w=0.5)]),
 ("He came into the world wearing golden armour, the kavach.", S, [C("g1_karna_gives", xc=0.42)]),
 ("And two shining earrings, the kundal.", S, [C("met_kundal_pair")]),
 ("They were part of his body.", S, [C("g4_king_kundal", xc=0.4)]),
 ("As long as he wore them, no weapon could kill him.", S, [I("karna_3")]),
 ("And that was a problem for Indra, king of the gods.", S, [I("kurukshetra_3")]),
 ("Because in the coming war, Karna would face Indra's son, Arjuna.", S, [I("karna_0", "pan-left", fit=1.3)]),
 ("One night, Surya came to Karna in a dream, with a warning.", S, [C("g2_surya_dream")]),
 ("Indra will come to you, dressed as a Brahmin.", S, [C("g2_surya_dream", "pull", xc=0.65)]),
 ("He will ask for your kundal. Do not give them.", S, [C("met_kundal")]),
 ("But Karna had made a vow. He never refused a Brahmin who asked.", S, [I("surya_2")]),
 ("Then one noon, as Karna prayed to the Sun, the Brahmin came. And he asked.", S, [V("5446620", 4)]),
 ("Karna knew exactly who he was.", S, [C("g1_karna_gives", xc=0.62)]),
 ("He asked for one thing in return.", S, [I("karna_1", "pull")]),
 ("Indra's Shakti. A spear that could kill any enemy, but only once.", S, [I("kurukshetra_0", "push")]),
 ("Indra agreed.", S, [I("surya_3", "pull")]),
 ("Then, smiling, Karna cut the armour and the earrings from his own body.", S, [C("g1_karna_gives", "pull")]),
 ("He saved that spear for Arjuna, but had to use it on Bhima's son, Ghatotkacha.", S, [I("ghatotkacha_3", "pan-right", fit=1.3)]),
 ("When Karna finally faced Arjuna, the spear was gone. And so was his protection.", S, [I("karna_3", "pull")]),
 ("India remembers him as Daanveer. The greatest giver.", "India remembers him as Daan-veer. The greatest giver.", [V("24826314", 1)]),
 ("Karna was born with his kundal. Everyone else had to earn theirs.", S, [C("met_kundal_pair", "pull")]),
 CH("II. Older Than History"),
 ("And Indians had been earning them for a very long time.", S, [V("35822699", 1)]),
 ("Mohenjo-daro, more than four thousand years ago.", S, [M("indus")]),
 ("Archaeologists found gold hidden under the floors of rich homes.", S, [I("mohenjo_site_0", "pan-right", fit=1.2)]),
 ("Beads. Bangles. Necklaces. Family wealth, kept safe.", S, [I("mohenjo_site_2", w=0.5), V("8849053", 1, w=0.5)]),
 ("Two thousand years later, the Satavahana kings ruled the Deccan.", S, [M("deccan")]),
 ("Their goldsmiths made ear ornaments so big and so heavy, they look impossible to wear.", S,
  [C("met_kundal", w=0.5), C("met_kundal3", "pull", w=0.5)]),
 ("So how did anyone wear them? The answer is carved in stone.", S, [I("hoysala_kundal_2")]),
 ("In old Indian sculpture, men and women both wear earrings.", S, [I("shiva_kundal_3", w=0.5), I("hoysala_kundal_1", "pull", w=0.5)]),
 ("Their earlobes are stretched long, sometimes almost to the shoulders.", S, [I("buddha_ears2_0", w=0.5), I("buddha_ears2_3", w=0.5)]),
 ("The Ajanta caves, painted about fifteen hundred years ago.", S, [M("ajanta")]),
 ("Here, the Bodhisattva Padmapani wears a golden kundal.", S, [I("ajanta_padmapani_0", w=0.5), I("ajanta_padmapani_3", w=0.5)]),
 ("So how did an ordinary child get his kundal?", S, [V("37728771", 1)]),
 CH("III. Karnavedha"),
 ("Through a ceremony called Karnavedha. Literally, piercing the ear.",
  "Through a ceremony called Karna-vaydha. Literally, piercing the ear.", [V("8811137", 1)]),
 ("It is one of the sixteen sanskars.", S, [V("34565050", 1)]),
 ("The rites that mark a Hindu life, from before birth to death.", S, [V("5949602", 1)]),
 ("And it was done for boys and girls alike.", S, [V("6386598", 1)]),
 ("Its rules even appear in an unexpected place. A surgery book.", S, [I("sushruta_manuscript_4", "pan-right", fit=1.5)]),
 ("The Sushruta Samhita.", S, [I("sushruta_manuscript_0")]),
 ("It says: pierce the ears on an auspicious day, in the sixth or seventh month.", S, [V("34579325", 1)]),
 ("Some read that as the child's age. Others, as the month of the year.", S, [V("10719866", 1)]),
 ("Seat the child on a nurse's lap. Give him toys, to keep him calm.", S, [V("8855212", 2)]),
 ("For a boy, pierce the right ear first. For a girl, the left.", S, [V("7297903", 1)]),
 ("Why do it at all? Sushruta gives two reasons.", S, [V("7477554", 1)]),
 ("To protect the child from evil influences. And for beauty.", S, [V("8810905", 1, w=0.5), V("8751575", 1, w=0.5)]),
 ("Later, people linked it to health and memory.", S, [V("10835737", 1)]),
 ("But in his chapter on ear piercing, Sushruta gives only those two.", S, [I("sushruta_manuscript_4", "push")]),
 ("What he does write about, in detail, is what happens when things go wrong.", S, [V("5767251", 1)]),
 CH("IV. The Surgeon of Kashi"),
 ("A pierced earlobe could split. From a blow. From disease.", S, [V("8844353", 1)]),
 ("And heavy gold made a stretched lobe even more fragile.", S, [C("g4_king_kundal", "pull", xc=0.4)]),
 ("Sushruta wrote the fix. So who was he?", S, [I("sushruta_statue_2")]),
 ("Tradition says he lived in Kashi, on the banks of the Ganga.", S, [M("kashi", w=0.5), V("37110601", 1, w=0.5)]),
 ("His teacher was said to be Dhanvantari, god of medicine, reborn as Kashi's king.",
  "His teacher was said to be Dhanvantari, god of medicine, reborn as Kashi's king.", [I("dhanvantari_1")]),
 ("His book is around two thousand years old.", S, [I("sushruta_manuscript_0", "pan-left", fit=1.4)]),
 ("It lists more than a hundred surgical instruments.", S, [V("7585005", 1)]),
 ("His students practised cutting on gourds and melons before they touched a patient.", S, [I("sushruta_statue_0", "pull")]),
 ("For a torn earlobe, he describes fifteen ways to join it.", S, [I("sushruta_manuscript_4", "pan-left", fit=1.5)]),
 ("Ten that work. Five, he says, rarely succeed.", S, [V("5721606", 1)]),
 ("When too little skin was left, he borrowed a flap from the cheek.", S, [V("7584846", 1)]),
 ("Still attached at one end, so it stays alive.", S, [V("7585009", 1)]),
 ("Surgeons today call this a pedicle flap. It is still used in operating rooms.", S, [V("7584434", 1, w=0.5), V("33481533", 1, w=0.5)]),
 ("And right after the earlobe, his book turns to something bigger. The nose.", S, [C("g5_sushruta_leaf", "pull")]),
 CH("V. The Nose"),
 ("In ancient India, losing your nose was a mark of deep shame.", S, [V("7297906", 1)]),
 ("It was a known punishment.", S, [I("shurpanakha_0", "pan-right", fit=1.2)]),
 ("Even the Ramayana has it. Remember Shurpanakha? She lost her nose, and her ears.", S, [I("shurpanakha_3")]),
 ("Sushruta's answer: measure the wound with a leaf.", S, [C("g5_sushruta_leaf", xc=0.6)]),
 ("Cut skin of the same shape from the cheek, and fix it over the wound.", S, [V("13075639", 1)]),
 ("Shape a new nose. Put two small tubes inside, so the patient can breathe.", S, [I("carpue_5")]),
 ("Then let it heal.", S, [V("7299420", 1)]),
 ("This is why many surgeons call Sushruta the father of plastic surgery.", S, [I("sushruta_statue_2", "pull")]),
 ("Around twelve hundred years ago, his book was translated into Arabic, in Baghdad.", S, [M("kashi_baghdad", w=0.55), I("baghdad_0", w=0.45)]),
 ("But in Europe, few had heard of India's method.", S, [I("tagliacozzi_0")]),
 ("Until a bullock driver lost his nose.", S, [V("4571674", 1)]),
 CH("VI. India to London"),
 ("1792. The Third Anglo-Mysore War.", "Seventeen ninety-two. The Third Anglo-Mysore War.", [M("mysore_pune", w=0.5), I("seringapatam_1", w=0.5)]),
 ("A man named Cowasjee drives bullock carts for the British army.", S, [I("tipu_war_1")]),
 ("He is captured. His nose is cut off.", S, [I("seringapatam_2", "pan-left", fit=1.3)]),
 ("About a year later, near Pune, a local craftsman repairs his nose.", S, [C("g6_pune_1793", xc=0.3)]),
 ("He is not a famous surgeon. In India, this skill had been practised for generations.", S, [I("pune_1790s_0", "pan-right", fit=1.3)]),
 ("He takes skin from Cowasjee's forehead, folds it down, and builds a new one.", S, [C("g6_pune_1793", "push", xc=0.4)]),
 ("Two British surgeons from Bombay watch the whole operation.", S, [C("g6_pune_1793", "pull", xc=0.55)]),
 ("The new nose looks almost natural.", S, [I("gentlemans_magazine_0", "push")]),
 ("A British painter, James Wales, paints Cowasjee's portrait. Proof.", S, [V("11137423", 1, w=0.5), I("gentlemans_magazine_0", "pull", w=0.5)]),
 ("In October 1794, a London magazine prints the story.", "In October seventeen ninety-four, a London magazine prints the story.", [M("pune_london")]),
 ("One reader is a London surgeon, Joseph Carpue.", "One reader is a London surgeon, Joseph Carpew.", [I("carpue_0")]),
 ("For years, he practises the method on dead bodies.", S, [I("london_1800_2")]),
 ("In 1814, he performs it on a living patient in London. It works.", "In eighteen fourteen, he performs it on a living patient in London. It works.", [I("carpue_4")]),
 ("Surgeons still call it the Indian method.", S, [I("carpue_5", "pull")]),
 ("And the earring? Look around you.", S, [V("7297903", 3)]),
 CH("VII. Today"),
 ("Walk through any Indian city today.", S, [V("31485217", 5)]),
 ("Cricketers. Actors. College boys. Many wear earrings again.", S, [V("31139871", 1, w=0.5), V("36957997", 1, w=0.5)]),
 ("Some call it a new trend.", S, [V("8751575", 4)]),
 ("But Karna wore them. Sushruta wrote the rules.", S, [C("g1_karna_gives", w=0.5), I("sushruta_statue_2", w=0.5)]),
 ("Indian men have worn earrings for over two thousand years.", S, [C("met_kundal_pair")]),
 ("So next time someone says earrings are only for girls...", S, [V("7297906", 2)]),
 ("tell them about Karna. And the surgeon of Kashi.", S, [C("met_kundal", "pull")]),
]

GAP, LEAD, TAIL, CARD = 0.85, 0.5, 3.5, 3.4
TTS = os.environ.get("TTS", "eleven")
SPEED = os.environ.get("SPEED", "1.0" if TTS == "eleven" else "0.92")
MUSIC = os.environ.get("MUSIC", os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.11"))
B = os.path.join(HERE, "build", "doc"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
XF = int(0.45 * FPS)


def run(cmd):
    subprocess.check_call(cmd)


LINES = [x for x in SCRIPT if x[0] != "CHAPTER"]
spoken = [l[1] or l[0] for l in LINES]

# ---------- 1 voice
json.dump(spoken, open(os.path.join(B, "lines.json"), "w"))
if TTS == "eleven":
    run([PY, os.path.join(ENG, "tts_eleven.py"), os.path.join(B, "lines.json"), B, "", "", SPEED])
else:
    run([PY, os.path.join(ENG, "tts.py"), os.path.join(B, "lines.json"), B, "bm_george", "en-gb", SPEED])

# ---------- 2 narration + timeline (chapter cards are silent gaps)
sr = 24000
parts, t, segs, timeline = [np.zeros(int(LEAD * sr), np.float32)], LEAD, [], []
li = 0
for item in SCRIPT:
    if item[0] == "CHAPTER":
        timeline.append(("card", item[1], t, t + CARD))
        parts.append(np.zeros(int(CARD * sr), np.float32)); t += CARD
        continue
    a, sr = sf.read(os.path.join(B, f"line{li:02d}.wav"), dtype="float32")
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.1 * sr)]
    seg_start = t
    parts.append(a)
    segs.append({"id": li + 1, "caption": item[0], "vo": spoken[li], "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
    t += len(a) / sr
    pad = GAP if li < len(LINES) - 1 else TAIL
    parts.append(np.zeros(int(pad * sr), np.float32)); t += pad
    timeline.append(("line", li, seg_start, t))
    li += 1
total = t
sf.write(os.path.join(B, "narration.wav"), np.concatenate(parts), sr)
timing = {"total_duration": round(total, 3), "lead_in": LEAD, "tail_out": TAIL, "segments": segs}
json.dump(timing, open(os.path.join(B, "timing.json"), "w"), indent=1)
print(f"narration {total:.1f}s = {total / 60:.2f} min")
if os.environ.get("AUDIO_ONLY"):
    sys.exit(0)

# ---------- 3 frames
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
    speed = 0.85                              # slight slow-motion feels calmer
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
        im = cv2.imread(os.path.join(HI, name + ".jpg"))
        if im is None:
            raise SystemExit(f"missing image {name}")
        _IMG[name] = im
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
        yield maps9.MAPS[name](f / max(n - 1, 1))


FONT_B = "C:/Windows/Fonts/georgiab.ttf"; FONT = "C:/Windows/Fonts/georgia.ttf"


def card_frames(title, n, bg_src):
    bg = cv2.GaussianBlur(cv2.resize(bg_src, (W // 8, H // 8)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.25).astype(np.uint8)
    lines = title.split("\n")
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    big = len(lines) > 1
    f1 = ImageFont.truetype(FONT_B, 130 if big else 84); f2 = ImageFont.truetype(FONT, 52)
    d.text((W / 2, H / 2 - (40 if big else 0)), lines[0], font=f1, anchor="mm", fill=(236, 176, 58))
    if big:
        d.text((W / 2, H / 2 + 80), lines[1], font=f2, anchor="mm", fill=(240, 230, 210))
    d.line([(W / 2 - 160, H / 2 + (150 if big else 70)), (W / 2 + 160, H / 2 + (150 if big else 70))], fill=(236, 176, 58), width=3)
    card = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    for f in range(n):
        a = min(1.0, f / 12, (n - 1 - f) / 12)
        yield (card.astype(np.float32) * a + bg.astype(np.float32) * (1 - a)).astype(np.uint8)


def gen_visual(v, n):
    if v[0] == "vid": return vid_frames(v[1], v[2], v[3], n)
    if v[0] == "img": return img_frames(v[1], v[2], v[3], n)
    if v[0] == "cover": return cover_frames(v[1], v[2], v[3], n)
    return map_frames(v[1], n)


raw_v = os.path.join(B, "video.mp4")
p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                      "-pix_fmt", "yuv420p", raw_v], stdin=subprocess.PIPE)
prev = np.zeros((H, W, 3), np.uint8)
written = 0
for k, ent in enumerate(timeline):
    end_f = int(round(ent[3] * FPS)) if k < len(timeline) - 1 else int(round(total * FPS))
    n_tot = end_f - written
    if ent[0] == "card":
        gens = [card_frames(ent[1], n_tot, prev)]
        cuts = [0, n_tot]
    else:
        vis = SCRIPT_LINES = LINES[ent[1]][2]
        ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
        cuts = list(np.round(np.cumsum(np.r_[0, ws]) * n_tot).astype(int))
        gens = [gen_visual(v, cuts[j + 1] - cuts[j]) for j, v in enumerate(vis)]
    f_local = 0
    for g in gens:
        for fr in g:
            fr = (fr.astype(np.float32) * vig).astype(np.uint8)
            if f_local < XF:                       # dissolve from the previous frame
                a = ease((f_local + 1) / XF)
                fr = (fr.astype(np.float32) * a + prev.astype(np.float32) * (1 - a)).astype(np.uint8)
            p.stdin.write(fr.tobytes()); f_local += 1
            last = fr
    prev = last
    written = end_f
    print("seg", k + 1, "/", len(timeline), ent[0], n_tot)
# fade the last second to black
p.stdin.close(); p.wait()

# ---------- 4 audio mix
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-i", raw_v, "-i", os.path.join(B, "narration.wav"),
     "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
     f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3[m0];"
     "[1:a]asplit[v][sc];[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m];"
     "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-vf", f"fade=t=out:st={total - 1.5:.2f}:d=1.5",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])

# ---------- 5 captions (bottom) + opening hook text
ass = os.path.join(B, "caps.ass")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
wc.build_ass(words, ass, W, H, y=975, size=58)
big_style = "Style: Big,Segoe UI Black,110,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,7,4,5,40,40,0,1\n"
txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
hook_end = segs[1]["start"]
txt += (f"Dialogue: 1,{wc.t_ass(0)},{wc.t_ass(hook_end)},Big,,0,0,0,,"
        r"{\an5\pos(960,170)\fscx110\fscy110\t(0,160,\fscx100\fscy100)\fad(0,150)}EARRINGS ONLY FOR GIRLS?" + "\n")
open(ass, "w", encoding="utf-8").write(txt)
final = os.path.join(OUT, "KUNDAL_Documentary.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total / 60:.2f} min")
