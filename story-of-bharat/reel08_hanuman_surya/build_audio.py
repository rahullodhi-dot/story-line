"""Reel 08 step 1: final narration (Kokoro bm_george, approved phoneme fixes) + per-line timing.
Run with .venv-kokoro python. Writes build/lineNN.wav, build/narration.wav, build/timing.json."""
import json, os
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
B = os.path.join(HERE, "build"); os.makedirs(B, exist_ok=True)
VOICE, LANG, SPEED = "bm_george", "en-gb", 1.08
LEAD, GAP, TAIL = 0.05, 0.15, 0.4

# wrong G2P output -> corrected phonemes (approved by the user on 2026-12-01)
FIX = {
    "hˈanjuːmən": "hˈʌnʊmˌɑːn", "sˈaheɪstɹə": "səhˈʌstɹə", "jˈʌɡ": "jˈʊɡ",
    "tˈʊlsiːdˌɑːs": "tˈʊlsiːdˌɑːs", "tˈʌlsɪdəz": "tˈʊlsiːdˌɑːs", "tʃˈalɪsə": "tʃˈɑːliːsɑː",
    "jˈɒdʒən": "jˈəʊdʒən",
}
VERSE_IPA = "dʒˈʊɡ səhˈʌstɹə dʒˈəʊdʒən pˈɑː bʰˈɑːnuː."   # 'bhanu' = test version 1

# (caption shown on screen, spoken text or None = same as caption, phonemes override or None)
LINES = [
    ("Hanuman Chalisa: India's most-watched YouTube video. Nearly six billion views.", None, None),
    ("Did you know one of its verses seems to know how far the Sun is?", None, None),
    ("Want to know why? Verse eighteen:", None, None),
    ("Yug sahastra jojan par bhanu.", None, VERSE_IPA),
    ("Baby Hanuman leapt that far to eat the Sun, thinking it was a sweet fruit.", None, None),
    ("Indra struck his jaw, his 'hanu'. That's how he became Hanuman.",
     "Indra struck his jaw, his hanu. That's how he became Hanuman.", None),
    ("Now the math. Yug: twelve thousand. Sahastra: one thousand. Yojan: eight miles.", None, None),
    ("That's ninety-six million miles. NASA says about ninety-three million.", None, None),
    ("Tulsidas died in 1623. Europe measured it only in 1672.",
     "Tulsidas died in sixteen twenty-three. Europe measured it only in sixteen seventy-two.", None),
    ("But here's the catch.", None, None),
    ("A yug can also mean four lakh thirty-two thousand years.", None, None),
    ("And texts disagree on a yojan's length. Change these, and it collapses.", None, None),
    ("Ancient knowledge, or a beautiful coincidence? You decide.", None, None),
]


def main():
    k = Kokoro(os.path.join(ROOT, "kokoro-models", "kokoro-v1.0.onnx"),
               os.path.join(ROOT, "kokoro-models", "voices-v1.0.bin"))
    sr = 24000
    parts, t, segs = [np.zeros(int(LEAD * sr), np.float32)], LEAD, []
    for i, (cap, spoken, ipa) in enumerate(LINES):
        p = ipa or k.tokenizer.phonemize(spoken or cap, LANG)
        for a, b in FIX.items():
            p = p.replace(a, b)
        a, sr = k.create(p, voice=VOICE, speed=SPEED, lang=LANG, is_phonemes=True)
        a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]                       # trim silence at both ends
        a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.08 * sr)]
        sf.write(os.path.join(B, f"line{i:02d}.wav"), a, sr)
        parts.append(a)
        segs.append({"id": i + 1, "caption": cap, "vo": spoken or cap,
                     "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
        t += len(a) / sr
        pad = GAP if i < len(LINES) - 1 else TAIL
        parts.append(np.zeros(int(pad * sr), np.float32))
        t += pad
    sf.write(os.path.join(B, "narration.wav"), np.concatenate(parts), sr)
    json.dump({"total": round(t, 3), "segments": segs}, open(os.path.join(B, "timing.json"), "w"), indent=1)
    for s in segs:
        print(f"{s['id']:2d}  {s['start']:6.2f}-{s['end']:6.2f}  ({s['end'] - s['start']:.2f}s)  {s['caption'][:60]}")
    print(f"TOTAL {t:.2f}s")


if __name__ == "__main__":
    main()
