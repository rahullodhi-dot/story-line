"""WHAT THE MUGHAL EMPERORS REALLY ATE. 16:9 documentary (~9 min).

Same builder as doc_thali: Ruhaan voice at speed 1.0, 0.45 s dissolves, chapter cards, calm music.
Script locked 2026-12-08 (DOC_SCRIPT.md). Assets: ../mughal_assets/{stock,hist}; maps: paper_maps.py.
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
A = os.path.join(HERE, "..", "mughal_assets")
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
 ("The butter chicken on your plate? No Mughal emperor ever tasted it.", S, [V("40319717", 0.5)]),
 ("Or this tandoori chicken, made famous in Delhi after 1947.", "Or this tandoori chicken, made famous in Delhi after nineteen forty-seven.",
  [V("30044486", 1, w=0.5), V("30044484", 1, w=0.5)]),
 ("Yet many menus call them Mughlai.", S, [V("6103527", 1)]),
 ("So what did the Mughals really eat?", S, [I("baburnama_page", "push")]),
 ("An emperor who cried over a melon.", S, [V("36483610", 1)]),
 ("An emperor who drank Ganga water, wherever he travelled.", S, [V("30103187", 1)]),
 ("And a poisoned dinner, in the empire's very first year.", S, [V("34807184", 1)]),
 ("Their own memoirs, letters and court records tell us. And our story starts with a complaint.", S,
  [V("11384843", 1, w=0.5), I("mughal_letter", "push", w=0.5)]),
 CH("THE MUGHAL TABLE\nWhat the emperors really ate"),
 CH("I. The Homesick King"),
 ("The man who founded the Mughal empire was not impressed by the food of Hindustan.", S, [I("babur_portrait", "push")]),
 ("His name was Babur. In 1526, he won the battle of Panipat.", "His name was Baabur. In fifteen twenty-six, he won the battle of Paanipat.",
  [M("ferghana_panipat")]),
 ("In his diary, he made a list of what Hindustan, as he called India, did not have.", S, [I("baburnama_page", "pan-right", fit=1.2)]),
 ("No grapes. No musk-melons. No ice. No cold water.", S,
  [V("5449159", 1, w=0.25), V("36483610", 3, w=0.25), V("7441256", 1, w=0.25), V("7593544", 1, w=0.25)]),
 ("No good bread in the bazaars.", S, [V("5962127", 1)]),
 ("But one fruit won him over.", S, [V("31775966", 0.5)]),
 ("The mango. \"The best fruit of Hindustan,\" he wrote.", S, [V("7788772", 1, w=0.5), I("mango_bot", "push", w=0.5)]),
 ("Babur was curious. He had never seen Indian dishes.", "Baabur was curious. He had never seen Indian dishes.", [V("29544740", 1)]),
 ("So he called the cooks of the defeated Sultan, Ibrahim Lodi.", "So he called the cooks of the defeated Sultan, Ibraaheem Lodi.",
  [I("panipat", "pan-right", fit=1.3)]),
 ("Fifty or sixty came. He kept four.", S, [V("34804077", 1)]),
 ("That curiosity almost killed him.", S, [V("34807184", 3)]),
 CH("II. The Poisoned Bread"),
 ("December 1526. Friday evening, in Agra.", "December, fifteen twenty-six. Friday evening, in Aagra.", [M("agra")]),
 ("Ibrahim Lodi's mother made a plan.", "Ibraaheem Lodi's mother made a plan.", [I("babur_feast", "push")]),
 ("She sent a small packet of poison to a food taster named Ahmad.", S, [V("5332652", 1)]),
 ("He passed it to the Indian cooks, with a promise of land.", S, [I("babur_feast", "pan-left", fit=1.3)]),
 ("But it could not go into the cooking pot.", S, [V("34804077", 4)]),
 ("Babur's rule was strict: Indian cooks had to taste from every pot.", "Baabur's rule was strict: Indian cooks had to taste from every pot.",
  [V("37331734", 1)]),
 ("So the poison was sprinkled on thin slices of bread.", S, [V("38483157", 1)]),
 ("And covered with buttered fritters.", S, [V("40993311", 1, w=0.5), V("29544740", 4, w=0.5)]),
 ("Babur ate hare, a lot of fried carrot, and a few bites of that dish.", "Baabur ate hare, a lot of fried carrot, and a few bites of that dish.",
  [V("5793723", 1)]),
 ("Then he felt sick. And he vomited, again and again.", S, [I("babur_portrait", "pull")]),
 ("He grew suspicious.", S, [V("34807184", 6)]),
 ("He ordered some of the vomit fed to a dog.", S, [V("30797059", 1)]),
 ("The dog's belly swelled. It lay still until noon.", S, [V("29085785", 1)]),
 ("Then it got up. It lived. And so did Babur.", "Then it got up. It lived. And so did Baabur.", [V("30797059", 6)]),
 ("He wrote home: \"I know today the worth of life.\"", S, [V("7344846", 1)]),
 ("The cook and the taster paid with their lives.", S, [V("34807184", 9)]),
 ("But Babur's heart was still somewhere else.", "But Baabur's heart was still somewhere else.", [I("babur_garden", "push")]),
 CH("III. Tears for a Melon"),
 ("In a letter home, Babur asked a question.", "In a letter home, Baabur asked a question.", [V("41008481", 1)]),
 ("How can anyone forget the melons and grapes of home?", S, [M("home")]),
 ("Then he confessed.", S, [V("7344846", 5)]),
 ("A melon was brought to him.", S, [I("melon_bot", "push")]),
 ("He cut it. He ate it. And he wrote: \"I was all tears.\"", S, [V("36483610", 5)]),
 ("The founder of an empire, crying over a melon.", S, [I("babur_portrait", "push")]),
 ("Later, a melon grower from Balkh raised melons for him in Agra.", "Later, a melon grower from Balkh raised melons for him in Aagra.",
  [I("melon_bot", "pan-right", fit=1.2)]),
 ("Grapevines grew in his garden.", S, [V("31463341", 1, w=0.5), V("5449159", 4, w=0.5)]),
 ("At last, he wrote, he felt content.", S, [I("babur_garden", "pan-left", fit=1.3)]),
 ("Babur died in 1530.", "Baabur died in fifteen thirty.", [V("34807184", 12)]),
 ("His grandson would run a kitchen like a machine.", S, [I("akbar_portrait", "push")]),
 CH("IV. Akbar's Kitchen"),
 ("In Akbar's kitchen, every dish was tasted by three men, then sealed shut.", S, [I("mughal_kitchen", "pan-right", fit=1.2)]),
 ("Nothing was left to chance.", S, [V("5332652", 3)]),
 ("We know because his court historian, Abul Fazl, recorded the empire in a book, the Ain-i-Akbari.",
  "We know because his court historian, Abul Fazl, recorded the empire in a book, the Aa-een-e-Akbari.", [I("ain_akbari", "push")]),
 ("Even the kitchen.", S, [I("mughal_kitchen", "push")]),
 ("Akbar ate just once in twenty-four hours, he wrote.", S, [I("akbar_portrait", "pull")]),
 ("And he stopped before he was full.", S, [V("30044762", 1)]),
 ("But when Akbar asked for food, a hundred dishes could be ready within an hour.", S, [I("mughal_feast", "pan-right", fit=1.3)]),
 ("And the water?", S, [V("4121983", 1)]),
 ("Akbar called water the water of immortality.", S, [V("40354337", 1)]),
 ("And at home and on his travels, he drank Ganga water.", S, [V("30103187", 4)]),
 ("It came in sealed jars, all the way from the Ganga.", S, [M("ganga")]),
 ("But how do you get cold water in an Indian summer?", S, [V("8063927", 1)]),
 ("Akbar's servants chilled it with a salt called saltpetre.", S, [V("7793218", 1)]),
 ("And from the mid-1580s, there was ice.", "And from the mid fifteen-eighties, there was ice.", [V("7593544", 1)]),
 ("Carried down from the mountains north of Lahore, by land and by river.", S, [M("ice")]),
 ("Babur had complained there was no ice in Hindustan.", "Baabur had complained there was no ice in Hindustan.", [V("38450146", 1)]),
 ("His grandson had it brought to his table.", S, [V("7441256", 4)]),
 CH("V. What Was on Akbar's Plate?"),
 ("The Ain-i-Akbari even lists recipes.", "The Aa-een-e-Akbari even lists recipes.", [I("ain_akbari", "pan-right", fit=1.3)]),
 ("The first list is dishes without meat. They called it sufiyana.", "The first list is dishes without meat. They called it soofiyaana.",
  [V("39498954", 3)]),
 ("Khichdi. Halwa. Saag. Sweet saffron rice.", S,
  [V("30044762", 1, w=0.25), V("31847861", 1, w=0.25), V("39498954", 1, w=0.25), V("36886083", 1, w=0.25)]),
 ("Khichdi, a dish of the common people, on the emperor's list.", S, [V("30044764", 0.3)]),
 ("The meat lists have kebab, dopiyaza, haleem and pulao.", "The meat lists have kebab, do-piyaaza, haleem and pulao.",
  [V("35594347", 1, w=0.34), V("35028634", 1, w=0.33), V("30044490", 1, w=0.33)]),
 ("And one more. \"Qutab,\" the book says, \"which the people of Hindustan call sanbusah.\"",
  "And one more. Kutub, the book says, which the people of Hindustan call sanbusa.", [I("ain_akbari", "push")]),
 ("The samosa.", S, [V("35821202", 1)]),
 ("Now look at the spices in those recipes.", S, [V("40071520", 1)]),
 ("Pepper. Ginger. Cloves. Saffron. Cardamom.", S,
  [V("7791634", 1, w=0.25), V("7615432", 1, w=0.25), V("12731581", 1, w=0.25), V("28283519", 1, w=0.25)]),
 ("But not one recipe names chilli.", S, [V("32736557", 1)]),
 ("Chilli came from the Americas.", S, [V("40071520", 6)]),
 ("Most of the heat came from pepper and ginger.", S, [V("7791634", 6)]),
 ("That red butter chicken gravy? Its chilli is nowhere in Akbar's recipes. Hold on to that.", S, [V("5564267", 1)]),
 ("Akbar also often skipped meat.", S, [V("7456471", 1)]),
 ("His son wrote that Akbar ate meat only three months a year.", S, [I("jahangir_portrait", "push")]),
 ("One of Akbar's sayings was recorded.", S, [I("akbarnama", "pan-right", fit=1.2)]),
 ("\"It is not right that a man should make his stomach the grave of animals.\"", S, [I("akbar_portrait", "push")]),
 ("His son, though, had other plans for his stomach.", S, [I("jahangir_portrait", "pull")]),
 CH("VI. Jahangir, the Food Explorer"),
 ("Jahangir wrote his own memoirs. And they are full of food.", "Jahaangeer wrote his own memoirs. And they are full of food.",
  [I("jahangir_portrait", "push")]),
 ("\"Of all fruits,\" he wrote, \"I am very fond of mangoes.\"", S, [V("4968857", 1)]),
 ("One noble stretched the mango season by two months for him.", S, [V("31775966", 2)]),
 ("He ate only fish with scales.", S, [I("rohu", "push")]),
 ("He believed fish without scales ate dead animals.", S, [I("rohu", "pan-right", fit=1.2)]),
 ("And he called the rohu the best fish in Hindustan.", S, [I("rohu", "pull")]),
 ("Then, one day, a noble came back from Portuguese Goa.", S, [M("goa_agra")]),
 ("He had bought rare things there, whatever the price.", S, [V("28283519", 6)]),
 ("Among them, a bird Jahangir had never seen.", "Among them, a bird Jahaangeer had never seen.", [V("34861595", 1)]),
 ("It danced like a peacock. Its head changed colour like a chameleon.", S, [V("6738510", 1, w=0.5), V("7009754", 1, w=0.5)]),
 ("Jahangir was amazed. He ordered his painters to draw it.", "Jahaangeer was amazed. He ordered his painters to draw it.",
  [I("turkey_mansur", "push")]),
 ("The bird was a turkey. Another traveller from the Americas.", S, [V("10322912", 1)]),
 ("And in Gujarat, the emperor tried a local Gujarati dish.", S, [M("gujarat")]),
 ("Bajra and peas, cooked together. A khichdi.", "Baajra and peas, cooked together. A khichdi.",
  [V("7000020", 1, w=0.5), V("5453007", 1, w=0.5)]),
 ("\"It suited me well,\" he wrote.", S, [I("jahangir_portrait", "push")]),
 ("He ordered it to be served on his meatless days.", S, [V("28374599", 1)]),
 ("An emperor, asking for bajra khichdi.", "An emperor, asking for baajra khichdi.", [V("30044764", 0.3)]),
 ("He would not be the last emperor to love khichdi.", S, [I("shah_jahan", "push")]),
 CH("VII. Fathers, Sons and Mangoes"),
 ("Jahangir's son, Shah Jahan, built the Taj Mahal.", "Jahaangeer's son, Shah Jahaan, built the Taj Mahal.",
  [I("shah_jahan", "push", w=0.4), I("taj_old", "pan-right", w=0.6, fit=1.2)]),
 ("A French traveller, Bernier, heard that khichdi was one of his favourite dishes.",
  "A French traveller, Bern-yay, heard that khichdi was one of his favourite dishes.", [I("bernier", "push")]),
 ("His son Aurangzeb took the throne after him.", S, [I("aurangzeb_old", "push")]),
 ("In old age, Aurangzeb wrote many letters to his own son, a prince. Some are about food.", S,
  [I("azam_shah", "push", w=0.5), V("41008481", 4, w=0.5)]),
 ("\"I remember the savour of your khichadi and biryani during the winter.\"",
  "I remember the savour of your khichdi and biryani during the winter.", [V("36886083", 2, w=0.5), V("30044490", 2, w=0.5)]),
 ("He wanted his son's biryani cook, a man named Saliman.", "He wanted his son's biryani cook, a man named Saleeman.", [V("34804077", 6)]),
 ("The son would not give him up.", S, [I("azam_shah", "pull")]),
 ("So the old emperor asked: find me one of his pupils.", S, [I("aurangzeb_old", "pan-right", fit=1.2)]),
 ("Another time, his son sent him mangoes, and asked him to name them.", S, [V("7788772", 4)]),
 ("The emperor chose two Sanskrit names.", S, [V("7344846", 8)]),
 ("Sudha-ras. Nectar juice.", "Soodha-ras. Nectar juice.", [V("4968857", 5)]),
 ("And Rasna-vilas. A delight for the tongue.", "And Rasnaa-vilaas. A delight for the tongue.", [I("mango_bot", "push")]),
 ("From Babur to Aurangzeb, mangoes keep coming back. And from Akbar on, so does khichdi.",
  "From Baabur to Aurangzeb, mangoes keep coming back. And from Akbar on, so does khichdi.", [V("31775966", 3, w=0.5), V("30044762", 3, w=0.5)]),
 CH("VIII. So Where Did \"Mughlai\" Come From?"),
 ("In 1857, the last Mughal emperor lost his throne.", "In eighteen fifty-seven, the last Mughal emperor lost his throne.",
  [I("zafar", "push", w=0.4), M("delhi", w=0.6)]),
 ("The court's cooks, the khansamas, needed new masters.", "The court's cooks, the khaansaamaas, needed new masters.", [I("red_fort_old", "pan-right", fit=1.2)]),
 ("Many found them in Rampur. Others sought work at other princely courts.", "Many found them in Raampur. Others sought work at other princely courts.",
  [M("rampur")]),
 ("The royal food lived on in their kitchens.", S, [I("mughal_feast", "pan-left", fit=1.3)]),
 ("Then came 1947.", "Then came nineteen forty-seven.", [I("delhi_gate", "push")]),
 ("Refugees from Peshawar opened a small restaurant in Delhi's Daryaganj.", "Refugees from Peshaawar opened a small restaurant in Delhi's Dariyaganj.",
  [M("peshawar_delhi")]),
 ("Its name was Moti Mahal.", S, [V("40710975", 1)]),
 ("It made tandoori chicken famous.", S, [V("34418812", 1, w=0.5), V("30044486", 3, w=0.5)]),
 ("Butter chicken came from the same story. In 2024, two families took the fight over who made it first to court.",
  "Butter chicken came from the same story. In twenty twenty-four, two families took the fight over who made it first to court.",
  [V("40342180", 1)]),
 ("One family says Peshawar, before Partition. The other says Delhi, after 1947.",
  "One family says Peshaawar, before Partition. The other says Delhi, after nineteen forty-seven.", [V("30044756", 1)]),
 ("Either way, it was born decades after the last Mughal emperor lost his throne.", S, [I("zafar", "pull")]),
 ("And that red gravy? Remember, chilli is nowhere in Akbar's recipes.", S, [V("5564267", 6)]),
 ("Many restaurants sold these new dishes under an old royal name. Mughlai.", S, [V("6103527", 6)]),
 ("No Mughal emperor could ever have tasted it.", S, [V("40319717", 3)]),
 CH("IX. Back to the Menu"),
 ("So next time a menu says Mughlai, think of the real Mughal table.", S, [I("mughal_feast", "push")]),
 ("Recipes heated with pepper and ginger. Samosa, kebab and khichdi.", S,
  [V("7791634", 9, w=0.25), V("35821317", 1, w=0.25), V("35594347", 4, w=0.25), V("30044762", 5, w=0.25)]),
 ("Babur came to India and cried for his melons.", "Baabur came to India and cried for his melons.", [I("babur_portrait", "push")]),
 ("His great-great-great-grandson named mangoes in Sanskrit.", S, [I("aurangzeb_old", "push")]),
 ("In the kitchen, India won them over.", S, [V("34804077", 2)]),
 ("Mughlai on the menu. India on the plate.", S, [V("40319717", 0.5)]),
]

GAP, LEAD, TAIL, CARD = 0.85, 0.5, 4.5, 3.4
TTS = os.environ.get("TTS", "eleven")
SPEED = os.environ.get("SPEED", "1.0" if TTS == "eleven" else "0.92")
MUSIC = os.environ.get("MUSIC", os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"))
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.11"))
B = os.path.join(HERE, "build", "doc"); os.makedirs(B, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
XF = int(0.45 * FPS)
HOOK = "NO MUGHAL EMPEROR ATE THIS"
END_CARD = "Which Mughal emperor's plate would you choose?\nTell us in the comments."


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

import paper_maps  # noqa: E402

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
        yield paper_maps.MAPS[name](f / max(n - 1, 1))


FONT_B = "C:/Windows/Fonts/georgiab.ttf"; FONT = "C:/Windows/Fonts/georgia.ttf"


def card_frames(title, n, bg_src):
    bg = cv2.GaussianBlur(cv2.resize(bg_src, (W // 8, H // 8)), (0, 0), 6)
    bg = (cv2.resize(bg, (W, H)).astype(np.float32) * 0.25).astype(np.uint8)
    lines = title.split("\n")
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    big = len(lines) > 1
    sz = 110 if big else 84
    while ImageFont.truetype(FONT_B, sz).getlength(lines[0]) > W * 0.86:   # shrink long titles to fit
        sz -= 4
    f1 = ImageFont.truetype(FONT_B, sz); f2 = ImageFont.truetype(FONT, 52)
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
hook_end = segs[1]["end"]
txt += (f"Dialogue: 1,{wc.t_ass(0)},{wc.t_ass(hook_end)},Big,,0,0,0,,"
        r"{\an5\pos(960,170)\fscx110\fscy110\t(0,160,\fscx100\fscy100)\fad(0,150)}" + HOOK + "\n")
end_s = segs[-1]["end"] + 0.3
txt += (f"Dialogue: 1,{wc.t_ass(end_s)},{wc.t_ass(total - 0.2)},End,,0,0,0,,"
        r"{\an5\pos(960,470)\fad(400,300)}" + END_CARD.replace("\n", r"\N") + "\n")
open(ass, "w", encoding="utf-8").write(txt)
final = os.path.join(OUT, "MUGHAL_FOOD_Documentary.mp4")
wc.burn(raw, ass, final)
print("DONE", final, f"{total / 60:.2f} min")
