"""Download chosen Commons candidates at up to 2400 px wide into hist/<name>.jpg and log credits.
python get_hi.py cand_file=name ..."""
import json, os, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_commons import get
HERE = os.path.dirname(os.path.abspath(__file__))
idx = json.load(open(os.path.join(HERE, "hist_cand", "index.json"), encoding="utf-8"))
by = {it["file"][:-4]: it for v in idx.values() for it in v}
os.makedirs(os.path.join(HERE, "hist"), exist_ok=True)
cred = open(os.path.join(HERE, "hist", "CREDITS.txt"), "a", encoding="utf-8")
for arg in sys.argv[1:]:
    cand, name = arg.split("=")
    it = by[cand]
    p = {"action": "query", "format": "json", "titles": it["title"], "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 2400}
    d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    ii = list(d["query"]["pages"].values())[0]["imageinfo"][0]
    url = ii.get("thumburl") or ii["url"]
    try:
        data = get(url)
    except SystemExit:
        import shutil
        shutil.copy(os.path.join(HERE, "hist_cand", cand + ".jpg"), os.path.join(HERE, "hist", name + ".jpg"))
        print("thumb only", name); time.sleep(30); continue
    open(os.path.join(HERE, "hist", name + ".jpg"), "wb").write(data)
    cred.write(f"{name}: {it['title']} | {it['license']} | {it['artist']}\n")
    print("ok", name); time.sleep(8)
