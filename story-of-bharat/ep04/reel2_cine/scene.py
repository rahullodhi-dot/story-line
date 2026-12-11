"""EP04 Reel 2 - Arjuna married his cousin. Cinematic wall, vertical 1080x1920."""
from engine import WHITE, BigText, Card, Film, GeoMap, PenMark, Print, RegionFill, Stamp, StringLine

K = 40000
TX = -17000                  # family-tree cluster centre x
C1, C2 = TX - 2450, TX + 2450
CW, CH = 4600, 1750
GOLD = (246, 206, 110); RED = (200, 40, 30)
NORTH = ["Haryana", "Punjab", "Delhi", "Uttar Pradesh", "Rajasthan", "Himachal Pradesh", "Uttarakhand", "Chandigarh"]
SOUTH = ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Telangana"]


def card(film, x, y, t, title, line, acc):
    return film.add(Card(x, y, CW, CH, t, title=title, lines=[line], accent=acc, title_size=520, body_size=300))


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")
    shot = film.shot
    india = film.add(GeoMap(doc.map("india"), K, look="explainer"))
    delhi, south = india.place("Delhi"), india.place("South")

    # ---------------- 1 hook: Arjuna and Subhadra, COUSIN
    PX, PY = TX, -13800
    film.add(Print("P01", PX, PY, 4300, rot=-1.2, t_in=0.0, label="ARJUNA AND SUBHADRA · AFTER R. VARMA", label_t=W(1, "Mahabharata")))
    film.add(BigText("ARJUNA", PX, PY - 3900, 900, 0.3, rgb=GOLD, hit=0.4))
    film.add(Stamp("COUSIN", PX + 300, PY + 1600, size=520, rot=-9, t_in=W(1, "cousin") - 0.05))
    shot(0.0, PX, PY - 1200, 0.68)
    shot(W(1, "cousin") + 0.2, PX, PY + 300, 0.72, rot=-0.6)

    # ---------------- 2 family tree: Kunti - Vasudeva (siblings) -> Arjuna, Subhadra
    y1, y2 = -6200, -2600
    card(film, C1, y1, L(2) + 0.1, "KUNTI", "Arjuna's mother", (214, 168, 60))
    card(film, C2, y1, L(2) + 0.6, "VASUDEVA", "Her brother", (214, 120, 40))
    film.add(StringLine((C1 + CW / 2, y1), (C2 - CW / 2, y1), t_in=L(2) + 0.7, dur=0.5, sag=0.02, width=14, persist=True))
    card(film, C1, y2, W(2, "daughter") - 0.6, "ARJUNA", "Her son", (214, 168, 60))
    card(film, C2, y2, W(2, "daughter"), "SUBHADRA", "His daughter", (226, 110, 150))
    film.add(StringLine((C1, y1 + CH / 2), (C1, y2 - CH / 2), t_in=W(2, "daughter") - 0.5, dur=0.4, sag=0.0, width=12, persist=True))
    film.add(StringLine((C2, y1 + CH / 2), (C2, y2 - CH / 2), t_in=W(2, "daughter"), dur=0.4, sag=0.0, width=12, persist=True))
    film.add(StringLine((C1 + CW / 2, y2 + 200), (C2 - CW / 2, y2 + 200), t_in=E(2) - 0.2, dur=0.5, sag=0.06, width=22, persist=True))
    shot(L(2) + 0.4, TX, (y1 + y2) / 2, 0.36, radius=7000, strength=0.3)
    shot(E(2) + 0.2, TX, (y1 + y2) / 2 + 200, 0.365, radius=7000, strength=0.3)

    # ---------------- 3 Krishna's son: Rukmini - Rukmi -> Pradyumna, Rukmavati
    y3, y4 = 1600, 5200
    card(film, C1, y3, W(3, "Krishna") - 0.1, "RUKMINI", "Krishna's wife", (214, 168, 60))
    card(film, C2, y3, W(3, "Krishna") + 0.3, "RUKMI", "Her brother", (214, 120, 40))
    card(film, C1, y4, W(3, "son") - 0.1, "PRADYUMNA", "Krishna's son", (214, 168, 60))
    card(film, C2, y4, W(3, "same") - 0.3, "RUKMAVATI", "Rukmi's daughter", (226, 110, 150))
    film.add(StringLine((C1 + CW / 2, y4 + 200), (C2 - CW / 2, y4 + 200), t_in=W(3, "same"), dur=0.5, sag=0.06, width=22, persist=True))
    film.add(Stamp("SAME MATCH", TX, y4 + 1500, size=360, rot=6, t_in=W(3, "same") + 0.3))
    shot(L(3) + 0.3, TX, (y3 + y4) / 2, 0.36, radius=7000, strength=0.3)
    shot(E(3) + 0.2, TX, (y3 + y4) / 2 + 400, 0.365, radius=7000, strength=0.3)

    # ---------------- 4-5 the map: North red SCANDAL, South gold PERFECT MATCH
    film.add(RegionFill(india, NORTH, (186, 52, 40), W(4, "North") - 0.1, alpha=0.9))
    film.add(Stamp("SCANDAL", delhi[0] + 300, delhi[1] + 600, size=800, rot=-8, t_in=W(4, "scandal") - 0.05))
    film.add(RegionFill(india, SOUTH, (222, 176, 52), W(5, "Tamil") - 0.1, alpha=0.9))
    film.add(Stamp("PERFECT MATCH", south[0], south[1] + 300, size=700, rot=7, rgb=(150, 110, 10), t_in=W(5, "perfect") - 0.05))
    shot(L(4) + 0.4, delhi[0], delhi[1] + 300, 0.42, radius=6000, strength=0.3)
    shot(E(4) + 0.2, delhi[0], delhi[1] + 500, 0.44, radius=6000, strength=0.3)
    shot(W(5, "Tamil") + 0.3, south[0], south[1] - 300, 0.42, radius=6000, strength=0.3)
    shot(E(5) + 0.2, south[0], south[1], 0.44, radius=6000, strength=0.3)

    # ---------------- 6 same country, opposite rules: whole map
    film.add(BigText("SAME COUNTRY.", 0, -10900, 1150, W(6, "country"), rgb=WHITE))
    film.add(BigText("OPPOSITE RULES.", 0, -9400, 1150, W(6, "Opposite"), rgb=GOLD))
    shot(L(6) + 0.5, 0, -2500, 0.24, radius=22000, strength=0.1)
    shot(E(6) + 0.2, 0, -2700, 0.235, radius=22000, strength=0.1)

    # ---------------- 7-8 GOTRA, same gotra = brother and sister
    GX, GY = 0, -18500
    film.add(BigText("ONE WORD", GX, GY - 4300, 700, W(7, "one") - 0.1, rgb=WHITE))
    film.add(BigText("GOTRA", GX, GY - 2600, 1300, W(7, "Gotra") - 0.05, rgb=GOLD, hit=0.5))
    film.add(Card(GX, GY, 5200, 1500, L(8) + 0.2, title="YOU", lines=["Gotra: Kashyap"], accent=(214, 168, 60), title_size=360, body_size=240))
    film.add(Card(GX, GY + 2100, 5200, 1500, L(8) + 0.6, title="HER", lines=["Gotra: Kashyap"], accent=(226, 110, 150), title_size=360, body_size=240))
    film.add(Stamp("BROTHER & SISTER", GX, GY + 1050, size=360, rot=-7, t_in=W(8, "brother") - 0.05))
    shot(W(7, "one") - 0.2, GX, GY - 3000, 0.55)
    shot(E(7) + 0.2, GX, GY - 1900, 0.56)
    shot(L(8) + 0.4, GX, GY + 900, 0.6)
    shot(E(8) + 0.2, GX, GY + 1000, 0.62)

    # ---------------- 9 different line: back to the tree, IDEAL BRIDE on Subhadra
    film.add(PenMark("ellipse", C1, (y1 + y2) / 2, CW + 900, y2 - y1 + CH + 900, t_in=W(9, "different") - 0.2, dur=0.6, width=30, seed=3, rgb=GOLD))
    film.add(PenMark("ellipse", C2, (y1 + y2) / 2, CW + 900, y2 - y1 + CH + 900, t_in=W(9, "different") + 0.3, dur=0.6, width=30, seed=4, rgb=(240, 120, 160)))
    film.add(Stamp("IDEAL BRIDE", C2, y2 + 1200, size=380, rot=-8, rgb=(200, 40, 90), t_in=W(9, "ideal") - 0.05))
    shot(L(9) + 0.5, TX, (y1 + y2) / 2, 0.36, radius=7000, strength=0.3)
    shot(W(9, "ideal") - 0.3, C2, y2 + 600, 0.55)
    shot(E(9) + 0.2, C2, y2 + 700, 0.57)

    # ---------------- 10 yes or no
    film.add(BigText("YES", TX - 2600, -8400, 1100, W(10, "yes"), rgb=GOLD, hit=0.3))
    film.add(BigText("NO?", TX + 2600, -8400, 1100, W(10, "no") , rgb=(230, 80, 60), hit=0.3))
    shot(L(10) + 0.4, TX, -9000, 0.42)
    shot(W(10, "Comment"), TX, -6000, 0.3, radius=9000, strength=0.2)
    shot(film.duration, TX, -5500, 0.27, radius=9000, strength=0.15)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 0.3, 1.2
    return film
