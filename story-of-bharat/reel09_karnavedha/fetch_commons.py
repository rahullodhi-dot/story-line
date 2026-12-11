"""Search Wikimedia Commons for candidate images and download small previews.

python fetch_commons.py            -> hist_cand/<topic>_<n>.jpg + hist_cand/index.json
Only files whose licence is public domain or CC (BY / BY-SA / CC0) are kept.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hist_cand")
UA = {"User-Agent": "story-research-bot/1.0 (educational history channel)"}
PER = 6

QUERIES = {
    "karna": "Karna Mahabharata painting",
    "karna_indra": "Karna Indra kavach kundala",
    "surya": "Surya sun god painting",
    "kurukshetra": "Kurukshetra battle Razmnama",
    "ghatotkacha": "Ghatotkacha",
    "krishna_kundal": "Krishna painting earrings Raja Ravi Varma",
    "rama": "Rama painting Ravi Varma",
    "shiva_kundal": "Shiva sculpture earrings",
    "kundala_sculpture": "kundala ear ornament sculpture",
    "mohenjo_jewel": "Mohenjo-daro jewellery gold",
    "mohenjo_site": "Mohenjo-daro ruins",
    "satavahana_ear": "Satavahana ear ornament gold",
    "ajanta_padmapani": "Padmapani Ajanta cave 1",
    "buddha_ears": "Gandhara Buddha head earlobes",
    "sushruta_statue": "Sushruta statue",
    "sushruta_manuscript": "Sushruta Samhita manuscript",
    "palm_leaf": "palm leaf manuscript India",
    "dhanvantari": "Dhanvantari",
    "kashi_ghats": "Varanasi ghats old photograph",
    "shurpanakha": "Shurpanakha Lakshmana nose",
    "cowasjee": "Cowasjee rhinoplasty 1794",
    "carpue": "Joseph Constantine Carpue",
    "indian_rhinoplasty": "Indian method rhinoplasty engraving",
    "gentlemans_magazine": "Gentleman's Magazine 1794",
    "tipu_war": "Third Anglo-Mysore War painting",
    "seringapatam": "Seringapatam 1792",
    "pune_1790s": "Poona 18th century painting",
    "london_1800": "London 1810 engraving",
    "tagliacozzi": "Tagliacozzi nose",
    "baghdad": "House of Wisdom Baghdad manuscript",
    "karna_indra2": "Karna armour Indra",
    "krishna2": "Krishna Raja Ravi Varma",
    "kundala2": "kundala earring India",
    "mohenjo_jewel2": "Indus Valley jewellery National Museum",
    "satavahana_ear2": "ear ornament Andhra Pradesh gold",
    "buddha_ears2": "Buddha head Gandhara",
    "hoysala_kundal": "Hoysala sculpture Chennakeshava",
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
