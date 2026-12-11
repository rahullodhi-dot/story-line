import os, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "..", "..", "kokoro-models")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
v = k.tokenizer.vocab if hasattr(k.tokenizer, "vocab") else {}
print("aspiration mark in vocab:", "ʰ" in v, "ʱ" in v, "ɦ" in v)
pre = "dʒˈʊɡ səhˈʌstɹə dʒˈəʊdʒən pˈɑː "
V = {"1": "bʰˈɑːnuː", "2": "bhˈɑːnuː", "3": "bɦˈɑːnuː", "4": "bəhˈɑːnuː", "5": "bˈɑːnˌuː", "6": "bˈɑːnʊ"}
for n, b in V.items():
    if any(c not in v for c in b) and v: print(n, "skip: char not in vocab"); continue
    a, sr = k.create(pre + b + ".", voice="bm_george", speed=1.08, lang="en-gb", is_phonemes=True)
    sf.write(os.path.join(HERE, f"bhanu_{n}.wav"), a, sr); print(n, b, round(len(a)/sr, 2))
