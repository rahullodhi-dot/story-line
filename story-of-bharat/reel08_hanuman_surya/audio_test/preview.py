"""Full narration preview with phoneme fixes for Hindi words. Run with .venv-kokoro python."""
import os, sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "..", "..", "kokoro-models")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 1.08
FIX = {  # wrong G2P output -> corrected phonemes
    "hˈanjuːmən": "hˈʌnʊmˌɑːn", "sˈaheɪstɹə": "səhˈʌstɹə", "jˈʌɡ": "jˈʊɡ",
    "tˈʌlsɪdəz": "tˈʊlsiːdˌɑːs", "tʃˈalɪsə": "tʃˈɑːliːsɑː", "jˈɒdʒən": "jˈəʊdʒən",
}
L4 = "dʒˈʊɡ səhˈʌstɹə dʒˈəʊdʒən pˈɑː bʰˈɑːnuː."
lines = ["Hanuman Chalisa: India's most-watched YouTube video. Nearly six billion views.",
"Did you know one of its verses seems to know how far the Sun is?",
"Want to know why? Verse eighteen:",
None,
"Baby Hanuman leapt that far to eat the Sun, thinking it was a sweet fruit.",
"Indra struck his jaw, his hanu. That's how he became Hanuman.",
"Now the math. Yug: twelve thousand. Sahastra: one thousand. Yojan: eight miles.",
"That's ninety-six million miles. NASA says about ninety-three million.",
"Tulsidas died in sixteen twenty-three. Europe measured it only in sixteen seventy-two.",
"But here's the catch.",
"A yug can also mean four lakh thirty-two thousand years.",
"And texts disagree on a yojan's length. Change these, and it collapses.",
"Ancient knowledge, or a beautiful coincidence? You decide."]
parts, durs, sr = [], [], 24000
for i, l in enumerate(lines):
    p = L4 if l is None else k.tokenizer.phonemize(l, "en-gb")
    for a, b in FIX.items(): p = p.replace(a, b)
    a, sr = k.create(p, voice="bm_george", speed=SPEED, lang="en-gb", is_phonemes=True)
    durs.append(round(len(a)/sr, 2)); parts += [a, np.zeros(int(0.15*sr), dtype=a.dtype)]
    print(i+1, durs[-1], p)
full = np.concatenate(parts); sf.write(os.path.join(HERE, f"preview_{SPEED}.wav"), full, sr)
print("TOTAL", round(len(full)/sr, 1), "s at speed", SPEED)
