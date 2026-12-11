"""EP04 Part 2 - 8 Ways to Marry. One wall: the ladder of eight forms on the left, the map of India
in the middle, Raja Ravi Varma paintings hung by the stories they belong to. Calm pace."""
from engine import (HILITE, WHITE, BigText, Card, Film, GeoMap, PenMark, Print, Route, Stamp, StringLine, XMarker)

K = 40000
LX = -15500                                   # the ladder column
CW, CH = 4400, 1900
YS = [-9200 + i * 2400 for i in range(8)]     # card centres, 1 at top
FORMS = [("1  BRAHMA", "The father's gift to a learned man"), ("2  DAIVA", "Given to the priest of a sacrifice"),
         ("3  ARSHA", "A cow and a bull, a sacred gift"), ("4  PRAJAPATYA", "Walk the path of dharma together"),
         ("5  ASURA", "The groom pays for the bride"), ("6  GANDHARVA", "Two people choose each other"),
         ("7  RAKSHASA", "The bride is taken by force"), ("8  PAISHACHA", "Deceit. The worst of all")]
ACC = [(214, 168, 60)] * 4 + [(214, 120, 40), (226, 110, 150), (180, 30, 24), (110, 14, 12)]
LBL = dict(size=2.6, label_size=150)
GOLD = (246, 206, 110); PINK = (240, 120, 160)


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")
    cam, foc, shot, cue = film.cam, film.focus, film.shot, film.cue

    india = film.add(GeoMap(doc.map("india"), K, look="explainer"))
    hst, madra, kashi, vid = (india.place(n) for n in ("Hastinapura", "Madra", "Kashi", "Vidarbha"))

    # ============================================================ 1-3  the list
    MX, MY = LX, -13600
    ms = film.add(Print("P01", MX, MY, 6200, rot=-1.0, t_in=L(1) + 0.2,
                        label="MANU LAW COMMENTARY · PALM LEAF · 1407 CE", label_t=W(1, "Manusmriti")))
    film.add(BigText("2,000 YEARS AGO", MX, MY - 1650, 380, W(1, "two") - 0.1, rgb=GOLD, type_on=0.6))
    cards = []
    for i, ((title, line), y) in enumerate(zip(FORMS, YS)):
        cards.append(film.add(Card(LX, y, CW, CH, W(3, "eight") + 0.35 * i, title=title, lines=[line], accent=ACC[i],
                                   title_size=330, body_size=170)))
    film.add(BigText("MOST HONOURED", LX, YS[0] - 1300, 300, W(3, "honoured") - 0.1, rgb=GOLD))
    film.add(BigText("MOST SHAMEFUL", LX, YS[7] + 1650, 300, W(3, "shameful") - 0.1, rgb=(230, 90, 70)))

    shot(0.0, MX, MY - 500, 0.5)
    shot(W(1, "Manusmriti") + 0.3, MX, MY - 300, 0.58, rot=-0.5)
    shot(L(2) + 0.6, MX - 900, MY, 0.78, rot=-0.8)
    shot(E(2), MX + 900, MY + 100, 0.8, rot=-0.3)
    shot(W(3, "eight") + 0.3, LX, YS[1] - 300, 0.3, radius=6000, strength=0.3)
    shot(W(3, "shameful") + 0.2, LX, YS[6] + 300, 0.3, radius=6000, strength=0.3)
    shot(E(3) + 0.4, LX, YS[6] + 400, 0.31, radius=6000, strength=0.3)

    # ============================================================ 4-8  the four gifts
    top4 = (YS[0] + YS[3]) / 2
    film.add(PenMark("ellipse", LX, top4, CW + 1600, YS[3] - YS[0] + CH + 1400, t_in=W(4, "gifts") - 0.2, dur=0.7, width=30,
                     seed=3, rgb=GOLD, t_out=L(5) + 1.0))
    shot(L(4) + 0.4, LX, top4, 0.33, radius=4500, strength=0.45)
    shot(E(4), LX, top4 + 200, 0.34, radius=4500, strength=0.45)
    for k, line in enumerate((5, 6, 7, 8)):
        y = YS[k]
        shot(L(line) + 0.3, LX, y, 0.72, rot=-0.5 if k % 2 else 0.5)
        shot(E(line) - 0.1, LX + 250, y + 120, 0.76)
    film.add(PenMark("underline", LX, YS[3] + 380, 3600, 50, t_in=W(8, "dharma") - 0.3, dur=0.5, width=24, rgb=(160, 22, 20)))

    # ============================================================ 9-11  asura and Pandu
    low4 = (YS[4] + YS[7]) / 2
    shot(L(9) + 0.4, LX, low4, 0.33, radius=4500, strength=0.45)
    film.add(Stamp("PAID", LX + 1300, YS[4] - 150, size=300, rot=-10, t_in=W(10, "pays") - 0.05))
    shot(L(10) + 0.3, LX, YS[4], 0.72, rot=0.4)
    shot(E(10), LX + 300, YS[4], 0.76)
    film.add(XMarker(*hst, "HASTINAPURA", t_in=W(11, "Pandu"), side="right", **LBL))
    film.add(XMarker(*madra, "MADRA", t_in=W(11, "Madra") - 0.3, side="left", **LBL))
    film.add(Route(hst, madra, t_in=W(11, "paid"), dur=1.4, bend=0.2, width=50))
    mdx, mdy = madra[0] - 3500, madra[1] - 6500
    film.add(Print("P02", mdx, mdy, 2700, rot=1.5, t_in=W(11, "Madri") - 0.2, label="MADRI · RAJA RAVI VARMA PRINT", label_t=W(11, "Madri") + 0.2))
    film.add(StringLine(madra, (mdx, mdy + 1900), t_in=W(11, "Madri"), dur=0.7, sag=0.04, width=16))
    shot(L(11) + 0.5, (hst[0] + madra[0]) / 2, (hst[1] + madra[1]) / 2, 0.3, radius=7000, strength=0.3)
    shot(W(11, "Madri") + 0.4, mdx + 600, mdy + 300, 0.55)
    shot(E(11) + 0.2, mdx + 300, mdy + 500, 0.58)

    # ============================================================ 12-14  gandharva, Shakuntala
    PX = LX - 6200
    sk = film.add(Print("P03", PX, YS[5] - 300, 2600, rot=-1.6, t_in=W(13, "Dushyanta") - 0.3,
                        label="SHAKUNTALA · RAJA RAVI VARMA, 1898", label_t=W(13, "Shakuntala")))
    shot(L(12) + 0.4, LX, YS[5], 0.72, rot=-0.4)
    shot(E(12), LX + 200, YS[5], 0.75)
    film.add(StringLine((LX - CW / 2, YS[5]), (PX + 1300, YS[5] - 1800), t_in=W(13, "Dushyanta"), dur=0.6, sag=0.05, width=14))
    shot(W(13, "Dushyanta") + 0.3, PX + 1500, YS[5] - 300, 0.45)
    shot(E(13), PX, YS[5] - 200, 0.55, rot=-0.6)
    film.add(Stamp("LOVE MARRIAGE", PX, YS[5] + 900, size=260, rot=-8, rgb=(200, 40, 90), t_in=W(14, "love") - 0.05))
    shot(W(14, "love") + 0.3, PX, YS[5] + 600, 0.62, rot=-0.3)
    shot(E(14) + 0.4, PX + 200, YS[5] + 600, 0.6)

    # ============================================================ 15-17  rakshasa, Bhishma
    cx_, cy_ = LX - 6200, YS[7] + 2600
    film.add(Print("P04", cx_, cy_, 4200, rot=1.2, t_in=W(15, "force") - 0.3,
                   label="ARJUNA AND SUBHADRA LEAVE DWARKA · PRINT, c. 1895", label_t=W(15, "force") + 0.2))
    shot(L(15) + 0.3, LX, YS[6], 0.72, rot=0.5)
    shot(W(15, "force") + 0.2, (LX + cx_) / 2, (YS[6] + cy_) / 2, 0.4)
    shot(E(15) + 0.2, cx_, cy_, 0.6)
    film.add(XMarker(*kashi, "KASHI", t_in=W(16, "Kashi") - 0.3, side="right", **LBL))
    film.add(Route(hst, kashi, t_in=W(16, "rode"), dur=1.2, bend=0.18, width=50))
    film.add(Route(kashi, hst, t_in=W(16, "carried"), dur=1.2, bend=0.18, width=50, rgb=(220, 60, 50)))
    bx, by = kashi[0] + 7800, kashi[1] + 300
    bh = film.add(Print("P05", bx, by, 3000, rot=-1.2, t_in=W(16, "princesses") - 0.2,
                        label="BHISHMA · RAJA RAVI VARMA, 1907", label_t=W(16, "princesses") + 0.2))
    film.add(StringLine(kashi, (bx - 1500, by - 1500), t_in=W(16, "princesses"), dur=0.6, sag=0.04, width=14))
    shot(L(16) + 0.5, (hst[0] + kashi[0]) / 2, (hst[1] + kashi[1]) / 2, 0.32, radius=7000, strength=0.3)
    shot(W(16, "carried") + 0.3, (hst[0] + kashi[0]) / 2, (hst[1] + kashi[1]) / 2 + 300, 0.3, radius=7000, strength=0.3)
    shot(W(16, "princesses") + 0.4, bx - 1200, by, 0.42)
    film.add(Stamp("LAWFUL?", bx, by + 1100, size=320, rot=8, t_in=W(17, "lawful") - 0.05))
    shot(L(17) + 0.3, bx, by + 300, 0.62, rot=0.4)
    shot(E(17) + 0.3, bx, by + 600, 0.66)

    # ============================================================ 18  paishacha
    film.add(Stamp("FORBIDDEN", LX + 600, YS[7] + 150, size=300, rot=-7, t_in=W(18, "worst") - 0.05))
    shot(L(18) + 0.3, LX, YS[7], 0.74, rot=-0.6, strength=0.75)
    shot(E(18) + 0.3, LX + 200, YS[7] + 100, 0.8, strength=0.75)

    # ============================================================ 19-20  swayamvara, Damayanti
    sx, sy = bx - 1600, by + 7600
    dx_, dy_ = bx + 1700, by + 7600
    film.add(Print("P06", sx, sy, 2600, rot=1.4, t_in=W(19, "Swayamvara") - 0.3,
                   label="SITA'S SWAYAMVARA · RAJA RAVI VARMA", label_t=W(19, "chose") - 0.2))
    film.add(BigText("SWAYAMVARA", (sx + dx_) / 2, sy - 2600, 420, W(19, "Swayamvara"), rgb=GOLD, type_on=0.5))
    film.add(XMarker(*vid, "VIDARBHA", t_in=W(20, "Damayanti"), side="left", **LBL))
    film.add(Print("P07", dx_, dy_, 2600, rot=-1.4, t_in=W(20, "Damayanti") + 0.1,
                   label="DAMAYANTI · RAJA RAVI VARMA, 1899", label_t=W(20, "Nala")))
    film.add(StringLine(vid, (dx_ - 1300, dy_ - 1800), t_in=W(20, "Nala"), dur=0.8, sag=0.04, width=14))
    shot(L(19) + 0.4, (sx + dx_) / 2, sy - 800, 0.38)
    shot(W(19, "chose") + 0.2, sx, sy, 0.6, rot=0.5)
    shot(W(20, "Damayanti") + 0.4, dx_, dy_, 0.6, rot=-0.5)
    shot(W(20, "gods") + 0.2, dx_ + 100, dy_ - 400, 0.66)

    # ============================================================ 21-23  close
    allx = (cx_ - 1500 + dx_ + 1500) / 2
    shot(L(21) + 0.6, allx, 0, 0.13, radius=26000, strength=0.1)
    shot(E(21), allx, -300, 0.125, radius=26000, strength=0.1)
    film.add(PenMark("ellipse", LX, YS[0], CW + 1200, CH + 900, t_in=W(22, "father") - 0.2, dur=0.6, width=30, seed=9, rgb=GOLD))
    shot(W(22, "father") + 0.3, LX, YS[0], 0.6, rot=-0.4, strength=0.7)
    shot(E(22) + 0.2, LX + 200, YS[0], 0.64, strength=0.7)
    GX, GY = 0, -15500
    film.add(BigText("GOTRA", GX - 2600, GY, 900, W(23, "Gotra") - 0.05, rgb=WHITE, hit=0.5))
    film.add(BigText("CASTE", GX + 2600, GY, 900, W(23, "caste") - 0.05, rgb=(230, 80, 60), hit=0.5))
    film.add(BigText("TWO WORDS", GX, GY - 200, 520, L(23) + 0.5, t_out=W(23, "Gotra") - 0.2, rgb=GOLD, type_on=0.6))
    film.add(BigText("PART 3", GX, GY + 1500, 360, E(23) + 0.6, rgb=GOLD, type_on=0.5))
    shot(L(23) + 0.6, GX, GY + 300, 0.36, rot=0.3)
    shot(W(23, "Gotra"), GX, GY + 200, 0.44)
    shot(film.duration, GX, GY + 400, 0.4)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 1.0, 2.5
    return film
