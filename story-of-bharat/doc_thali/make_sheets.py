"""Contact sheets of Pexels candidates (pexels_search.json): 5 queries per sheet, 8 thumbs per row."""
import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0"}
F = ImageFont.truetype("arial.ttf", 15); FB = ImageFont.truetype("arialbd.ttf", 20)
src = os.path.join(HERE, os.environ.get("SRC", "pexels_search.json"))
pd = json.loads(open(src, encoding="utf-8").read()); pd = json.loads(pd) if isinstance(pd, str) else pd
tdir = os.path.join(HERE, "pexels_thumbs"); os.makedirs(tdir, exist_ok=True)
jobs = []
for q, items in pd.items():
    for vid, slug, s in items[:8]:
        p = os.path.join(tdir, f"{vid}.jpg")
        if s and not os.path.exists(p): jobs.append((s, p))
def get(j):
    try: open(j[1], "wb").write(urllib.request.urlopen(urllib.request.Request(j[0], headers=UA), timeout=30).read())
    except Exception as e: print("fail", j[1], e)
list(ThreadPoolExecutor(12).map(get, jobs))
rows = [(q, [(os.path.join(tdir, f"{v}.jpg"), v) for v, _, _ in it[:8]]) for q, it in pd.items()]
tw, th = 240, 135
pre = os.environ.get("PRE", "sheet")
for k in range(0, len(rows), 5):
    part = rows[k:k + 5]
    im = Image.new("RGB", (8 * (tw + 6) + 200, len(part) * (th + 28) + 10), (20, 20, 20)); d = ImageDraw.Draw(im)
    for r, (label, cells) in enumerate(part):
        y = 10 + r * (th + 28); d.text((6, y + th // 2 - 10), label[:18], font=FB, fill=(255, 210, 80))
        for c, (p, tag) in enumerate(cells):
            x = 200 + c * (tw + 6)
            try:
                t = Image.open(p).convert("RGB"); t.thumbnail((tw, th)); im.paste(t, (x + (tw - t.width) // 2, y))
            except Exception: pass
            d.text((x, y + th + 4), tag, font=F, fill=(230, 230, 230))
    out = os.path.join(HERE, f"{pre}_{k // 5 + 1}.jpg"); im.save(out, quality=82); print(out)
