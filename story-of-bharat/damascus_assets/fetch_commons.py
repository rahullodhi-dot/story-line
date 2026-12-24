"""Search Wikimedia Commons for candidate images and download small previews.

python fetch_commons.py            -> hist_cand/<topic>_<n>.jpg + hist_cand/index.json
Only files whose licence is public domain or CC (BY / BY-SA / CC0) are kept.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hist_cand")
UA = {"User-Agent": "story-research-bot/1.0 (educational history channel)"}
PER = 5

QUERIES = {
    "wootz_sword": "wootz steel sword",
    "wootz_pattern": "Damascus steel blade",
    "wootz_ingot": "Wootz ingot",
    "crucible_frag": "crucible steel",
    "shamshir": "Shamshir",
    "persian_smith": "blacksmith miniature Persian",
    "arabic_ms": "Arabic manuscript poetry calligraphy",
    "crusaders": "Crusaders siege painting",
    "damascus_old": "Damascus David Roberts lithograph",
    "richard_saladin": "Richard Lionheart Saladin painting",
    "richard_i": "Richard Coeur de Lion Blondel",
    "saladin": "Saladin Doré",
    "mace": "Flanged mace",
    "walter_scott": "Walter Scott Raeburn",
    "talisman": "Tales of the Crusaders Talisman",
    "royal_society": "Somerset House Royal Society",
    "phil_trans": "Philosophical Transactions title page",
    "faraday_young": "Michael Faraday portrait Thomas Phillips",
    "faraday_photo": "Michael Faraday photograph",
    "faraday_motor": "Faraday motor",
    "faraday_lab": "Faraday laboratory Royal Institution",
    "faraday_letter": "Faraday letter",
    "bombay_old": "Bombay harbour 1850",
    "buchanan_book": "Francis Buchanan-Hamilton",
    "iowa_state": "Beardshear Hall Iowa State",
    "del_rio": "Andrés Manuel del Río",
    "sefstrom": "Sefström",
    "kodumanal": "Kodumanal",
}
OK_LIC = re.compile(r"(public domain|pd|cc0|cc[- ]by)", re.I)


def get(url):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(60 * (i + 1))
    raise SystemExit("rate limited")


def search(q):
    p = {"action": "query", "format": "json", "generator": "search", "gsrsearch": q,
         "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo",
         "iiprop": "url|size|extmetadata", "iiurlwidth": 900}
    d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99))
    res = []
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        if not ii.get("thumburl") or not pg["title"].lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            continue
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if not OK_LIC.search(lic):
            continue
        res.append({"title": pg["title"], "thumb": ii["thumburl"], "w": ii.get("width"),
                    "h": ii.get("height"), "license": lic,
                    "artist": re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", ""))[:80]})
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    idx_path = os.path.join(OUT, "index.json")
    index = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else {}
    only = sys.argv[1:]
    for topic, q in QUERIES.items():
        if only and topic not in only:
            continue
        if topic in index and not only:
            continue
        items = search(q)[:PER]
        index[topic] = []
        for n, it in enumerate(items):
            fn = f"{topic}_{n}.jpg"
            path = os.path.join(OUT, fn)
            if not os.path.exists(path):
                open(path, "wb").write(get(it["thumb"]))
                time.sleep(8)
            it["file"] = fn
            index[topic].append(it)
        print(f"{topic:<22} {len(items)} found")
        json.dump(index, open(idx_path, "w", encoding="utf-8"), indent=1)
        time.sleep(20)


if __name__ == "__main__":
    main()
