import json, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "story-research-bot/1.0"}
files = {
 "samosa_nimatnama": "File:\"Preparation of wada for the Sultan Ghiyath al-Din, the Sultan of Mandu. Samosas being prepared. Small inscription 'sanbusa', samosa. Ghiyath Shahi seated on a stool in a garden is being offered a dish, possibly of samosas.jpg",
 "persian_banquet": "File:Banquet at King Ghiyath al-Din’s Palace, folio from a manuscript of Nigaristan, Iran, probably Shiraz, dated 1573-74.jpg",
 "persian_feast_id": "File:Shaybanid Dynasty, Feast of Id, Copy of Divan by Hafiz, 1523 AD.jpg",
 "khusrau_qiran": "File:Amir Khusrau, Qiran as-Sa'dain.jpg",
 "gama_ship": "File:Vasco da Gama's ship.jpg",
 "gama_departure": "File:Partida de Vasco da Gama para a Índia by João Vaz.jpg",
 "tea_garden_assam": "File:Tea Garden - Assam.jpg",
 "assam": "File:Assam.jpg",
 "rail_motihari_1906": "File:Motihari station, India, ca. 1906 (IMP-CSCNWW33-OS14-6).jpg",
 "rail_vt_1900": "File:Victoria Terminus, Bombay (c. 1900).jpg",
 "rail_unknown_1900": "File:Unknown location, possibly railway station, in India (c. 1900).jpg",
}
import os
def get(u):
    for i in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA)).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (i + 1))
    raise SystemExit("rate limited")
for k, t in files.items():
    if os.path.exists(k + ".jpg"): continue
    q = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "titles": t, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 2000, "format": "json"})
    d = json.loads(get(q))
    p = next(iter(d["query"]["pages"].values()))
    if "imageinfo" not in p: print(k, "MISSING"); continue
    ii = p["imageinfo"][0]; lic = ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value")
    url = ii.get("thumburl") or ii["url"]
    urllib.request.urlretrieve if False else None
    data = get(url)
    open(k + ".jpg", "wb").write(data)
    print(k, ii["width"], ii["height"], lic, len(data))
    time.sleep(5)
