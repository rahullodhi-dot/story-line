"""Indic Parler-TTS narration (Hindi). python tts_parler.py <lines.json> <outdir> [speaker]
Writes lineNN.wav + durations.json (same contract as tts.py)."""
import json, os, sys
import numpy as np, torch, soundfile as sf
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

lines = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
spk = sys.argv[3] if len(sys.argv) > 3 else "Aman"
os.makedirs(out, exist_ok=True)
model = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts")
tok = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts")
dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
STYLE = (f"{spk}'s voice is deep and expressive, narrating a dramatic history documentary at a moderate pace with natural pauses. "
         "The recording is of very high quality, with the speaker's voice sounding clear and very close up, with no background noise.")
SR = model.config.sampling_rate
d = dtok(STYLE, return_tensors="pt")

def say(text, seed):
    torch.manual_seed(seed)
    p = tok(text, return_tensors="pt")
    with torch.no_grad():
        g = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
    return g.cpu().numpy().squeeze()

durs = []
for i, line in enumerate(lines):
    fp = os.path.join(out, f"line{i:02d}.wav")
    if os.path.exists(fp):  # resume support
        info = sf.info(fp); durs.append(round(info.frames / info.samplerate, 3)); print(i, durs[-1], "(cached)", flush=True); continue
    # long lines are split at sentence ends (Parler degrades on very long prompts), joined with short pauses
    parts = [s.strip() for s in line.replace("...", "…").replace("।", "।|").replace("?", "?|").split("|") if s.strip()]
    chunks, cur = [], ""
    for s in parts:
        if cur and len(cur) + len(s) > 160: chunks.append(cur); cur = s
        else: cur = (cur + " " + s).strip()
    if cur: chunks.append(cur)
    audio = []
    for j, c in enumerate(chunks):
        a = say(c, 7 + j); audio.append(a); audio.append(np.zeros(int(SR * 0.25), np.float32))
    a = np.concatenate(audio[:-1]) if audio else np.zeros(1, np.float32)
    a = a / (np.abs(a).max() + 1e-9) * 0.9
    sf.write(os.path.join(out, f"line{i:02d}.wav"), a, SR)
    durs.append(round(len(a) / SR, 3)); print(i, durs[-1], flush=True)
json.dump(durs, open(os.path.join(out, "durations.json"), "w"))
