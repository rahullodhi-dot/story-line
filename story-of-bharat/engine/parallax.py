"""2.5D parallax clip from one still image (painting/photo). Runs on CPU.

Depth Anything V2 Small (ONNX, models/depth_anything_v2_small.onnx) estimates depth,
then every frame is re-sampled so near parts move more than far parts while the camera
drifts/pushes in. Full-screen vertical by default (covers 1080x1920, no bands).

Usage (.venv-kokoro python):
  python parallax.py <image> <out.mp4> [--dur 5] [--move orbit|push|pan-left|pan-right|rise]
                     [--strength 1.0] [--w 1080 --h 1920] [--fx X --fy Y]  (focus point, 0-1 of image)
"""
import argparse, os, subprocess, sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import FFMPEG  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL = os.path.join(ROOT, "models", "depth_anything_v2_small.onnx")


def depth_map(img):
    """Relative depth 0 (far) .. 1 (near), same size as img, edge-aware smoothed."""
    import onnxruntime as ort
    sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    h, w = img.shape[:2]
    S = 518
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (S, S), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    d = sess.run(None, {sess.get_inputs()[0].name: x})[0].squeeze()
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 2), np.percentile(d, 98)
    d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)
    # grow near regions slightly so their edges carry the object, then smooth
    k = max(3, (min(w, h) // 200) | 1)
    d = cv2.dilate(d, np.ones((k, k), np.uint8))
    d = cv2.GaussianBlur(d, (0, 0), min(w, h) / 300)
    return d


def ease(t):
    return t * t * (3 - 2 * t)


MOVES = {  # (pan x, pan y, zoom start, zoom end) pan in fraction of frame width over the clip
    "orbit": (0.06, -0.01, 1.04, 1.12),
    "push": (0.0, 0.0, 1.0, 1.16),
    "pan-left": (-0.10, 0.0, 1.10, 1.10),
    "pan-right": (0.10, 0.0, 1.10, 1.10),
    "rise": (0.0, -0.07, 1.08, 1.12),
}


def render(img_path, out, dur=5.0, move="orbit", strength=1.0, W=1080, H=1920, fps=30, fx=0.5, fy=0.5, crop=None):
    img = cv2.imread(img_path, cv2.IMREAD_COLOR)
    if img is None:
        raise SystemExit(f"cannot read {img_path}")
    if crop:                                             # x0,y0,x1,y1 as fractions: cut off frames/borders
        h0, w0 = img.shape[:2]
        x0, y0, x1, y1 = crop
        img = img[int(y0 * h0):int(y1 * h0), int(x0 * w0):int(x1 * w0)]
    ih, iw = img.shape[:2]
    dep = depth_map(img)
    focus = float(np.median(dep))
    px, py, z0, z1 = MOVES[move]
    base = max(W / iw, H / ih) * 1.08                    # cover the frame with a margin for motion
    par = 0.035 * W * strength                           # max parallax shift in output px
    uu, vv = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    # keep the focus point reachable: clamp centre so the cover never shows edges
    cx0 = np.clip(fx * iw, W / (2 * base), iw - W / (2 * base))
    cy0 = np.clip(fy * ih, H / (2 * base), ih - H / (2 * base))
    n = int(round(dur * fps))
    proc = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "17",
                             "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(n):
        t = ease(f / max(n - 1, 1))
        z = z0 + (z1 - z0) * t
        s = base * z
        ox = (t - 0.5) * px * W                           # camera offset in output px
        oy = (t - 0.5) * py * W
        cx = cx0 + ox / s; cy = cy0 + oy / s
        # first guess of source coords, then sample depth there and displace
        X = ((uu - W / 2) / s + cx).astype(np.float32)
        Y = ((vv - H / 2) / s + cy).astype(np.float32)
        for _ in range(2):
            d = cv2.remap(dep, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - focus
            shift_x = (ox / max(abs(px * W), 1e-6)) * par * d if px else 0
            shift_y = (oy / max(abs(py * W), 1e-6)) * par * d if py else 0
            zoomk = 1 + (z - z0) * 0.9 * d * strength      # near parts grow faster on push-in
            Xs = cx + ((uu - W / 2) / s) / zoomk - shift_x / s
            Ys = cy + ((vv - H / 2) / s) / zoomk - shift_y / s
            X, Y = Xs.astype(np.float32), Ys.astype(np.float32)
        frame = cv2.remap(img, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close(); proc.wait()
    return dep


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("out")
    ap.add_argument("--dur", type=float, default=5.0)
    ap.add_argument("--move", default="orbit", choices=list(MOVES))
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--fx", type=float, default=0.5); ap.add_argument("--fy", type=float, default=0.5)
    ap.add_argument("--crop", help="x0,y0,x1,y1 fractions of the image to keep (drop borders)")
    ap.add_argument("--depth-png", help="also save the depth map for checking")
    a = ap.parse_args()
    dep = render(a.image, a.out, a.dur, a.move, a.strength, a.w, a.h, fx=a.fx, fy=a.fy,
                 crop=[float(v) for v in a.crop.split(",")] if a.crop else None)
    if a.depth_png:
        cv2.imwrite(a.depth_png, (dep * 255).astype(np.uint8))
    print("->", a.out)
