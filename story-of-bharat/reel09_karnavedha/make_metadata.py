"""Write METADATA.md (titles, descriptions, tags) with correct per-video credits."""
import re

cred = {}
for l in open("hist/CREDITS.txt", encoding="utf-8").read().split("\n"):
    m = re.match(r"^(\w+): File:(.*?) \| (.*?) \| (.*)$", l)
    if m:
        cred[m[1]] = [re.sub(r"\.(jpg|jpeg|png|JPG)$", "", m[2]), m[3], m[4]]
FIX = {"gentlemans_magazine_0": "Science Museum, London (Brought to Life)", "dhanvantari_1": "F16 (Hebrew Wikipedia)",
       "carpue_0": "Wellcome Collection", "carpue_4": "Wellcome Collection", "carpue_5": "Wellcome Collection",
       "tagliacozzi_0": "Wellcome Collection", "tagliacozzi_2": "Wellcome Collection", "karna_0": "Unknown Indian artist"}
for k, v in FIX.items():
    if k in cred:
        cred[k][2] = v
for k in cred:
    a = re.sub(r"(Unknown author|Anonymous)+", "Unknown", cred[k][2], flags=re.I).strip(" |")
    cred[k][2] = a or "Unknown"
cred["sushruta_manuscript_4"][0] = ("13th-century Cikitsa-sara-sangraha by Vangasena, palm-leaf medical manuscript "
                                    "(representative; not the Sushruta Samhita)")
cred["baghdad_0"][0] = "Bodleian MS. Huntington 214 (representative Arabic manuscript)"
LIC = {"CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/", "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
       "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
       "CC BY-SA 3.0 fr": "https://creativecommons.org/licenses/by-sa/3.0/fr/"}
AIDESC = {"g1_karna_gives": "Karna giving away his armour", "g2_surya_dream": "Surya's warning in a dream",
          "g4_king_kundal": "a king wearing kundal", "g5_sushruta_leaf": "Sushruta with a leaf",
          "g6_pune_1793": "the 1793 Pune nose operation"}


def used(f, key=None):
    s = open(f, encoding="utf-8").read()
    if key:
        a = s.index(f'"{key}": ['); b = s.index(" ],", a); s = s[a:b]
    return sorted(set(re.findall(r'(?:I|C)\("([^"]+)"', s))), sorted(set(re.findall(r'V\("([^"]+)"', s)))


def credits(f, key=None):
    imgs, vids = used(f, key)
    cc, pd, lics = [], [], set()
    for i in imgs:
        if i in cred:
            t, l, a = cred[i]
            if l.lower().startswith("cc by"):
                cc.append(f"- {t} | {a} | {l}"); lics.add(l)
            else:
                pd.append(t)
    if any(i.startswith("met_") for i in imgs):
        pd.append("Satavahana ear ornaments (The Met, Open Access)")
    out = ["Image credits (Wikimedia Commons unless noted):"] + cc
    if pd:
        out.append("Public domain / CC0: " + "; ".join(pd) + ".")
    ai = [AIDESC[i] for i in imgs if i in AIDESC]
    if ai:
        out.append("AI-generated illustrations (Google Gemini): " + ", ".join(ai) + ".")
    out.append(f"Stock footage: Pexels (Pexels License), {len(vids)} clips.")
    if lics:
        out.append("Licences: " + " | ".join(f"{l} {LIC[l]}" for l in sorted(lics)) + ". Images were cropped, zoomed and animated.")
    return "\n".join(out)


SRC_A = """Sources:
- Sushruta Samhita, Sutrasthana ch. 16, tr. K.K. Bhishagratna (1907)
- Mahabharata, Vana Parva, tr. K.M. Ganguli
- The Metropolitan Museum of Art, Satavahana ear ornaments (39320)"""
SRC_B = """Sources:
- Sushruta Samhita, Sutrasthana ch. 16, tr. K.K. Bhishagratna (1907)
- British Library, "Britain's first nose job"
- Royal College of Physicians, "A Singular Operation"
- The Gentleman's Magazine, October 1794"""
SRC_D = SRC_A + """
- British Library, "Britain's first nose job"
- Royal College of Physicians, "A Singular Operation"
- The Gentleman's Magazine, October 1794"""
AI = "Narration: AI voice (ElevenLabs)."

