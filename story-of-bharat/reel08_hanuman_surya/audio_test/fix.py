import os, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, "..", "..", "..", "kokoro-models")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
for t in ["Hanumaan", "Hanoomaan", "Chaaleesa", "Yoog", "Suhustra", "Sahus-tra", "Yojun", "Tulsidas", "Tulsee-daas", "lakh", "Indra"]:
    print(t, "->", k.tokenizer.phonemize(t, "en-gb"))
ipa = "dʒˈʊɡ səhˈʌstɹə dʒˈəʊdʒən pˈɑː bˈɑːnuː."
a, sr = k.create(ipa, voice="bm_george", speed=1.0, lang="en-gb", is_phonemes=True)
sf.write(os.path.join(HERE, "F_ipa_final.wav"), a, sr); print("F_ipa", round(len(a)/sr, 2))
