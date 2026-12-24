"""Hindi short 01: frog-gut bacteria wipe out tumours in mice (Gut Microbes, 2025).
Own script on the same news as the Dr Ben Miles short; not a translation of it.
    AUDIO_ONLY=1 python build.py     voice and timing only
    python build.py                  full render
Voice: ElevenLabs library voice "Bunty - Punchy, Crisp and Reel King" (most cloned Hindi voice).
"""
import glob, os, sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import reelkit  # noqa: E402
from reelkit import C, V  # noqa: E402

os.environ.setdefault("VOICE", "FZkK3TvQ0pjyDmT8fzIW")
os.environ.setdefault("LANG_CAPS", "hi")
os.environ.setdefault("SPEED", "1.08")
os.environ.setdefault("NO_CAPS", "1")   # no word captions: the host sits in the bottom-right corner
os.environ.setdefault("MUSIC", "px_tanpura-pad.mp3") if os.path.exists(os.path.join(HERE, "..", "bgMusic", "px_tanpura-pad.mp3")) else None

G, HI = os.path.join(HERE, "assets", "gemini"), os.path.join(HERE, "assets", "hi")


def prep():
    """Paint out the small Gemini sparkle in the lower right corner of every still."""
    os.makedirs(HI, exist_ok=True)
    for p in glob.glob(os.path.join(G, "*.png")):
        out = os.path.join(HI, os.path.basename(p))
        if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(p):
            continue
        a = cv2.imread(p); h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8)
        cv2.circle(m, (int(.841 * w), int(.911 * h)), int(.042 * w), 255, -1)
        cv2.imwrite(out, cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA))


# (caption, spoken, big text, visuals, big size, big y, fx)
LINES = [
    ("वैज्ञानिकों ने मेंढक के पेट के बैक्टीरिया से कैंसर के ट्यूमर 100% खत्म कर दिए।", None, "100%",
     [V("frog_n")], 200, 400, {"punch": [.75], "shake": [.75]}),
    ("वो भी सिर्फ़ एक इंजेक्शन से।", None, "", [V("dive")], 0, 0, {"punch": [.5]}),
    ("जानना चाहते हो कैसे?", None, "", [V("frog_n", 4.4)]),
    ("जापान की एक लैब ने मेंढक, न्यूट और छिपकली के पेट से 45 तरह के बैक्टीरिया निकाले।", None, "45",
     [C("lab", w=.55), C("dishes", w=.45)], 190, 400),
    ("9 ने कैंसर सेल्स को मारा। पर एक सबसे आगे निकला।", None, "", [C("dishes", "pull")], 0, 0, {"punch": [.8]}),
    ("एविंजेला अमेरिकाना। जापानी ट्री फ्रॉग के पेट में रहने वाला बैक्टीरिया।", "एविंजेला अमेरिकाना... जापानी ट्री फ्रॉग के पेट में रहने वाला बैक्टीरिया।", "",
     [V("frog")]),
    ("कैंसर वाले चूहों के खून में इसका बस एक डोज़ डाला गया।", None, "", [V("inject")]),
    ("ट्यूमर की नसें लीक करती हैं, तो बैक्टीरिया सीधा ट्यूमर में घुस गया।", None, "", [V("leak")]),
    ("ट्यूमर के अंदर ऑक्सीजन कम होती है, और इसे यही पसंद है।", None, "", [V("core")]),
    ("24 घंटे में इनकी गिनती 3000 गुना बढ़ गई।", None, "3000x", [V("core_n", 1.0)], 190, 400, {"punch": [.7], "shake": [.7]}),
    ("फिर शरीर की इम्यून सेना पहुँची। T सेल्स, B सेल्स, न्यूट्रोफिल्स।", None, "", [V("immune")]),
    ("बैक्टीरिया के साथ साथ कैंसर भी साफ़।", None, "", [V("clear")], 0, 0, {"punch": [.6]}),
    ("नतीजा? हर चूहे का ट्यूमर पूरी तरह खत्म।", None, "100%", [V("cure")], 200, 400, {"punch": [.25]}),
    ("कीमोथेरेपी और इम्यूनोथेरेपी, दोनों से बेहतर।", None, "", [C("inject", "pull")]),
    ("और रिसर्चर्स के मुताबिक, दोबारा कैंसर सेल्स डालने पर भी ट्यूमर वापस नहीं आया।", None, "", [V("immune_n")], 0, 0, {"shake": [.8]}),
    ("यानी इलाज भी, और वैक्सीन जैसा असर भी।", None, "", [C("swarm", "pull")], 0, 0, {"punch": [.55]}),
    ("पर अभी ये सिर्फ़ चूहों पर हुआ है। इंसानों पर ट्रायल अभी बाकी है।", None, "", [C("lab", "pull")]),
]


