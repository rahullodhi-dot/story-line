"""Contact sheet of Commons candidates for the given topics: python sheet_c.py out.jpg topic ..."""
import json, sys
from PIL import Image, ImageDraw
idx = json.load(open("hist_cand/index.json", encoding="utf-8"))
fs = ["hist_cand/" + it["file"] for k in sys.argv[2:] for it in idx.get(k, [])]
tw = 240
im = Image.new("RGB", (tw * 8, tw * ((len(fs) + 7) // 8)), (20, 20, 20)); d = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    try: t = Image.open(f).convert("RGB")
    except Exception: continue
    t.thumbnail((tw - 6, tw - 22)); x, y = (i % 8) * tw, (i // 8) * tw
    im.paste(t, (x, y)); d.text((x, y + tw - 18), f.split("/")[-1], fill=(255, 220, 90))
im.save(sys.argv[1], quality=80)
