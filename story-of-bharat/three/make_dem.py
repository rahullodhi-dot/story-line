"""Stitch AWS Terrain Tiles (terrarium encoding, open data) for a lon/lat bbox in Web Mercator.
python make_dem.py name lon0 lat0 lon1 lat1 zoom  -> assets/dem_<name>.png + assets/dem_<name>.json"""
import io, json, math, os, sys, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
name, lon0, lat0, lon1, lat1, z = sys.argv[1], *map(float, sys.argv[2:6]), int(sys.argv[6])
def tx(lon): return (lon + 180) / 360 * 2 ** z
def ty(lat): r = math.radians(lat); return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z
x0, x1 = int(tx(lon0)), int(tx(lon1)); y0, y1 = int(ty(lat1)), int(ty(lat0))
W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
img = Image.new("RGB", (W, H))
cache = os.path.join(HERE, "assets", "tiles"); os.makedirs(cache, exist_ok=True)
for x in range(x0, x1 + 1):
    for y in range(y0, y1 + 1):
        fp = os.path.join(cache, f"{z}_{x}_{y}.png")
        if not os.path.exists(fp):
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
            req = urllib.request.Request(url, headers={"User-Agent": "story-render/1.0"})
            open(fp, "wb").write(urllib.request.urlopen(req, timeout=60).read())
        img.paste(Image.open(fp).convert("RGB"), ((x - x0) * 256, (y - y0) * 256))
# crop exact bbox
px = lambda lon: (tx(lon) - x0) * 256; py = lambda lat: (ty(lat) - y0) * 256
box = (int(px(lon0)), int(py(lat1)), int(px(lon1)), int(py(lat0)))
img = img.crop(box)
img.save(os.path.join(HERE, "assets", f"dem_{name}.png"))
meta = {"lon0": lon0, "lat0": lat0, "lon1": lon1, "lat1": lat1, "w": img.width, "h": img.height}
json.dump(meta, open(os.path.join(HERE, "assets", f"dem_{name}.json"), "w"))
print("ok", meta)
