"""Kokoro narration: python tts.py <lines.json> <outdir> [voice] [lang] [speed]
lines.json = list of strings. Writes lineNN.wav + durations.json"""
import json, os, sys
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = os.path.join(ROOT, "kokoro-models")
lines = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "bm_george"
lang = sys.argv[4] if len(sys.argv) > 4 else "en-gb"
speed = float(sys.argv[5]) if len(sys.argv) > 5 else 0.95
os.makedirs(out, exist_ok=True)
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
durs = []
for i, line in enumerate(lines):
    audio, sr = k.create(line, voice=voice, speed=speed, lang=lang)
    sf.write(os.path.join(out, f"line{i:02d}.wav"), audio, sr)
    durs.append(round(len(audio) / sr, 3))
    print(i, durs[-1])
json.dump(durs, open(os.path.join(out, "durations.json"), "w"))
