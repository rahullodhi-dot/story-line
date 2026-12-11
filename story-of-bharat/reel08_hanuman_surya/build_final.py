"""Reel 08 step 3: karaoke captions + big text + music, final render.
Run with .venv-kokoro python after build_audio.py and scenes.py (needs build/scenes_silent.mp4).
Writes one final per music option: out/REEL08_Hanuman_Surya_<music>.mp4"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENG = os.path.join(ROOT, "story-of-bharat", "engine")
sys.path.insert(0, ENG)
from core import FFMPEG  # noqa: E402
import word_captions as wc  # noqa: E402

W, H = 1080, 1920
B, OUT = os.path.join(HERE, "build"), os.path.join(HERE, "out")
MUSIC_DIR = os.path.join(ROOT, "story-of-bharat", "bgMusic")
MUSIC = {  # name -> (file, volume after loudnorm -20)
    "kiravale": (os.path.join(MUSIC_DIR, "px_indian-classical-kiravale.mp3"), 0.22),
    "bgnew": (os.path.join(ROOT, "story-of-bharat", "ep04", "out", "bg-new-music.mp3"), 0.30),
    "sarangi": (os.path.join(MUSIC_DIR, "px_sarangi-moon.mp3"), 0.30),
}
NO_CAPTION_LINES = {4}           # the verse is already written on screen in Devanagari
# line id -> list of (text, start fraction, end fraction, y)
BIG = {
    1: [("5.9 BILLION", 0.0, 0.55, 360)],
    9: [("1623", 0.0, 0.5, 300), ("1672", 0.5, 1.0, 260)],
    10: [("THE CATCH", 0.0, 1.0, 380)],
    13: [("YOU DECIDE", 0.0, 1.0, 300)],
}


def main():
    tm = json.load(open(os.path.join(B, "timing.json")))
    segs, total = tm["segments"], tm["total"]
    # files check_reel.py expects
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    json.dump({"total_duration": total, "segments": segs}, open(os.path.join(HERE, "audio", "timing.json"), "w"), indent=1)
    json.dump({"title": "Hanuman Chalisa and the Sun", "takes": [{"take": "R", "lines": [
        {"id": s["id"], "text": s["caption"], "spoken": s["vo"]} for s in segs]}]},
        open(os.path.join(HERE, "script.json"), "w"), indent=1)

    words = wc.align({"segments": segs}, wc.recognise(os.path.join(B, "narration.wav")))
    words = [w for w in words if segs[w["seg"]]["id"] not in NO_CAPTION_LINES]
    json.dump(words, open(os.path.join(B, "caps.words.json"), "w"), indent=1)
    ass = os.path.join(B, "caps.ass")
    wc.build_ass(words, ass, W, H, y=1480, size=84, mx=2)
    big_style = ("Style: Big,Georgia,170,&H0050C8F6,&H0050C8F6,&H00101010,&H96000000,1,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1\n")
    txt = open(ass, encoding="utf-8").read().replace("\n\n[Events]", "\n" + big_style + "\n[Events]")
    ev = []
    for i, sg in enumerate(segs):
        s0 = 0.0 if i == 0 else sg["start"]
        e0 = segs[i + 1]["start"] if i + 1 < len(segs) else total
        for text, a, b, y in BIG.get(sg["id"], []):
            size = 170 if len(text) <= 5 else (140 if len(text) <= 9 else 120)
            ev.append(f"Dialogue: 1,{wc.t_ass(s0 + a * (e0 - s0))},{wc.t_ass(s0 + b * (e0 - s0))},Big,,0,0,0,,"
                      + r"{\an5\pos(540," + str(y) + r")\fs" + str(size)
                      + r"\fscx112\fscy112\t(0,160,\fscx100\fscy100)\fad(0,120)}" + text)
    open(ass, "w", encoding="utf-8").write(txt + "\n".join(ev) + "\n")
    capv = os.path.join(B, "captioned_silent.mp4")
    wc.burn(os.path.join(B, "scenes_silent.mp4"), ass, capv)

    names = sys.argv[1:] or list(MUSIC)
    for name in names:
        f, vol = MUSIC[name]
        final = os.path.join(OUT, f"REEL08_Hanuman_Surya_{name}.mp4")
        subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", "-i", capv,
                               "-i", os.path.join(B, "narration.wav"), "-stream_loop", "-1", "-i", f,
                               "-filter_complex",
                               f"[2:a]atrim=0:{total + 1:.2f},asetpts=N/SR/TB,loudnorm=I=-20:TP=-2,volume={vol},"
                               f"afade=t=in:d=0.4,afade=t=out:st={total - 1.2:.2f}:d=1.2[m0];[1:a]asplit[v][sc];"
                               "[m0][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[m];"
                               "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                               "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                               "-t", f"{total:.3f}", final])
        print("DONE", final)


if __name__ == "__main__":
    main()
