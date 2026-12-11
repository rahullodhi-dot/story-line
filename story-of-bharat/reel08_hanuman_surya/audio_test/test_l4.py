"""Pronunciation test for line 4 + full-length estimate. Run with .venv-kokoro python."""
import os, json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "..", "..", "kokoro-models")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
V, L, S = "bm_george", "en-gb", 0.95
text = {
 "A_plain": "Yug sahastra jojan par bhanu.",
 "B_respell": "Joog, sa-haas-tra, jo-jun, par bhaa-noo.",
 "C_slow": "Yoog... sahastra... yojan... par bhaanu.",
 "D_mix": "Jug sahas-tra jojan, par bhaa-nu.",
}
phon = {"E_ipa": "ʤˈʊɡ səhˈʌstɹə ʤˈOʤən pˈɑɹ bˈɑnu."}
for n, t in text.items():
    a, sr = k.create(t, voice=V, speed=S, lang=L); sf.write(os.path.join(HERE, n + ".wav"), a, sr); print(n, round(len(a)/sr, 2))
for n, p in phon.items():
    try:
        a, sr = k.create(p, voice=V, speed=S, lang=L, is_phonemes=True); sf.write(os.path.join(HERE, n + ".wav"), a, sr); print(n, round(len(a)/sr, 2))
    except Exception as e: print(n, "ERR", e)
print("G2P A:", k.tokenizer.phonemize("Yug sahastra jojan par bhanu.", L))
