import os, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "..", "..", "kokoro-models")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
for t in ["Yug sahastra jojan par bhanu.", "Joog, sa-haas-tra, jo-jun, par bhaa-noo.", "Jug sahas-tra jojan, par bhaa-nu.", "Hanuman Chalisa", "sahastra yojan hanu"]:
    print(repr(t), "->", k.tokenizer.phonemize(t, "en-gb"))
lines = ["Hanuman Chalisa: India's most-watched YouTube video. Nearly six billion views.",
"Did you know one of its verses seems to know how far the Sun is?",
"Want to know why? Verse eighteen:",
"Joog, sa-haas-tra, jo-jun, par bhaa-noo.",
"Baby Hanuman leapt that far to eat the Sun, thinking it was a sweet fruit.",
"Indra struck his jaw, his hanu. That's how he became Hanuman.",
"Now the math. Yug: twelve thousand. Sahastra: one thousand. Yojan: eight miles.",
"That's ninety-six million miles. NASA says about ninety-three million.",
"Tulsidas died in sixteen twenty-three. Europe measured this only in sixteen seventy-two.",
"But here's the catch.",
"A yug can also mean four lakh thirty-two thousand years.",
"And a yojan's length differs between texts. Change them, and the answer collapses.",
"Ancient knowledge, or a beautiful coincidence? You decide."]
for sp in (0.95, 1.08):
    tot = 0
    for l in lines:
        a, sr = k.create(l, voice="bm_george", speed=sp, lang="en-gb"); tot += len(a)/sr
    print("speed", sp, "voice total", round(tot, 1), "s; with 0.25s gaps", round(tot + 0.25*len(lines), 1))
