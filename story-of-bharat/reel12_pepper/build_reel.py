"""Reel 12 - kali mirch: Europe sailed around Africa for it. Script locked 2026-12-05.

    python build_reel.py            (AUDIO_ONLY=1 for the voice + timing only)
Assets are shared with Reel 11 and the documentary: ../thali_assets/{stock,hist}.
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
 ("The kali mirch in your kitchen? Europe sailed around Africa for it.",
  "The kaali mirch in your kitchen? Europe sailed around Africa, for it.", r"EUROPE SAILED\NFOR THIS",
  [V("32111195", 0.0, 0.5)]),
 ("Why risk months at sea for a tiny black seed?", S, "WHY?",
  [V("19842311", 0.5, 0.5, w=0.5), V("18509264", 0.5, 0.5, w=0.5)]),
 ("Pepper is native to India's Western Ghats.", S, "",
  [M("ghats", w=0.6), V("7116709", 0.5, 0.5, w=0.4)]),
 ("Before chilli, it was India's heat, and the world wanted it.", S, "",
  [V("28903081", 0.5, 0.5, w=0.4), M("world_pepper", w=0.6)]),
 ("Peppercorns were even found in Pharaoh Ramesses the Second's mummy.", S, "RAMESSES II",
  [I("ramesses_mummy", "push")]),
 ("Rome once paid thousands of pounds of it as ransom.", S, r"RANSOM: PEPPER\N" + GOLD + r"{\fs90}408 CE",
  [I("rome", "pan-right", fit=1.6)], 130),
 ("But Arab and Venetian traders controlled the route, and the price.", S, "",
  [M("venice_route")]),
 ("So Portugal looked for a way around them.", S, "",
  [M("portugal_around")]),
 ("In 1498, Vasco da Gama reached Calicut.", "In fourteen ninety-eight, Vasco da Gama reached Calicut.", "1498",
  [V("36575613", 1.0, 0.5, w=0.4), M("calicut", w=0.6)]),
 ("Asked why, one of his men said: \"Christians and spices.\"", S, "“CHRISTIANS" + r"\N" + "AND SPICES”",
  [C("gama", "push")], 120),
 ("Not to hide rotten meat, that's a myth.", S, RED + "MYTH",
  [V("36024375", 0.5, 0.5)]),
 ("It was flavour, medicine and status.", S, r"FLAVOUR\NMEDICINE\NSTATUS",
  [C("feast", "push")], 120),
 ("All that, for the kali mirch in your kitchen.", "All that, for the kaali mirch in your kitchen.", "",
  [V("32111195", 0.0, 0.5)]),
]

if __name__ == "__main__":
    MAPS = {} if os.environ.get("AUDIO_ONLY") else __import__("thali_maps").MAPS
    rk.build(HERE, LINES, MAPS, "REEL12_KaliMirch.mp4", os.path.join(A, "stock"), os.path.join(A, "hist"))
