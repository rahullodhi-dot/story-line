"""Hindi short 01, film version: every shot drawn by the explainer-video style bharat-frog-film.
    python build_film.py            (SKIP_RENDER=1 reuses build_reel/film_raw.mp4)
Steps: render the film page (9:16), mix the Bunty narration with Foley and a pad bed at -14 LUFS,
then composite the 3D host (assets/3d/host_full.mp4) in an animated circle in the bottom-right corner.
Narration comes from build.py (build_reel/narration.wav): run AUDIO_ONLY=1 python build.py first.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "external", "explainer-video"))
B = os.path.join(HERE, "build_reel")
OUT = os.path.join(HERE, "out", "HINDI01_FrogBacteria_Cancer_FILM.mp4")
HOST = os.path.join(HERE, "assets", "3d", "host_full.mp4")
AMP = os.path.join(ROOT, "styles", "bharat-host-3d", "demo", "amp_frog.json")
sys.path.insert(0, os.path.join(ROOT, "core", "audio"))
DUR = 62.7

# Shot cuts and impact hits, same numbers as TL / HITS in bharat-frog-film/demo/index.html.
CUTS = [2.45, 4.98, 6.83, 8.15, 14.53, 18.1, 23.17, 26.12, 29.99, 33.49, 36.68, 41.31, 43.74, 46.52,
        50.09, 55.17, 58.07, 61.55]
HITS = [2.65, 5.03, 14.63, 17.0, 33.79, 43.84, 48.42, 55.47, 59.47]


def E(t, sfx, gain, pan=0.0):
    return {"t": t, "sfx": sfx, "gain": gain, "pan": pan}


events = [E(c - .15, "whoosh", .24) for c in CUTS]
events += [E(h, "stamp", .5) for h in HITS]
events += [E(.25, "sub_drop", .8), E(2.65, "sub_drop", .6), E(33.79, "sub_drop", .7), E(43.84, "sub_drop", .5),
           E(61.6, "sub_drop", .45)]
events += [E(2.5, "heartbeat", .7), E(3.35, "heartbeat", .6), E(4.2, "heartbeat", .5)]          # tumour hook
events += [E(5.35, "bubble", .45), E(6.1, "squish", .4)]                                         # drop falls, lands
events += [E(8.3 + i * .125, "data_tick", .13, (i % 9) / 4.5 - 1) for i in range(46)]          # 45 dishes counted
events += [E(14.9, "chime", .35), E(15.6, "radar_ping", .3)]                                     # nine winners
events += [E(18.4 + i * .85, "bubble", .28, .6 * np.sin(i)) for i in range(6)]                  # bacterium swims
events += [E(23.4, "radar_ping", .3), E(24.4, "heartbeat", .35), E(25.3, "heartbeat", .3)]     # mouse inject
events += [E(26.6, "squish", .35), E(27.8, "bubble", .3), E(30.3, "radar_ping", .3), E(31.4, "bubble", .3)]
events += [E(32.9, "riser", .45)]                                                                 # 3000x grows
events += [E(36.9 + i * .45, "pop", .45, (i - 1) * .5) for i in range(3)]                        # T, B, N arrive
events += [E(41.7 + i * .55, "squish", .45, .3 * np.cos(i)) for i in range(4)]                  # engulf
events += [E(44.0, "chime", .45)]                                                                 # cure
events += [E(47.2, "pop", .4), E(47.8, "pop", .4)]                                               # compare chips
events += [E(50.9 + i * .7, "squish", .45, .4 * np.sin(i)) for i in range(4)]                   # rechallenge
events += [E(55.6, "chime", .45), E(58.3, "glitch", .25), E(61.4, "whoosh", .3)]


def _patch_sfx():
    """Add bubble, squish and heartbeat to the engine's synth set."""
    import mix_master
    import synth_audio as sa
    base, SR = sa.synth_sfx, sa.SR

    def custom(kind, seed=42, pan=0.0):
        rng = np.random.default_rng(seed)
        if kind == "bubble":
            n = int(.16 * SR); t = np.arange(n) / SR
            f = 260 + 900 * (1 - np.exp(-t * 30))
            s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * np.minimum(1, t * 900)
            return sa.stereo_pan(s * .45, pan)
        if kind == "squish":
            n = int(.24 * SR); t = np.arange(n) / SR
            from scipy import signal
            b, a = signal.butter(2, 900 / (SR / 2))
            nz = signal.lfilter(b, a, rng.standard_normal(n)) * 3
            f = 240 * np.exp(-t * 9) + 70
            s = (nz * .5 + np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * np.minimum(1, t / .24)) ** 1.5
            return sa.stereo_pan(s * .35, pan)
        if kind == "heartbeat":
            n = int(.5 * SR); t = np.arange(n) / SR; s = np.zeros(n)
            for d, g in ((0, 1), (.2, .7)):
                tt = np.clip(t - d, 0, None)
                s += g * np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 18) * (t >= d)
            return sa.stereo_pan(s * .9, pan)
        return base(kind, seed=seed, pan=pan)

    mix_master.synth_sfx = custom


