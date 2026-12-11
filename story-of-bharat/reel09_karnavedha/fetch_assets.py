"""Download the chosen assets in high resolution.

- Commons images (hist_cand/index.json titles) -> hist/<name>.jpg at 2000px.
- Pexels videos -> stock/<id>.mp4, re-encoded to 1080p (shorter side) for speed.
- Gemini images -> hist/<name>.jpg with the sparkle mark inpainted.
- Met images are copied as-is.
"""
import json, os, shutil, subprocess, sys, time, urllib.parse, urllib.request
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
HIST, STOCK = os.path.join(HERE, "hist"), os.path.join(HERE, "stock")
os.makedirs(HIST, exist_ok=True); os.makedirs(STOCK, exist_ok=True)
UA = {"User-Agent": "story-research-bot/1.0 (educational history channel)"}
FFMPEG = "ffmpeg"

COMMONS = ["karna_0", "rama_1", "hoysala_kundal_1", "shiva_kundal_3", "sushruta_manuscript_0",
           "sushruta_manuscript_4", "sushruta_statue_2", "buddha_ears2_3", "gentlemans_magazine_0",
           "carpue_0", "carpue_5", "kashi_ghats_0", "seringapatam_0", "seringapatam_2", "tipu_war_1",
           "tagliacozzi_2"]
MET = {"met_kundal": "met/met_39320_100251.jpg", "met_kundal_pair": "met/met_39320_154122.jpg"}
GEMINI = {"g1_karna_gives": "g1_karna_gives.png", "g2_surya_dream": "g2_surya_dream.png",
          "g4_king_kundal": "g4_king_kundal.png", "g5_sushruta_leaf": "g5_sushruta_leaf.png",
          "g6_pune_1793": "g6_pune_1793.png"}
PEXELS = ["8855212", "6386598", "34579325", "7477554", "8810905", "10835737", "8844353", "7584846",
          "7299420", "7585009", "6998087"]


def get(url, tries=6):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(30 * (i + 1))


def commons():
    idx = json.load(open(os.path.join(HERE, "hist_cand", "index.json"), encoding="utf-8"))
    by_file = {it["file"][:-4]: it for v in idx.values() for it in v if "title" in it and it["file"].endswith(".jpg")}
    credits = []
    for name in COMMONS:
        out = os.path.join(HIST, name + ".jpg")
        it = by_file[name]
        credits.append(f"{name}: {it['title']} | {it.get('license','')} | {it.get('artist','')}")
        if os.path.exists(out):
            continue
        q = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "query", "titles": it["title"], "prop": "imageinfo", "iiprop": "url",
             "iiurlwidth": 1920, "format": "json"})
        p = next(iter(json.loads(get(q))["query"]["pages"].values()))
        ii = p["imageinfo"][0]
        open(out, "wb").write(get(ii.get("thumburl") or ii["url"]))
        print("commons", name); time.sleep(3)
    open(os.path.join(HIST, "CREDITS.txt"), "w", encoding="utf-8").write("\n".join(credits) + "\n")


def met_and_gemini():
    for name, src in MET.items():
        shutil.copy(os.path.join(HERE, "hist_cand", src), os.path.join(HIST, name + ".jpg"))
    for name, src in GEMINI.items():
        im = cv2.imread(os.path.join(HERE, "gemini", src))
        h, w = im.shape[:2]
        mask = im[:, :, 0] * 0
        cv2.circle(mask, (int(0.912 * w), int(0.846 * h)), int(0.022 * w), 255, -1)
        im = cv2.inpaint(im, mask, 7, cv2.INPAINT_TELEA)
        cv2.imwrite(os.path.join(HIST, name + ".jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("met + gemini ok")


def pexels():
    for vid in PEXELS:
        out = os.path.join(STOCK, f"{vid}.mp4")
        if os.path.exists(out):
            continue
        raw = os.path.join(STOCK, f"{vid}_raw.mp4")
        open(raw, "wb").write(get(f"https://www.pexels.com/download/video/{vid}/"))
        subprocess.check_call([FFMPEG, "-y", "-loglevel", "error", "-i", raw, "-an",
                               "-vf", "scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)',fps=30",
                               "-c:v", "libx264", "-crf", "18", "-preset", "fast", out])
        os.remove(raw)
        print("pexels", vid)
    open(os.path.join(STOCK, "urls.txt"), "w").write(
        "\n".join(f"{v} https://www.pexels.com/video/{v}/" for v in PEXELS) + "\n")


DOC_COMMONS = ["ghatotkacha_3", "kurukshetra_0", "kurukshetra_3", "surya_2", "surya_3", "mohenjo_site_0",
               "mohenjo_site_2", "ajanta_padmapani_0", "ajanta_padmapani_3", "dhanvantari_1", "kashi_ghats_1",
               "shurpanakha_3", "shurpanakha_0", "baghdad_0", "london_1800_2", "london_1800_4", "carpue_4",
               "tagliacozzi_0", "krishna2_0", "pune_1790s_0", "seringapatam_1", "tipu_war_4", "buddha_ears2_0",
               "hoysala_kundal_2", "sushruta_statue_0", "karna_1", "karna_3"]
DOC_PEXELS = ["8751575", "8849053", "7297903", "8811137", "34565050", "5949602", "37728771", "37110601",
              "31199546", "28100938", "10858941", "35094586", "35066439", "7584434", "33481533", "7585005",
              "5721606", "13075639", "7297906", "31485217", "31139871", "36957997", "5446620", "10719866",
              "27490999", "4571674", "7009786", "5372949", "11137423", "35822699", "5767251", "24826314"]

if __name__ == "__main__":
    if sys.argv[1:] == ["doc"]:
        COMMONS[:] = COMMONS + DOC_COMMONS
        PEXELS[:] = PEXELS + DOC_PEXELS
        pexels(); commons(); sys.exit(0)
    which = sys.argv[1:] or ["commons", "local", "pexels"]
    if "local" in which: met_and_gemini()
    if "commons" in which: commons()
    if "pexels" in which: pexels()
