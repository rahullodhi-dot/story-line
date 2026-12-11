import json, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 450
def proj(lon, lat): return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)
tiles = []
for t in (0, 90, 200):
    im = Image.new("RGB", (W, H), (200, 220, 230)); d = ImageDraw.Draw(im)
    for p in json.load(open(os.path.join(HERE, "paleo", f"coast_{t:03d}.json"))):
        pts = [proj(*q) for q in p["pts"]]
        if max(x for x, _ in pts) - min(x for x, _ in pts) > W / 2: continue  # dateline wrap skip
        col = (200, 60, 40) if p["pid"] == 501 else (120, 100, 70) if p["pid"] in (701, 702, 801, 802) else (90, 90, 90)
        d.polygon(pts, fill=col)
    d.text((10, 10), f"{t} Ma", fill=(0, 0, 0))
    tiles.append(im)
sheet = Image.new("RGB", (W, H * 3)); [sheet.paste(t, (0, i * H)) for i, t in enumerate(tiles)]
sheet.save(os.path.join(HERE, "test_sheet.png"))
from collections import Counter
print(Counter(p["pid"] for p in json.load(open(os.path.join(HERE, "paleo", "coast_000.json")))).most_common(12))
