"""Search Wikimedia Commons for candidate images and download small previews.

python fetch_commons.py            -> hist_cand/<topic>_<n>.jpg + hist_cand/index.json
Only files whose licence is public domain or CC (BY / BY-SA / CC0) are kept.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hist_cand")
UA = {"User-Agent": "story-research-bot/1.0 (educational history channel)"}
PER = 8

QUERIES = {
    "harappa_pot": "Harappan pottery jar",
    "mohenjo": "Mohenjo-daro ruins",
    "alexander_india": "Alexander Porus painting",
    "sugarcane_bot": "Saccharum officinarum Koehler",
    "pliny": "Pliny the Elder portrait",
    "roman_coins_india": "Roman coins found India hoard",
    "peutinger_india": "Tabula Peutingeriana Muziris",
    "roman_ship": "Roman merchant ship relief",
    "columbus_ships": "Columbus ships Nina Pinta Santa Maria painting",
    "columbus_portrait": "Christopher Columbus portrait Piombo",
    "akbar": "Akbar Mughal painting court",
    "maize_bot": "Zea mays botanical illustration",
    "cashew_bot": "Anacardium occidentale botanical",
    "pineapple_bot": "Ananas comosus botanical illustration",
    "peanut_bot": "Arachis hypogaea botanical illustration",
    "guava_bot": "Psidium guajava botanical illustration",
    "papaya_bot": "Carica papaya botanical illustration",
    "bombay_old": "Victoria Terminus Bombay 1890 photograph",
    "goa_church": "Old Goa Bom Jesus",
    "shimla_old": "Simla 19th century",
    "linschoten_goa": "Linschoten Goa market",
    "mill_bombay": "Bombay cotton mill 1900",
}
OK_LIC = re.compile(r"(public domain|pd|cc0|cc[- ]by)", re.I)


def get(url):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(15 * (i + 1))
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
                time.sleep(3)
            it["file"] = fn
            index[topic].append(it)
        print(f"{topic:<22} {len(items)} found")
        json.dump(index, open(idx_path, "w", encoding="utf-8"), indent=1)
        time.sleep(6)


if __name__ == "__main__":
    main()
