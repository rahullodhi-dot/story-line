"""Three.js globe plates: render once (node), then read frames + projected label positions per shot-local time."""
import json, os, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image

THREE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "three")

class Plate:
    def __init__(self, cfg, outdir, fps=24):
        self.cfg, self.dir, self.fps = cfg, outdir, fps
        cfg_path = outdir + ".json"
        os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
        new = json.dumps(cfg, sort_keys=True)
        old = open(cfg_path).read() if os.path.exists(cfg_path) else ""
        if new != old or not os.path.exists(os.path.join(outdir, "labels.json")):
            open(cfg_path, "w").write(new)
            subprocess.check_call(["node", os.path.join(THREE, "render_plate.js"), cfg_path, outdir], cwd=THREE)
        self.labels = json.load(open(os.path.join(outdir, "labels.json")))
        self.n = len(self.labels)

    def idx(self, t):
        return max(0, min(self.n - 1, int(round(t * self.fps))))

    @lru_cache(maxsize=8)
    def _img(self, i):
        return np.asarray(Image.open(os.path.join(self.dir, f"f{i:05d}.jpg")).convert("RGB"), np.float32)

    def frame(self, t):
        return self._img(self.idx(t)).copy()

    def pos(self, t, lid):
        for l in self.labels[self.idx(t)]:
            if l[0] == lid: return (l[1], l[2]) if l[3] else None
        return None