def ease_back(x):
    x = min(max(x, 0.0), 1.0); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def composite(film, mix, out):
    """Host in a circle: pops in at 0.2 s, ring glows with the voice, pulses on hits."""
    import cv2
    amp = json.load(open(AMP))
    D0, CX, CY = 470, 805, 1615
    fv, hv = cv2.VideoCapture(film), cv2.VideoCapture(HOST)
    W, H = 1080, 1920
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                           "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", out], stdin=subprocess.PIPE)
    ring_col = np.array([255, 214, 0], np.float32)  # BGR cyan
    i = 0
    while True:
        ok, fr = fv.read()
        if not ok:
            break
        okh, hf = hv.read()
        t = i / 30
        s = ease_back((t - .2) / .5)
        d = int(D0 * s) // 2 * 2
        if okh and d > 8:
            a = amp[min(i, len(amp) - 1)]
            hit = max([np.exp(-((t - h) / .12) ** 2) for h in HITS] + [0])
            R = d / 2
            pad = 24
            fx0, fy0 = int(CX - R), int(CY - R)
            x0, y0 = max(0, fx0 - pad), max(0, fy0 - pad)
            x1, y1 = min(W, fx0 + d + pad), min(H, fy0 + d + pad)
            reg = fr[y0:y1, x0:x1].astype(np.float32)
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dist = np.sqrt((xx - CX) ** 2 + (yy - CY + 4) ** 2)
            # soft drop shadow
            sh = np.clip(1 - (dist - R) / 22, 0, 1) * .55 * (dist > R - 2)
            reg *= (1 - sh)[..., None]
            # host picture inside circle
            face = cv2.resize(hf[420:1500, :], (d, d), interpolation=cv2.INTER_AREA).astype(np.float32)
            canvas = np.zeros((d + 2 * pad, d + 2 * pad, 3), np.float32)
            canvas[pad:pad + d, pad:pad + d] = face
            big = canvas[y0 - (fy0 - pad):y1 - (fy0 - pad), x0 - (fx0 - pad):x1 - (fx0 - pad)]
            dist0 = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
            inside = np.clip(R - dist0, 0, 1)[..., None]
            reg = reg * (1 - inside) + big * inside
            # ring: width and glow follow voice and hits
            rw = 6 + 2.5 * a + 5 * hit
            band = np.clip(1 - np.abs(dist0 - (R - rw / 2)) / (rw / 2), 0, 1) ** .6
            glow = np.exp(-((dist0 - R) / (6 + 10 * a + 14 * hit)) ** 2) * (.25 + .35 * a + .6 * hit) * (dist0 > R)
            k = np.clip(band + glow, 0, 1)[..., None]
            reg = reg * (1 - k) + ring_col * k
            fr[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)
        ff.stdin.write(fr.tobytes())
        i += 1
    ff.stdin.close(); ff.wait()
    print("composited", i, "frames")


def run(*a):
    subprocess.run(list(a), check=True)


if __name__ == "__main__":
    raw = os.path.join(B, "film_raw.mp4")
    if not os.environ.get("SKIP_RENDER"):
        run("node", os.path.join(ROOT, "core", "render", "render-video.mjs"), "bharat-frog-film", "--aspect", "9:16", "--out", raw)
    _patch_sfx()
    from mix_master import build_master_mix
    mix = os.path.join(B, "film_mix.wav")
    build_master_mix(DUR, mix, bgm_style="minimal_pad", bgm_gain=.22, events=events,
                     voice_path=os.path.join(B, "narration.wav"), voice_offset=0.0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    composite(raw, mix, OUT)
    print("DONE", OUT)
