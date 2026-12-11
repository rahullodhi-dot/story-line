"""YOUR THALI HAS A PASSPORT - the hidden history of Indian food. 16:9 documentary (~8.5 min).

Based on the KUNDAL builder (reel09_karnavedha/build_doc.py): Ruhaan voice at speed 1.0,
longer gaps, 0.45 s dissolves, chapter cards, calm music. Script locked 2026-12-05 (DOC_SCRIPT.md).
Assets are shared with Reels 11 and 12: ../thali_assets/{stock,hist}.
    python build_doc.py            (AUDIO_ONLY=1 for voice + timing; TTS=kokoro for a free draft)
"""
import json, os, subprocess, sys

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
A = os.path.join(HERE, "..", "thali_assets")
sys.path.insert(0, ENG); sys.path.insert(0, A)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

PY = sys.executable
W, H, FPS = 1920, 1080, 30
ST, HI = os.path.join(A, "stock"), os.path.join(A, "hist")


def V(name, start=0.0, xc=0.5, w=1.0): return ("vid", name, start, xc, 1.0, w)
def I(name, move="push", w=1.0, fit=1.0): return ("img", name, move, fit, 0, w)
def M(name, w=1.0): return ("map", name, 0, 0, 0, w)
def C(name, move="push", w=1.0, xc=0.5): return ("cover", name, move, xc, 0, w)
def CH(title): return ("CHAPTER", title)