def snd(kind):
    x = np.arange(12000 if kind == "thud" else 8400) / 24000
    if kind == "thud": return .55 * np.sin(2 * np.pi * (75 - 40 * x) * x) * np.exp(-x * 13)
    return .09 * (np.sin(2 * np.pi * 1320 * x) + .6 * np.sin(2 * np.pi * 1980 * x)) * np.exp(-x * 16)


SFX = [(1, .75, snd("thud")), (10, .7, snd("thud")), (13, .25, snd("ping")), (15, .8, snd("thud"))]


# ---------- host: 3D engineer-doctor in a round frame, right side above the captions ----------
HX, HY, HW, HH = 570, 1380, 470, 470


def host_overlay(final):
    """Overlay assets/3d/host_full.mp4 (rendered by explainer-video style bharat-host-3d, lip-synced to narration)."""
    import subprocess
    from PIL import Image, ImageDraw
    src = os.path.join(HERE, "assets", "3d", "host_full.mp4")
    if not os.path.exists(src):
        print("no host track, skipped"); return
    mask, ring = os.path.join(HERE, "build_reel", "host_mask.png"), os.path.join(HERE, "build_reel", "host_ring.png")
    m = Image.new("L", (HW, HH), 0); ImageDraw.Draw(m).ellipse((0, 0, HW - 1, HH - 1), fill=255); m.save(mask)
    r = Image.new("RGBA", (HW + 16, HH + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(r)
    d.ellipse((2, 2, HW + 13, HH + 13), outline=(0, 0, 0, 110), width=6)
    d.ellipse((5, 5, HW + 10, HH + 10), outline=(0, 214, 255, 255), width=6); r.save(ring)
    tmp = final.replace(".mp4", "_host.mp4")
    fc = (f"[1:v]crop=1080:1080:0:420,scale={HW}:{HH},format=rgba[h];[2:v]format=gray,scale={HW}:{HH}[m];[h][m]alphamerge[hm];"
          f"[0:v][hm]overlay={HX}:{HY}:shortest=1[v1];[v1][3:v]overlay={HX - 8}:{HY - 8}:shortest=1[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-i", src, "-loop", "1", "-i", mask, "-loop", "1", "-i", ring,
                    "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", tmp], check=True)
    os.replace(tmp, final); print("host added", final)


if __name__ == "__main__":
    if not os.environ.get("AUDIO_ONLY"):
        prep()
    os.environ.setdefault("TAIL", "0.4")
    if os.environ.get("HOST_ONLY"):
        host_overlay(os.path.join(HERE, "out", "HINDI01_FrogBacteria_Cancer.mp4")); sys.exit()
    reelkit.build(HERE, LINES, {}, "HINDI01_FrogBacteria_Cancer.mp4", os.path.join(HERE, "assets", "3d"), HI, SFX)
    if not os.environ.get("AUDIO_ONLY"):
        host_overlay(os.path.join(HERE, "out", "HINDI01_FrogBacteria_Cancer.mp4"))
