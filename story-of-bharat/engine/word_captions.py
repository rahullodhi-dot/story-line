"""Word-synced karaoke captions for Shorts/Reels.

Real word times come from faster-whisper (runs on CPU). Each caption word is
matched to a recognised word; words the recogniser missed are interpolated.
The ASS output shows 2-4 words at a time; the spoken word pops in a highlight colour.

Usage (run with .venv-kokoro python):
  python word_captions.py <timing.json> <narration audio> <out.ass> [--w 1080 --h 1920 --y 1450]
  python word_captions.py ... --burn <video.mp4> <out.mp4>

timing.json = cinematic-skill timing (segments with caption/start/end).
Also writes <out>.words.json (every caption word with start/end) for reuse.
"""
import argparse, difflib, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import FFMPEG  # noqa: E402

NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five",
       "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten"}


def norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def recognise(audio, model_size="base.en"):
    import numpy as np
    from faster_whisper import WhisperModel
    # decode with our ffmpeg (avoids PyAV version issues): 16 kHz mono float32
    raw = subprocess.check_output([FFMPEG, "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    pcm = np.frombuffer(raw, dtype=np.float32)
    m = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(pcm, word_timestamps=True, beam_size=5, vad_filter=False)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def align(timing, rec):
    """[{'w','s','e','seg'}] for every displayed caption word."""
    out = []
    for si, seg in enumerate(timing["segments"]):
        disp = seg["caption"].replace('"', "").split()
        pool = [r for r in rec if r[1] < seg["end"] + 0.3 and r[2] > seg["start"] - 0.3]
        a, b = [norm(w) for w in disp], [norm(r[0]) for r in pool]
        times = [None] * len(disp)
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for k in range(blk.size):
                times[blk.a + k] = (pool[blk.b + k][1], pool[blk.b + k][2])
        # interpolate gaps between known anchors (by letter share)
        anchors = [(-1, seg["start"])] + [(i, t[0]) for i, t in enumerate(times) if t] + [(len(disp), seg["end"])]
        for (i0, t0), (i1, t1) in zip(anchors, anchors[1:]):
            if i1 - i0 <= 1:
                continue
            start = times[i0][1] if i0 >= 0 and times[i0] else t0
            gap = list(range(i0 + 1, i1))
            lens = [max(1, len(norm(disp[g])) or len(disp[g])) for g in gap]   # Devanagari words: count raw letters
            span, acc = max(0.05, t1 - start), 0
            for g, ln in zip(gap, lens):
                s = start + span * acc / sum(lens); acc += ln
                times[g] = (s, start + span * acc / sum(lens))
        for w, (s, e) in zip(disp, times):
            out.append({"w": w, "s": round(s, 3), "e": round(e, 3), "seg": si})
    return out


def chunk(words, mx=3):
    """Group into 1-mx word chunks, breaking after punctuation and between segments."""
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if len(cur) >= mx or w["w"][-1] in ".,?!;:" or nxt is None or nxt["seg"] != w["seg"]:
            groups.append(cur); cur = []
    return groups


def t_ass(x):
    x = max(0.0, x); h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def esc(s):
    return s.replace("{", "(").replace("}", ")")


def build_ass(words, path, W=1080, H=1920, y=1450, size=92, hl="&H0036D7FF&", mx=3, font="Segoe UI Black", bold=0):
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,{bold},0,0,0,100,100,1,0,1,7,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    groups = chunk(words, mx)
    for gi, g in enumerate(groups):
        g_end = g[-1]["e"] + 0.15
        if gi + 1 < len(groups):
            g_end = min(g_end + 0.35, groups[gi + 1][0]["s"])
        for wi, w in enumerate(g):
            s = g[0]["s"] if wi == 0 else w["s"]
            e = g[wi + 1]["s"] if wi + 1 < len(g) else g_end
            if e <= s:
                continue
            parts = []
            for k, o in enumerate(g):
                txt = esc(o["w"].upper())
                if k == wi:
                    pop = r"\t(0,80,\fscx112\fscy112)\t(80,160,\fscx104\fscy104)"
                    parts.append(r"{\c" + hl + r"\fscx100\fscy100" + pop + "}" + txt + r"{\r}")
                else:
                    parts.append(txt)
            fx = r"{\an5\pos(%d,%d)" % (W // 2, y) + (r"\fad(60,0)" if wi == 0 else "") + "}"
            lines.append(f"Dialogue: 0,{t_ass(s)},{t_ass(e)},Cap,,0,0,0,,{fx}{' '.join(parts)}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(hdr + "\n".join(lines) + "\n")
    return len(groups)


def burn(video, ass, out):
    d = os.path.dirname(os.path.abspath(ass))
    subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", "-i", os.path.abspath(video),
                           "-vf", f"ass={os.path.basename(ass)}", "-c:v", "libx264", "-crf", "18",
                           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", os.path.abspath(out)], cwd=d)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("timing"); ap.add_argument("audio"); ap.add_argument("ass")
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--y", type=int, default=1450); ap.add_argument("--size", type=int, default=92)
    ap.add_argument("--max", type=int, default=3); ap.add_argument("--model", default="base.en")
    ap.add_argument("--burn", nargs=2, metavar=("VIDEO", "OUT"))
    a = ap.parse_args()
    timing = json.load(open(a.timing, encoding="utf-8"))
    wj = os.path.splitext(a.ass)[0] + ".words.json"
    if os.path.exists(wj) and os.path.getmtime(wj) > os.path.getmtime(a.audio):
        words = json.load(open(wj, encoding="utf-8"))
    else:
        words = align(timing, recognise(a.audio, a.model))
        json.dump(words, open(wj, "w", encoding="utf-8"), indent=1)
    n = build_ass(words, a.ass, a.w, a.h, a.y, a.size, mx=a.max)
    print(f"{len(words)} words, {n} caption chunks -> {a.ass}")
    if a.burn:
        burn(a.burn[0], a.ass, a.burn[1])
        print("burned ->", a.burn[1])
