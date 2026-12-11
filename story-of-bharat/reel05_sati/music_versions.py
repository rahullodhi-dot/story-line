"""Make reel versions with different background music (video stream reused, audio remixed with voice ducking)."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "story-of-bharat", "engine"))
from core import FFMPEG  # noqa: E402

M = os.path.join(ROOT, "story-of-bharat", "bgMusic")
VID = os.path.join(HERE, "out", "REEL05_Sati_Pratha.mp4")
VO = os.path.join(HERE, "build", "narration.wav")
T = 67.94
ROY = 34.2   # "It's said a young Ram Mohan Roy..." - turn from dark to hope

# each version: ffmpeg filter that outputs [mus] (music bed, not yet ducked) from inputs 2.. ; plus extra inputs
VERSIONS = {
    "A_sarangi_moon": ([os.path.join(M, "px_sarangi-moon.mp3")],
                       "[2:a]atrim=0:{T},asetpts=N/SR/TB,loudnorm=I=-20:TP=-2,volume=1.0[mus]"),
    "B_tragic_piano": ([os.path.join(M, "px_tragic-piano.mp3")],
                       "[2:a]atrim=0:{T},asetpts=N/SR/TB,loudnorm=I=-20:TP=-2,volume=0.9[mus]"),
    "C_drone_to_sarangi": ([os.path.join(M, "px_dark-drone.mp3"), os.path.join(M, "px_sarangi-moon.mp3")],
                           "[2:a]atrim=0:{R2},asetpts=N/SR/TB,loudnorm=I=-21:TP=-2[d];"
                           "[3:a]atrim=60:{S2},asetpts=N/SR/TB,loudnorm=I=-20:TP=-2[s];"
                           "[d][s]acrossfade=d=4:c1=tri:c2=tri[mus]"),
}

out_dir = os.path.join(ROOT, "PREVIEW", "music_options")
os.makedirs(out_dir, exist_ok=True)
for name, (files, fc) in VERSIONS.items():
    fc = fc.format(T=T, R2=ROY + 2, S2=60 + (T - ROY) + 2)
    ins = []
    for f in files:
        ins += ["-i", f]
    full = (fc + ";[1:a]asplit=2[vo][key];"
            "[mus]volume=0.30,aformat=channel_layouts=stereo[mb];"
            "[mb][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck];"
            "[vo]aformat=channel_layouts=stereo[v2];"
            "[v2][duck]amix=inputs=2:duration=first:normalize=0,afade=t=out:st=" + f"{T - 0.4:.2f}" + ":d=0.4,alimiter=limit=0.95[a]")
    out = os.path.join(out_dir, f"REEL05_{name}.mp4")
    subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", "-i", VID, "-i", VO, *ins,
                           "-filter_complex", full, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                           "-c:a", "aac", "-b:a", "192k", "-t", f"{T:.2f}", out])
    print("->", out)