S = None  # spoken = caption
SCRIPT = [
 # ---- 0 cold open
 ("Vada pav, aloo paratha, makki di roti.", "Vada pao, aaloo paratha, makki di roti.",
  [V("41258676", 1, w=0.34), V("27490753", 1, w=0.33), V("7613422", 1, w=0.33)]),
 ("In 1500, India could make none of them.", "In fifteen hundred, India could make none of them.", [V("37306597", 1)]),
 ("No potato. No green chilli. No maize.", S, [V("32490172", 1, w=0.34), V("4832009", 1, w=0.33), V("38779428", 1, w=0.33)]),
 ("Even the pav came later, with the Portuguese.", "Even the pao came later, with the Portuguese.", [V("4230558", 1)]),
 ("So how did they end up on your plate?", S, [V("8811060", 1)]),
 ("Your thali has a passport.", S, [V("8811079", 1)]),
 ("And the strangest story in it belongs to a spice that was here all along.", S, [V("7791634", 1)]),
 ("A tiny black seed that made Europe sail around Africa.", S, [V("4902129", 1, w=0.5), I("carrack", "push", w=0.5)]),
 ("But first, what was on an Indian plate before any of them arrived?", S, [V("40342179", 1)]),
 CH("YOUR THALI HAS A PASSPORT\nThe hidden history of Indian food"),
 CH("I. The First Indian Thali"),
 ("Go back four and a half thousand years, to the Indus cities.", S, [M("indus")]),
 ("At a site called Farmana, scientists scraped old cooking pots and human teeth.",
  "At a site called Farmaana, scientists scraped old cooking pots and human teeth.", [I("harappa_pot", "push", w=0.5), I("mohenjo", "pan-right", w=0.5, fit=1.3)]),
 ("They found traces of ginger and turmeric.", S, [V("5636643", 1, w=0.5), V("7615432", 1, w=0.5)]),
 ("Some call it the world's oldest curry.", S, [V("4068140", 1)]),
 ("People here were growing rice, lentils and sesame.", S, [V("31967033", 1, w=0.34), V("6805041", 1, w=0.33), V("8107667", 1, w=0.33)]),
 ("They ate melons, brinjal and jujube.", S, [V("7258391", 1, w=0.34), V("5084539", 1, w=0.33), V("37804144", 1, w=0.33)]),
 ("Many plants on this plate were first tamed by farmers in this land.", S, [V("34210350", 1)]),
 ("Others had arrived so long ago, no one remembered they were foreign.", S, [V("41171448", 1)]),
 ("When Alexander's army reached India, his officers wrote about something strange.", S, [I("alexander_india", "pan-right", fit=1.3)]),
 ("A reed that makes honey, without bees.", S, [V("16025300", 1)]),
 ("That reed was sugarcane.", S, [I("sugarcane_bot", "push")]),
 ("Later, India was among the first to turn cane juice into crystal sugar.", S, [V("40990905", 1, w=0.5), V("7793218", 1, w=0.5)]),
 ("The Sanskrit word for the sugar was khanda.", "The Sanskrit word for the sugar was khanda.", [V("5987593", 1)]),
 ("It travelled west, and became the English word candy.", S, [V("7033618", 1)]),
 ("But one thing on the Indian plate would one day shake the world.", S, [V("8811060", 3)]),
 ("The heat.", S, [V("10039774", 1)]),
 CH("II. Black Gold"),
 ("Before chilli, Indian food got its fire from pepper.", S, [V("7791634", 2)]),
 ("Black pepper, and its cousin, long pepper, pippali.", S, [V("7332175", 1, w=0.5), I("pepper_bot", "push", w=0.5)]),
 ("Black pepper is native to the Western Ghats.", S, [M("ghats")]),
 ("And the world could not get enough of it.", S, [V("35123230", 1)]),
 ("In Kerala, pepper is still called black gold.", S, [V("7332191", 1, w=0.5), V("35440610", 1, w=0.5)]),
 ("In Egypt, peppercorns were found in the mummy of Pharaoh Ramesses the Second.", S, [I("ramesses_mummy", "push")]),
 ("Rome bought so much Indian pepper that the writer Pliny complained about the cost.", S, [I("rome", "pan-right", fit=1.2)]),
 ("Roman ships sailed to Muziris, on the Kerala coast, to buy it.", S, [M("muziris")]),
 ("They paid in gold and silver.", S, [I("roman_coin", "push")]),
 ("Hoards of Roman coins have been dug up across South India.", S, [I("peutinger", "pan-right", fit=1.4)]),
 ("In 408, when Rome paid a ransom to the Goths, pepper was part of the price.",
  "In four hundred and eight, when Rome paid a ransom to the Goths, pepper was part of the price.", [I("rome", "pan-left", fit=1.4)]),
 ("Thousands of pounds of it.", S, [V("4902129", 3)]),
 ("But by the fifteenth century, Europe had a problem.", S, [I("feast", "push")]),
 ("Arab traders and Venice controlled the route, and the price.", S, [M("venice_route")]),
 ("So Portugal decided to go around them.", S, [M("portugal_around")]),
 ("In 1498, Vasco da Gama reached Calicut.", "In fourteen ninety-eight, Vasco da Gama reached Calicut.", [I("gama", "push", w=0.4), M("calicut", w=0.6)]),
 ("After ten months at sea.", S, [V("4571674", 1)]),
 ("Asked why they had come, one of his men said: Christians and spices.", S, [I("carrack", "pull")]),
 ("Da Gama brought gifts for the Zamorin, the ruler of Calicut.", S, [I("gama_zamorin", "pan-right", fit=1.2)]),
 ("Cloth, hats, some sugar, some honey.", S, [I("calicut_town", "pan-left", fit=1.4)]),
 ("The Zamorin's officials laughed. These were gifts for a poor merchant, not a king.", S, [I("gama_zamorin", "pull", fit=1.0)]),
 ("But da Gama went home with spices worth far more than his whole voyage cost.", S, [V("36134682", 1)]),
 ("Six years earlier, another sailor had made a mistake.", S, [V("13661116", 1)]),
 ("And that mistake would change the Indian plate forever.", S, [V("5302853", 1)]),
 CH("III. Columbus Gets Lost"),
 ("In 1492, Christopher Columbus sailed west from Spain.", "In fourteen ninety-two, Christopher Columbus sailed west from Spain.", [I("columbus_portrait", "push", w=0.4), M("columbus", w=0.6)]),
 ("He was trying to reach the Indies, the lands of spice.", S, [I("columbus_ships", "pan-right", fit=1.2)]),
 ("He reached the Americas instead.", S, [I("columbus", "push")]),
 ("But he was sure he had found the edge of Asia.", S, [V("7009786", 1)]),
 ("He called the people there Indians.", S, [I("columbus", "pan-left", fit=1.3)]),
 ("And their fiery red pods? He called them pepper.", S, [V("3026388", 1)]),
 ("That is why we still say chilli pepper.", S, [I("chilli_bot", "push")]),
 ("It is not a pepper at all.", S, [V("10039774", 2, w=0.5), V("7791634", 3, w=0.5)]),
 ("The Americas had foods the rest of the world had never seen.", S, [M("americas")]),
 ("Chilli. Potato. Tomato. Maize. Peanut. And many more.", S,
  [V("34785413", 1, w=0.2), V("28190230", 1, w=0.2), V("7002247", 1, w=0.2), V("9377597", 1, w=0.2), V("36985387", 1, w=0.2)]),
 ("Historians call this swap the Columbian Exchange.", S, [I("potato_bot", "push", w=0.5), I("tomato_bot", "push", w=0.5)]),
 ("And Portuguese ships would carry much of it to India.", S, [I("carrack", "pan-left", fit=1.3)]),
 ("But how did a pod from the Americas take over Indian kitchens?", S, [V("5738512", 1)]),
 CH("IV. How Chilli Conquered India"),
 ("The Portuguese took Goa in 1510.", "The Portuguese took Goa in fifteen ten.", [M("goa")]),
 ("They would stay for over four hundred years.", S, [I("goa_church", "push")]),
 ("Within a few decades, several kinds of chilli were growing there.", S, [V("4175185", 1)]),
 ("From the coast, it spread inland.", S, [M("chilli_spread")]),
 ("Why did it win?", S, [V("34785413", 2)]),
 ("Pepper needs the hot, wet forests of places like the Western Ghats.", S, [V("10847025", 1)]),
 ("Chilli grows easily almost anywhere in India.", S, [V("19027385", 1, w=0.5), V("5658518", 1, w=0.5)]),
 ("So heat was no longer a luxury. Even the poor could have it.", S, [V("29875902", 1)]),
 ("Every region bred its own chilli.", S, [V("3026388", 3)]),
 ("Kashmiri mirch, for deep red colour.", S, [V("5564267", 1)]),
 ("Guntur, in Andhra, for heat.", S, [V("41344278", 1)]),
 ("Guntur is now home to one of Asia's biggest chilli markets.", S, [M("guntur")]),
 ("And Indians gave the newcomer a familiar name.", S, [V("37430554", 1)]),
 ("Mirch comes from marich, the old Sanskrit word for black pepper.", "Mirch comes from mareech, the old Sanskrit word for black pepper.", [V("7791634", 4)]),
 ("The newcomer took the old spice's name.", S, [V("10039774", 3)]),
 ("And black pepper became kali mirch. The black one.", "And black pepper became kaali mirch. The black one.", [V("4902129", 5)]),
 ("Pepper did not disappear.", S, [V("7332191", 3)]),
 ("But in most Indian kitchens, the fire now came from chilli.", S, [V("4252289", 1)]),
 ("And the chilli did not travel alone.", S, [V("36134682", 4)]),
 CH("V. The Other Immigrants"),
 ("Some of them you eat every day, and never suspected.", S, [V("40342179", 3)]),
 ("The cashew came with the Portuguese to Goa.", S, [V("8731105", 1, w=0.5), I("cashew_bot", "push", w=0.5)]),
 ("In time, Goans began making feni from the cashew fruit.", "In time, Goans began making fenny from the cashew fruit.", [I("cashew_bot", "pull")]),
 ("The pineapple reached the Mughal court.", S, [V("10039766", 1)]),
 ("Emperor Akbar's records mention it.", S, [I("akbar", "push")]),
 ("Maize came from the Americas too.", S, [V("38779428", 3)]),
 ("Today, Punjab's makki di roti is made from it.", S, [V("12514141", 1)]),
 ("And the bhutta you buy on a rainy evening.", S, [V("33154616", 1)]),
 ("The peanut, the groundnut, came from South America.", S, [V("36024377", 1)]),
 ("So did the sweet potato, the shakarkand.", S, [V("4061914", 1)]),
 ("Papaya and guava came from the Americas too.", S, [V("5364533", 1, w=0.5), V("40057546", 1, w=0.5)]),
 ("Today, the Allahabad guava is famous across India.", S, [V("34923915", 1)]),
 ("But the biggest newcomer of all was still coming.", S, [V("28190230", 4)]),
 ("The potato reached India in the 1600s.", "The potato reached India in the sixteen hundreds.", [I("potato_bot", "pull")]),
 ("But it stayed a rare crop.", S, [V("32490172", 4)]),
 ("Then the British pushed it. In Bengal, and in the hills.", S, [M("bengal_shimla", w=0.6), I("shimla_old", "push", w=0.4)]),
 ("Today, India grows more potatoes than any country except China.", S, [V("28190230", 8)]),
 ("The tomato took the longest.", S, [V("7002247", 3)]),
 ("An 1801 cookbook called it vilayati baingan. The foreign brinjal.",
  "An eighteen-oh-one cookbook called it vilaayati bainggan. The foreign brinjal.", [I("tomato_bot", "pull", w=0.5), V("3195973", 1, w=0.5)]),
 ("For years, it was grown mostly for Europeans.", S, [V("18280971", 1)]),
 ("It became a staple in Indian kitchens only in the twentieth century.", S, [V("11308027", 1)]),
 ("And the pav?", "And the pao?", [V("4230558", 4)]),
 ("The Portuguese wanted their bread in Goa.", S, [I("goa_market", "pan-right", fit=1.3)]),
 ("There was little yeast, so cooks used toddy, palm wine, to make the dough rise.", S, [V("11310887", 1, w=0.5), V("11800988", 1, w=0.5)]),
 ("The name comes from the Portuguese word pão. Bread.", "The name comes from the Portuguese word, pow. Bread.", [V("7405923", 1)]),
 ("Goan bakers later carried pav to Bombay.", "Goan bakers later carried pao to Bombay.", [M("goa_bombay")]),
 ("Where one day, the pav would meet the potato.", "Where one day, the pao would meet the potato.", [V("37284846", 1)]),
 CH("VI. Who Owns a Food?"),
 ("So is Indian food really Indian?", S, [V("8811079", 4)]),
 ("Look at what India did with these strangers.", S, [V("41342658", 1)]),
 ("India now grows the most dried chilli on earth.", S, [V("19027385", 3, w=0.5), V("25537958", 1, w=0.5)]),
 ("The Northeast's bhut jolokia was once named the world's hottest chilli.",
  "The Northeast's bhoot jolokia was once named the world's hottest chilli.", [M("northeast")]),
 ("The peanut, another American, made India one of the world's biggest groundnut growers.", S, [V("36985387", 1)]),
 ("The potato became samosa and aloo paratha.", "The potato became samosa and aaloo paratha.", [V("35821202", 1, w=0.5), V("35161733", 1, w=0.5)]),
 ("The tomato became the base of countless curries.", S, [V("5564267", 4)]),
 ("And outside Dadar station in Bombay, now Mumbai, a snack seller had an idea.",
  "And outside Daadar station in Bombay, now Mumbai, a snack seller had an idea.", [M("dadar", w=0.5), V("30231439", 1, w=0.5)]),
 ("Put a potato vada inside a pav.", "Put a potato vada inside a pao.", [V("41258676", 3)]),
 ("A cheap, quick meal for mill workers.", S, [I("mill_bombay", "push")]),
 ("The vada pav was born.", "The vada pao was born.", [V("34241546", 1)]),
 ("The snack seller was Ashok Vaidya, often credited as the first.", S, [V("37306597", 4)]),
 ("The year most often given is 1966.", "The year most often given is nineteen sixty-six.", [V("30230787", 1)]),
 ("Chilli, peanut, potato, tomato. None of them began here.", S,
  [V("4832009", 2, w=0.25), V("36024377", 3, w=0.25), V("32490172", 6, w=0.25), V("18280971", 3, w=0.25)]),
 ("But India gave every one of them a new life.", S, [V("36525804", 1)]),
 ("Food has always travelled.", S, [V("13661116", 4)]),
 ("Indian pepper flavoured Roman kitchens.", S, [I("rome", "push", fit=1.0)]),
 ("India taught the world to make sugar.", S, [V("7793218", 4)]),
 ("Indian turmeric and ginger are in kitchens everywhere today.", S, [V("40071520", 1)]),
 ("And the Americas gave India its fire.", S, [V("10039774", 5)]),
 ("It was never a one-way street.", S, [V("5302853", 4)]),
 ("But there is one more thing on your plate.", S, [V("8811060", 6)]),
 CH("VII. Back to Your Thali"),
 ("So look at your plate again.", S, [V("8811079", 7)]),
 ("Rice, dal, ginger and turmeric. Four and a half thousand years old.", S, [V("40319717", 1)]),
 ("Now pick up a vada pav.", "Now pick up a vada pao.", [V("37284846", 5)]),
 ("The potato came from the Americas.", S, [V("28190230", 12)]),
 ("The chilli came from the Americas.", S, [V("4832009", 6)]),
 ("The pav came with the Portuguese.", "The pao came with the Portuguese.", [V("39488722", 1)]),
 ("In India for just a few centuries. And still, nothing tastes more Indian.", S, [V("34241546", 5)]),
 ("And the kali mirch on the side?", "And the kaali mirch on the side?", [V("7791634", 6)]),
 ("That is the one the whole world came looking for.", S, [I("pepper_harvest", "push")]),
 ("Your thali has a passport.", S, [V("8811060", 8)]),
 ("And India stamped every page.", S, [V("8811079", 9)]),
]