DESC = {
 "A": f"""Earrings only for girls? Then why did Karna, Ram and Krishna wear them?
Why do Hindu men wear earrings? The answer is Karnavedha, the ear-piercing sanskar, one of the 16 Hindu sanskars. Its rules even appear in the Sushruta Samhita, a surgery book about 2,000 years old.
Full 8-min documentary: https://youtu.be/ciqyqZd9rDg

#karnavedha #hinduism #sanskar #indianhistory #sushruta

{SRC_A}

{credits('build_reels.py', 'A')}
{AI}""",
 "B": f"""In 1794, a London magazine printed how a craftsman near Pune rebuilt the nose of Cowasjee, a bullock driver for the British army. In 1814, a London surgeon copied it. Surgeons still call it the Indian method of rhinoplasty.
About 2,000 years ago, the Sushruta Samhita had already described how to rebuild a nose. That is why many call Sushruta the father of plastic surgery.

#sushruta #plasticsurgery #indianhistory #ancientindia #rhinoplasty

{SRC_B}

{credits('build_reels.py', 'B')}
{AI}""",
 "D": f"""Why do Hindu men wear earrings? Karna was born with his kundal. Ram and Krishna wore them. And the rules of Karnavedha, the ear-piercing sanskar, appear in a 2,000-year-old surgery book.
From Mohenjo-daro gold and Satavahana kundal, to the Karnavedha sanskar, to Sushruta, the surgeon tradition places in Kashi, whom many call the father of plastic surgery, and the nose operation near Pune that London read about in 1794 and copied.

Chapters:
0:00 Earrings only for girls?
0:38 The Warrior's Earrings (Karna)
2:19 Older Than History
3:22 Karnavedha: the ear-piercing sanskar
4:37 Sushruta, the Surgeon of Kashi
5:46 The Nose
6:41 1794: India to London
7:52 Today

Was your Karnavedha done as a baby? Tell us in the comments.

#karnavedha #sushruta #indianhistory

{SRC_D}

{credits('build_doc.py')}
{AI}""",
}
TAGS = {
 "A": "karnavedha, karnavedha sanskar, why hindu men wear earrings, why do indian men wear earrings, ear piercing in hinduism, significance of ear piercing in hinduism, ear piercing for men in hinduism, karna kavach kundal, sushruta samhita, 16 sanskar, indian history, hindu traditions",
 "B": "sushruta, sushruta plastic surgery, sushruta father of plastic surgery, father of plastic surgery, indian method of rhinoplasty, first plastic surgery in india, history of plastic surgery, ancient indian surgery, sushruta samhita, cowasjee, carpue, indian history",
 "D": "karnavedha, karnavedha sanskar, why hindu men wear earrings, why do indian men wear earrings, ear piercing in hinduism, significance of ear piercing in hinduism, karna kavach kundal, karna kavach kundal daan, sushruta, sushruta samhita, sushruta plastic surgery, father of plastic surgery, indian method of rhinoplasty, first plastic surgery in india, history of plastic surgery, satavahana, ajanta padmapani, 16 sanskar, indian history documentary",
}
TITLES = {"A": "Earrings Only for Girls? Why Hindu Men Wear Earrings | Karnavedha",
          "B": "London Copied India's Nose Surgery? | Sushruta Plastic Surgery",
          "D": "Why Hindu Men Wear Earrings: Karna's Kundal, Karnavedha & Sushruta's Plastic Surgery"}
LABEL = {"A": "Reel A (64.9s)", "B": "Reel B (58.7s)", "D": "Documentary (8:26) - thumbnail: out/THUMBNAIL_KUNDAL.jpg"}

md = ["# Karnavedha - YouTube metadata (v2, after review)\n"]
for k in "ABD":
    tags = TAGS[k]
    tl = len(tags) + 2 * sum(1 for t in tags.split(", ") if " " in t)
    md.append(f"## {LABEL[k]}\n\nTitle ({len(TITLES[k])} chars): {TITLES[k]}\n\n"
              f"Description ({len(DESC[k])} chars):\n```\n{DESC[k]}\n```\n\nTags (~{tl}/500): {tags}\n")
    print(k, "title", len(TITLES[k]), "desc", len(DESC[k]), "tags", tl)
md.append("""## Upload settings
- Altered or synthetic content: YES (AI voice + some AI illustrations, incl. a realistic depiction of the 1793 event).
- Upload Reel A first, Reel B 1-2 days later; then set Reel A's "Related video" = Reel B and paste Reel B's link in Reel A's description.
- Language: English. Category: Education. Made for kids: No.
""")
open("METADATA.md", "w", encoding="utf-8").write("\n".join(md))
