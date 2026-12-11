"""Build contact sheets: Pexels candidates (from pexels_search.json) and Commons candidates (hist_cand/index.json)."""
import json, os, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0"}
F = ImageFont.truetype("arial.ttf", 15); FB = ImageFont.truetype("arialbd.ttf", 20)

def sheet(rows, out, tw=230, th=150):
    W = 8 * (tw + 6) + 220; H = len(rows) * (th + 30) + 10
    im = Image.new("RGB", (W, H), (20, 20, 20)); d = ImageDraw.Draw(im)
    for r, (label, cells) in enumerate(rows):
        y = 10 + r * (th + 30); d.text((8, y + th // 2 - 10), label[:22], font=FB, fill=(255, 210, 80))
        for c, (path, tag) in enumerate(cells[:8]):
            x = 220 + c * (tw + 6)
            try:
                t = Image.open(path).convert("RGB"); t.thumbnail((tw, th)); im.paste(t, (x + (tw - t.width) // 2, y))
            except Exception: pass
            d.text((x, y + th + 4), tag[:30], font=F, fill=(230, 230, 230))
    im.save(out, quality=85); print("saved", out)

# Pexels
pd = json.loads(open(os.path.join(HERE, "pexels_search.json"), encoding="utf-8").read()); pd = json.loads(pd) if isinstance(pd, str) else pd
tdir = os.path.join(HERE, "pexels_thumbs"); os.makedirs(tdir, exist_ok=True)
rows = []
for q, items in pd.items():
    cells = []
    for i, (vid, slug, src) in enumerate(items):
        p = os.path.join(tdir, f"{vid}.jpg")
        if src and not os.path.exists(p):
            try: open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=30).read())
            except Exception as e: print("thumb fail", vid, e)
        cells.append((p, f"P{vid}"))
    rows.append((q, cells))
half = len(rows) // 2
sheet(rows[:half], os.path.join(HERE, "sheet_pexels_1.jpg")); sheet(rows[half:], os.path.join(HERE, "sheet_pexels_2.jpg"))

# Commons
ci = os.path.join(HERE, "hist_cand", "index.json")
if os.path.exists(ci):
    idx = json.load(open(ci, encoding="utf-8"))
    rows = [(t, [(os.path.join(HERE, "hist_cand", it["file"]), it["file"][:-4]) for it in v]) for t, v in idx.items() if v]
    half = (len(rows) + 1) // 2
    sheet(rows[:half], os.path.join(HERE, "sheet_commons_1.jpg")); sheet(rows[half:], os.path.join(HERE, "sheet_commons_2.jpg"))
