"""ElevenLabs narration, same interface as tts.py (Kokoro).

python tts_eleven.py <lines.json> <outdir> [voice_id] [model_id] [speed]
lines.json = list of strings. Writes lineNN.wav (24 kHz mono) + durations.json.

- API key comes from the ELEVENLABS_API_KEY environment variable (Windows
  user env is read too, so a fresh `setx` works without restarting).
- Credits are only spent once per unique (text, voice, model, speed):
  results are cached in <outdir>/../el_cache/. Re-running a build re-uses
  them, so a retake costs only the lines that changed.
- previous_text / next_text are sent so each line sounds like part of one
  continuous read.
"""
import hashlib, json, os, sys, time, urllib.error, urllib.request

import numpy as np
import soundfile as sf

DEFAULT_VOICE = "siw1N9V8LmYeEWKyWBxv"   # Ruhaan (Indian accent, library voice), chosen 2026-12-02
DEFAULT_MODEL = "eleven_multilingual_v2"
SR = 24000


def api_key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "ELEVENLABS_API_KEY")[0]
        except OSError:
            k = None
    if not k:
        raise SystemExit("ELEVENLABS_API_KEY is not set")
    return k


def synth(text, voice, model, speed, prev_text, next_text, key):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=pcm_24000"
    body = {"text": text, "model_id": model,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": speed}}
    if model != "eleven_v3":          # v3 does not take request stitching context
        if prev_text:
            body["previous_text"] = prev_text
        if next_text:
            body["next_text"] = next_text
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                pcm = r.read()
            return np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(5 * (attempt + 1)); continue
            raise SystemExit(f"ElevenLabs error {e.code}: {msg}")


def main():
    lines = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    voice = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else DEFAULT_VOICE
    model = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else DEFAULT_MODEL
    speed = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    os.makedirs(out, exist_ok=True)
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), "el_cache")
    os.makedirs(cache, exist_ok=True)
    key = api_key()
    durs, spent = [], 0
    for i, line in enumerate(lines):
        h = hashlib.sha1(f"{voice}|{model}|{speed}|{line}".encode("utf-8")).hexdigest()[:16]
        cpath = os.path.join(cache, h + ".wav")
        if os.path.exists(cpath):
            audio, _ = sf.read(cpath, dtype="float32")
            tag = "cache"
        else:
            prev_t = lines[i - 1] if i > 0 else None
            next_t = lines[i + 1] if i + 1 < len(lines) else None
            audio = synth(line, voice, model, speed, prev_t, next_t, key)
            sf.write(cpath, audio, SR)
            spent += len(line)
            tag = "new"
        sf.write(os.path.join(out, f"line{i:02d}.wav"), audio, SR)
        durs.append(round(len(audio) / SR, 3))
        print(i, durs[-1], tag)
    json.dump(durs, open(os.path.join(out, "durations.json"), "w"))
    print(f"characters sent (about credits used): {spent}")


if __name__ == "__main__":
    main()
