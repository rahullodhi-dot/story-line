"""Reel 11 - Thali ka sach (potato, tomato and chilli are not Indian). Script locked 2026-12-05.

    python build_reel.py            (AUDIO_ONLY=1 for the voice + timing only)
Assets are shared with Reel 12 and the documentary: ../thali_assets/{stock,hist}.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "..", "thali_assets")
sys.path.insert(0, os.path.join(HERE, "..", "engine")); sys.path.insert(0, A)
import reelkit as rk  # noqa: E402
from reelkit import V, I, M, C  # noqa: E402

RED = r"{\c&H002A2AE6&}"
GOLD = r"{\c&H0050C8F6&}"
S = None
LINES = [
 ("The potato, tomato and chilli on your plate? Not Indian.", S,
  r"ALOO, TAMATAR,\N" + RED + r"{\fs150}LAL MIRCH\N" + GOLD + "NOT INDIAN",
  [V("34877658", 0.0, 0.5)], 104),
 ("India grows the most dried chilli on earth. Yet chilli isn't Indian.", S, r"#1 DRIED CHILLI\NGROWER: INDIA",
  [V("39166783", 0.5, 0.5, w=0.45), M("india_chilli", w=0.55)]),
 ("So how did they reach your plate?", S, "",
  [V("10200311", 0.5, 0.5)]),
 ("All three came from the Americas.", S, "",
  [M("americas")]),
 ("We called tomato vilayati baingan, the foreign brinjal.", "We called tomato, vilaayati bainggan. The foreign brinjal.",
  r"VILAYATI BAINGAN\N" + GOLD + "{\fs80}= FOREIGN BRINJAL",
  [V("7889571", 0.5, 0.5, w=0.5), V("6286096", 1.0, 0.5, w=0.5)], 104),
 ("Then British rule spread potato farming across India.", S, "BRITISH RULE",
  [V("10041360", 0.5, 0.5, w=0.55), V("39564558", 0.5, 0.5, w=0.45)]),
 ("Chilli came after 1498, when Portuguese ships reached Kerala.", "Chilli came after fourteen ninety-eight, when Portuguese ships reached Kerala.", "",
  [V("36575613", 1.0, 0.5, w=0.4), M("calicut", w=0.6)]),
 ("Within decades, chilli was growing in Portuguese Goa.", S, "",
  [M("goa", w=0.5), V("5658518", 1.0, 0.5, w=0.5)]),
 ("Before that, India's heat came mostly from pepper.", S, "BLACK PEPPER",
  [V("28903081", 0.5, 0.5, w=0.5), V("7116709", 0.5, 0.5, w=0.5)]),
 ("Even \"mirch\" comes from marich, meaning black pepper.", "Even mirch comes from mareech, meaning black pepper.",
  r"MIRCH \u2190 MARICH\N" + GOLD + r"{\fs70}(BLACK PEPPER)",
  [V("32111195", 0.3, 0.5, w=0.5), V("34364037", 0.5, 0.5, w=0.5)], 120),
 ("Why did chilli win?", S, "WHY?",
  [V("39668996", 0.5, 0.5)]),
 ("Pepper was so precious, it's still called black gold.", S, "BLACK GOLD",
  [I("pepper_harvest", "push", fit=1.0)]),
 ("But chilli grew easily across India.", S, "",
  [V("19027385", 1.0, 0.5, w=0.5), V("25537958", 0.5, 0.5, w=0.5)]),
 ("So even the poor could afford the heat.", S, "",
  [V("37391564", 0.5, 0.5, w=0.4), V("34394457", 0.5, 0.5, w=0.6)]),
 ("The hottest thing on your plate? An immigrant.", S, RED + r"PASSPORT:\NAMERICAS",
  [V("34877658", 0.0, 0.5)]),
]
LINES = [tuple(x.replace(r"\u2190", "\u2190") if isinstance(x, str) else x for x in l) for l in LINES]

if __name__ == "__main__":
    MAPS = {} if os.environ.get("AUDIO_ONLY") else __import__("thali_maps").MAPS
    rk.build(HERE, LINES, MAPS, "REEL11_Thali.mp4", os.path.join(A, "stock"), os.path.join(A, "hist"))
