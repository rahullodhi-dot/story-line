import os, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "..", "..", "kokoro-models")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
print([x for x in k.get_voices() if x.startswith("h")])
t = "जुग सहस्र जोजन पर भानु।"
print("hi G2P:", k.tokenizer.phonemize(t, "hi"))
for vname, n in [("hm_omega", "7"), ("bm_george", "8")]:
    a, sr = k.create(t, voice=vname, speed=1.0, lang="hi"); sf.write(os.path.join(HERE, f"bhanu_{n}.wav"), a, sr); print(n, vname, round(len(a)/sr, 2))