GAP, LEAD, TAIL, CARD = 0.85, 0.5, 4.5, 3.4
TTS = os.environ.get("TTS", "eleven")
SPEED = os.environ.get("SPEED", "1.0" if TTS == "eleven" else "0.92")
MUSIC = os.environ.get("MUSIC", os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.11"))
B = os.path.join(HERE, "build", "doc"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
XF = int(0.45 * FPS)
HOOK = "NOT POSSIBLE IN 1500?"
END_CARD = "Which food on your plate surprised you most?\nTell us in the comments."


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

import thali_maps  # noqa: E402
thali_maps.set_size(W, H)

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
        yield thali_maps.MAPS[name](f / max(n - 1, 1))


FONT_B = "C:/Windows/Fonts/georgiab.ttf"; FONT = "C:/Windows/Fonts/georgia.ttf"


def card_frames(title, n, bg_src):
    bg = cv2.GaussianBlur(cv2.resize(bg_src, (W // 8, H // 8)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.25).astype(np.uint8)
    lines = title.split("\n")
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    big = len(lines) > 1
    f1 = ImageFont.truetype(FONT_B, 110 if big else 84); f2 = ImageFont.truetype(FONT, 52)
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
    else:
        vis = LINES[ent[1]][2]
        ws = np.array([v[5] for v in vis], float); ws /= ws.sum()
        cuts = list(np.round(np.cumsum(np.r_[0, ws]) * n_tot).astype(int))
        gens = [gen_visual(v, cuts[j + 1] - cuts[j]) for j, v in enumerate(vis)]
    f_local = 0
    for g in gens:
        for fr in g:
            fr = (fr.astype(np.float32) * vig).astype(np.uint8)
            if f_local < XF and k > 0:             # dissolve from the previous frame (not at the very start)
                a = ease((f_local + 1) / XF)
                fr = (fr.astype(np.float32) * a + prev.astype(np.float32) * (1 - a)).astype(np.uint8)
            p.stdin.write(fr.tobytes()); f_local += 1
            last = fr
    prev = last
    written = end_f
    print("seg", k + 1, "/", len(timeline), ent[0], n_tot, flush=True)
p.stdin.close(); p.wait()

# ---------- 4 audio mix
raw = os.path.join(B, "raw.mp4")
run([FFMPEG, "-y", "-loglevel", "error", "-i", raw_v, "-i", os.path.join(B, "narration.wav"),
     "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
     f"[2:a]loudnorm=I=-20,volume={MUSIC_VOL},afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3[m0];"
     "[1:a]asplit[v][sc];[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=400[m];"
     "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
     "-map", "0:v", "-map", "[a]", "-vf", f"fade=t=out:st={total - 1.0:.2f}:d=1.0",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])

# ---------- 5 captions (bottom) + opening hook text + end-card text
ass = os.path.join(B, "caps.ass")
words = wc.align(timing, wc.recognise(os.path.join(B, "narration.wav")))
json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
wc.build_ass(words, ass, W, H, y=975, size=58)
big_style = ("Style: Big,Segoe UI Black,110,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,7,4,5,40,40,0,1\n"
             "Style: End,Georgia,64,&H00DCE6F0,&H00DCE6F0,&H00101010,&H96000000,1,0,0,0,100,100,0,0,1,4,2,5,80,80,0,1\n")
txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
hook_end = segs[2]["start"]
txt += (f"Dialogue: 1,{wc.t_ass(0)},{wc.t_ass(hook_end)},Big,,0,0,0,,"
        r"{\an5\pos(960,170)\fscx110\fscy110\t(0,160,\fscx100\fscy100)\fad(0,150)}" + HOOK + "\n")
end_s = segs[-1]["end"] + 0.3
txt += (f"Dialogue: 1,{wc.t_ass(end_s)},{wc.t_ass(total - 0.2)},End,,0,0,0,,"
        r"{\an5\pos(960,470)\fad(400,300)}" + END_CARD.replace("\n", r"\N") + "\n")
open(ass, "w", encoding="utf-8").write(txt)
final = os.path.join(OUT, "THALI_PASSPORT_Documentary.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total / 60:.2f} min")
