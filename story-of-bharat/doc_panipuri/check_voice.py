"""Checks the voice take: pace per line and silent edges, and joins a preview (trimmed edges, 0.35 s gaps)."""
import json, os
import numpy as np, soundfile as sf
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build', 'doc')
d = json.load(open(f'{B}/durations.json')); L = json.load(open(f'{B}/lines_display.json', encoding='utf-8'))
print(len(d), 'lines', round(sum(d) / 60, 2), 'min raw'); out = []; net = 0
for i, t in enumerate(L):
    a, sr = sf.read(f'{B}/line{i:02d}.wav', dtype='float32')
    loud = np.where(np.abs(a) > 0.012)[0]
    a = a[max(0, loud[0] - 1200): loud[-1] + 2400]; s = len(a) / sr; net += s
    r = len(t.split()) / s
    if r < 1.6 or r > 4 or s > 9.5: print(i, round(s, 1), 's', round(r, 1), 'w/s', t)
    out += [a, np.zeros(int(sr * (2.0 if i == 71 else 0.35)), 'float32')]
x = np.concatenate(out); sf.write(f'{B}/voice_preview.wav', x, sr)
print('trimmed speech', round(net / 60, 2), 'min; with gaps', round(len(x) / sr / 60, 2), 'min')
