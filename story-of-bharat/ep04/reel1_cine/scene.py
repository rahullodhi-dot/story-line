"""EP04 Reel - 8 Ways to Marry, cinematic wall, vertical 1080x1920. Same board as Part 2."""
from engine import WHITE, BigText, Card, Film, GeoMap, PenMark, Print, Route, Stamp, StringLine, XMarker

K = 40000
LX = -15500
CW, CH = 4400, 1900
YS = [-9200 + i * 2400 for i in range(8)]
FORMS = [("1  BRAHMA", "The father's gift"), ("2  DAIVA", "Given to a priest"), ("3  ARSHA", "A cow and a bull"),
         ("4  PRAJAPATYA", "Dharma together"), ("5  ASURA", "The groom pays"), ("6  GANDHARVA", "Love marriage"),
         ("7  RAKSHASA", "Taken by force"), ("8  PAISHACHA", "Forbidden")]
ACC = [(214, 168, 60)] * 4 + [(214, 120, 40), (226, 110, 150), (180, 30, 24), (110, 14, 12)]
GOLD = (246, 206, 110)
LBL = dict(size=3.0, label_size=170)


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")
    shot = film.shot
    india = film.add(GeoMap(doc.map("india"), K, look="explainer"))
    vid, dwk = india.place("Vidarbha"), india.place("Dwarka")

    # ---------------- 1 hook: the Rukmini Haran print, 8 WAYS, KIDNAPPING
    RX, RY = -5500, -13400
    film.add(Print("P08", RX, RY, 4400, rot=-1.2, t_in=0.0, label="KRISHNA TAKES RUKMINI · PRINT, c. 1895", label_t=L(8) + 0.5))
    film.add(BigText("8 WAYS", RX, RY - 3400, 1000, 0.3, rgb=GOLD, hit=0.4))
    film.add(BigText("TO MARRY", RX, RY - 2450, 560, 0.8, rgb=WHITE))
    film.add(Stamp("KIDNAPPING", RX, RY + 400, size=480, rot=-9, t_in=W(1, "kidnapping") - 0.05))
    shot(0.0, RX, RY - 1300, 0.7)
    shot(W(1, "kidnapping") + 0.2, RX, RY - 700, 0.7, rot=-0.6)
    shot(E(1) + 0.2, RX, RY - 600, 0.72, rot=-0.8)

    # ---------------- 2 the ladder
    for i, ((title, line), y) in enumerate(zip(FORMS, YS)):
        film.add(Card(LX, y, CW, CH, L(2) + 0.2 + 0.22 * i, title=title, lines=[line], accent=ACC[i], title_size=380, body_size=230))
    film.add(BigText("MOST RESPECTED", LX, YS[0] - 1350, 330, W(2, "respected") - 0.1, rgb=GOLD))
    film.add(BigText("MOST FORBIDDEN", LX, YS[7] + 1700, 330, W(2, "forbidden") - 0.1, rgb=(230, 90, 70)))
    shot(L(2) + 0.6, LX, YS[2], 0.4, radius=7000, strength=0.25)
    shot(E(2) + 0.2, LX, YS[5], 0.4, radius=7000, strength=0.25)

    # ---------------- 3-4 the gifts
    shot(L(3) + 0.3, LX, YS[0], 0.8, rot=0.4)
    shot(E(3), LX, YS[0] + 150, 0.82)
    shot(W(4, "Two") + 0.3, LX, YS[1], 0.8, rot=-0.4)
    shot(W(4, "cattle") - 0.2, LX, YS[2], 0.8, rot=0.3)
    shot(W(4, "dharma") - 0.3, LX, YS[3], 0.8, rot=-0.3)
    shot(E(4) + 0.1, LX, YS[3] + 100, 0.82)

    # ---------------- 5 asura
    film.add(Stamp("PAID", LX + 1300, YS[4] - 100, size=340, rot=-10, t_in=W(5, "pays") - 0.05))
    shot(L(5) + 0.3, LX, YS[4], 0.8, rot=0.4)
    shot(E(5), LX + 150, YS[4] + 100, 0.84)

    # ---------------- 6 gandharva -> Shakuntala
    PX = LX - 6200
    film.add(Print("P03", PX, YS[5] - 300, 2600, rot=-1.6, t_in=W(6, "love") - 0.6, label="SHAKUNTALA · RAVI VARMA, 1898", label_t=W(6, "love")))
    film.add(Stamp("LOVE MARRIAGE", PX, YS[5] + 1100, size=300, rot=-8, rgb=(200, 40, 90), t_in=W(6, "love") + 0.5))
    shot(L(6) + 0.3, LX, YS[5], 0.8, rot=-0.4)
    shot(W(6, "secret"), LX - 800, YS[5], 0.7)
    shot(W(6, "love") + 0.2, PX, YS[5] + 200, 0.62, rot=-0.5)
    shot(E(6) + 0.2, PX, YS[5] + 400, 0.64)

    # ---------------- 7 rakshasa
    cx_, cy_ = LX - 6200, YS[7] + 2600
    film.add(Print("P04", cx_, cy_, 4200, rot=1.2, t_in=W(7, "carried") - 0.3, label="ARJUNA AND SUBHADRA · PRINT, c. 1895", label_t=W(7, "force")))
    shot(L(7) + 0.3, LX, YS[6], 0.8, rot=0.5)
    shot(W(7, "carried") + 0.2, cx_, cy_ - 300, 0.72)
    shot(E(7) + 0.2, cx_, cy_, 0.76)

    # ---------------- 8 Krishna and Rukmini: map route Vidarbha -> Dwarka, back to the print
    film.add(XMarker(*vid, "VIDARBHA", t_in=L(8) + 0.3, side="left", **LBL))
    film.add(XMarker(*dwk, "DWARKA", t_in=L(8) + 0.9, side="right", **LBL))
    film.add(Route(vid, dwk, t_in=L(8) + 1.0, dur=1.3, bend=0.2, width=60, rgb=(230, 70, 50)))
    film.add(BigText("SHE WROTE TO HIM", RX, RY + 3100, 360, W(8, "written") - 0.1, rgb=GOLD, type_on=0.5))
    mx, my = (vid[0] + dwk[0]) / 2, (vid[1] + dwk[1]) / 2
    shot(L(8) + 0.5, mx, my, 0.42, radius=6000, strength=0.25)
    shot(W(8, "Rukmini") + 0.3, mx, my + 100, 0.44, radius=6000, strength=0.25)
    shot(W(8, "written") - 0.3, RX, RY + 900, 0.6, rot=0.5)
    shot(E(8) + 0.2, RX, RY + 1300, 0.62)

    # ---------------- 9 paishacha
    film.add(Stamp("FORBIDDEN", LX + 600, YS[7] + 150, size=340, rot=-7, t_in=W(9, "forbade") - 0.05))
    shot(L(9) + 0.4, LX, YS[7], 0.8, rot=-0.5, strength=0.75)
    shot(E(9) + 0.2, LX + 150, YS[7] + 100, 0.84, strength=0.75)

    # ---------------- 10 which one?
    film.add(BigText("WHICH ONE", LX, YS[0] - 3400, 700, L(10) + 0.3, rgb=WHITE))
    film.add(BigText("DID YOUR GRANDPARENTS HAVE?", LX, YS[0] - 2600, 300, L(10) + 0.8, rgb=GOLD))
    film.add(PenMark("ellipse", LX, YS[0], CW + 1200, CH + 900, t_in=W(10, "grandparents"), dur=0.6, width=34, seed=9, rgb=GOLD))
    shot(L(10) + 0.5, LX, YS[0] - 1400, 0.5)
    shot(W(10, "Comment"), LX, YS[2], 0.34, radius=9000, strength=0.2)
    shot(film.duration, LX, YS[3], 0.3, radius=9000, strength=0.15)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 0.3, 1.2
    return film
