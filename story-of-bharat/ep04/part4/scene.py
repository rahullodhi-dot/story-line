"""EP04 Part 4 - Love or pressure? Modern India. Also the ending of the joined film (pays off Part 1's question)."""
from engine import (WHITE, BigText, Card, Counter, Film, GeoMap, MapPin, PaperDoc, PenMark, Print, RegionFill, Route,
                    Stamp, StringLine, XMarker)

GOLD = (246, 206, 110); PINK = (240, 120, 160); REDT = (230, 80, 60)
AMBER = (214, 168, 60); ROSE = (226, 110, 150); REDC = (180, 30, 24); TEAL = (90, 160, 170)
NORTH = ["Haryana", "Punjab", "Delhi", "Uttar Pradesh", "Rajasthan", "Himachal Pradesh", "Uttarakhand", "Chandigarh"]


def card(film, x, y, t, title, lines, acc, w=4400, h=1700, ts=380, bs=240, t_out=None):
    return film.add(Card(x, y, w, h, t, title=title, lines=lines, accent=acc, title_size=ts, body_size=bs, t_out=t_out))


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    res = doc.res()
    film = Film(doc.duration, fps=30, look="wall")
    shot = film.shot
    india = film.add(GeoMap(doc.map("india"), 40000, origin=(0, 9000), look="explainer"))
    world = film.add(GeoMap(doc.map("world"), 6500, origin=(36000, 6000), look="explainer"))
    har = india.place("Haryana")

    # ============================================================ 1-5  the law
    AX = -24000
    card(film, AX - 2800, -14000, L(1) + 0.3, "HINDU WIFE", ["Before 1955"], ROSE)
    card(film, AX + 2800, -14000, W(1, "husband", 1) - 0.3, "HUSBAND", ["Another wife: legal"], AMBER)
    film.add(Stamp("NO DIVORCE", AX - 2800, -13000, size=360, rot=-8, t_in=W(1, "divorce") - 0.05))
    film.add(BigText("BEFORE 1955", AX, -16300, 600, 0.4, rgb=GOLD))
    shot(0.0, AX, -15000, 0.36)
    shot(W(1, "divorce") + 0.2, AX - 1200, -14000, 0.38)
    shot(E(1) + 0.2, AX + 300, -14200, 0.35)
    film.add(BigText("1955", AX, -9600, 1900, W(2, "single") - 0.1, rgb=GOLD, hit=0.5))
    shot(L(2) + 0.4, AX, -10300, 0.36)
    shot(E(2) + 0.2, AX, -10100, 0.37)
    DY = -3200
    hma = film.add(PaperDoc(AX - 2600, DY, 3800, 5000, rot=-1.0, t_in=L(3) + 0.2, rows=14, sentence_row=5, sentence_size=115,
                            header=(("THE HINDU MARRIAGE ACT, 1955", 150, "serif"), ("SECTION 13  ·  DIVORCE", 90, "mono")),
                            sentence="Any marriage solemnised, whether before or after the commencement of this Act, may, on a petition presented by either the husband or the wife, be dissolved by a decree of divorce"))
    for k, ((hx, hy), hw) in enumerate(hma.phrase_spans(res, "either the husband or the wife,")):
        film.add(PenMark("highlight", hx, hy - 30, hw + 60, 0, t_in=W(3, "both") - 0.2 + 0.3 * k, dur=0.4, width=150, rot=-1.0, seed=3 + k))
    card(film, AX + 2900, DY - 600, W(3, "one") - 0.2, "ONE HUSBAND", ["ONE WIFE"], AMBER, w=4400, h=1900, ts=400, bs=330)
    shot(L(3) + 0.4, AX - 1200, DY, 0.36, rot=-0.3)
    shot(W(3, "one") + 0.2, AX + 900, DY - 500, 0.38)
    shot(E(3) + 0.2, AX + 400, DY - 300, 0.36)
    film.add(PaperDoc(AX, 4200, 4200, 4200, rot=1.2, t_in=W(4, "dowry") - 0.5, rows=11, sentence_row=4, sentence_size=150,
                      header=(("THE DOWRY PROHIBITION ACT, 1961", 150, "serif"), ("ACT No. 28 OF 1961", 90, "mono")),
                      sentence="An Act to prohibit the giving or taking of dowry."))
    film.add(Stamp("CRIME", AX + 300, 5300, size=520, rot=-9, t_in=W(4, "crime") - 0.05))
    shot(L(4) + 0.4, AX, 2800, 0.42, rot=0.4)
    shot(W(4, "crime") + 0.2, AX, 4300, 0.45)
    film.add(BigText("FAMILIES CHANGED SLOWLY", AX, 7800, 520, W(5, "families") - 0.1, rgb=WHITE, type_on=0.7))
    shot(L(5) + 0.5, AX, -3500, 0.18, radius=14000, strength=0.15)
    shot(W(5, "families") + 0.3, AX, 1500, 0.22, radius=12000, strength=0.15)

    # ============================================================ 6-9  the ads
    BX, BY = -5000, -16500
    film.add(BigText("NOT PARLIAMENT", BX, BY - 3200, 560, L(6) + 0.3, rgb=WHITE, t_out=W(6, "newspaper") - 0.2))
    film.add(BigText("THE NEWSPAPER", BX, BY - 3200, 760, W(6, "newspaper") - 0.05, rgb=GOLD, hit=0.3))
    shot(L(6) + 0.5, BX, BY - 2600, 0.42)
    shot(E(6) + 0.2, BX, BY - 2500, 0.43)
    film.add(BigText("MATRIMONIALS", BX, BY - 1800, 420, W(7, "matrimonial") - 0.1, rgb=WHITE))
    grid = [("CASTE", -2700, 0), ("HEIGHT", 2700, 0), ("SALARY", -2700, 2000), ("SKIN COLOUR", 2700, 2000)]
    for nm, dx, dy in grid:
        word = nm.split()[0].capitalize() if nm != "SKIN COLOUR" else "skin"
        card(film, BX + dx, BY + dy, W(7, word) - 0.15, nm, [], AMBER if nm != "SKIN COLOUR" else REDC, w=4800, h=1500, ts=420)
    shot(L(7) + 0.4, BX, BY - 600, 0.4)
    shot(W(7, "skin") + 0.3, BX, BY + 500, 0.38)
    PX = BX + 10500
    film.add(BigText("1997", PX, BY - 1600, 1300, W(8, "ninety") - 0.1, rgb=GOLD, hit=0.3))
    card(film, PX, BY + 900, W(8, "online") - 0.1, "ONLINE", ["Millions search", "on their phones"], TEAL, w=5000, h=2400, ts=440, bs=270)
    shot(L(8) + 0.4, PX, BY - 500, 0.36, rot=0.4)
    shot(W(8, "millions") + 0.2, PX, BY - 100, 0.37)
    QY = BY + 5600
    film.add(BigText("THE OLD QUESTIONS", BX + 5000, QY - 1800, 460, W(9, "questions") - 0.2, rgb=WHITE))
    for i, (nm, wd) in enumerate((("CASTE", "Caste"), ("GOTRA", "Gotra"), ("HOROSCOPE", "Horoscope"))):
        card(film, BX + 5000 + (i - 1) * 5200, QY, W(9, wd) - 0.15, nm, ["3,000 years old"], REDC, w=4800, h=1700, ts=420, bs=240)
    film.add(PenMark("ellipse", BX + 5000, QY, 16000, 3200, t_in=W(9, "Horoscope") + 0.4, dur=0.7, width=30, seed=8, rgb=GOLD))
    shot(L(9) + 0.4, (BX + PX) / 2, BY + 1000, 0.25, radius=9000, strength=0.15)
    shot(W(9, "Caste") + 0.1, BX + 5000, QY - 300, 0.28, radius=9000, strength=0.2)
    shot(E(9) + 0.3, BX + 5000, QY - 200, 0.285, radius=9000, strength=0.2)

    # ============================================================ 10-12  arranged-love
    CX, CY = 20500, -16000
    film.add(BigText("SOMETHING NEW", CX, CY - 3000, 700, L(10) + 0.3, rgb=WHITE, t_out=W(10, "arranged") - 0.3))
    film.add(BigText("ARRANGED", CX - 2600, CY - 3000, 820, W(10, "arranged") - 0.1, rgb=GOLD))
    film.add(BigText("+ LOVE", CX + 3500, CY - 3000, 820, W(10, "love") - 0.05, rgb=PINK, hit=0.3))
    shot(L(10) + 0.4, CX, CY - 2600, 0.4)
    shot(E(10) + 0.2, CX, CY - 2400, 0.42)
    steps = [("PARENTS", "introduce", "introduce"), ("THE COUPLE", "decides", "decides"), ("BOTH SIDES", "say yes", "yes")]
    for i, (a, b, wd) in enumerate(steps):
        card(film, CX + (i - 1) * 5000, CY, W(11, wd) - 0.3, a, [b], [AMBER, ROSE, TEAL][i], w=4400, h=1800, ts=400, bs=280)
    for i in range(2):
        film.add(Route((CX + (i - 1) * 5000 + 2250, CY), (CX + i * 5000 - 2250, CY), t_in=W(11, steps[i + 1][2]) - 0.5, dur=0.4, bend=-0.3, width=30, sfx=False))
    shot(L(11) - 0.2, CX, CY - 900, 0.27)
    shot(W(11, "decides"), CX, CY - 800, 0.27)
    shot(E(11) + 0.2, CX, CY - 600, 0.28)
    film.add(Counter(CX, CY + 4200, 900, 10, W(12, "fewer") - 0.1, dur=1.0, prefix="1 IN ", caption="CHOOSE ENTIRELY ON THEIR OWN (SURVEYS)", rgb=GOLD))
    film.add(BigText("FEWER THAN", CX, CY + 2600, 420, W(12, "fewer") - 0.2, rgb=WHITE))
    shot(L(12) + 0.4, CX, CY + 3200, 0.4)
    shot(E(12) + 0.3, CX, CY + 3600, 0.42)

    # ============================================================ 13-15  danger, khaps, the court
    film.add(RegionFill(india, NORTH, (130, 40, 34), W(13, "dangerous") - 0.4, alpha=0.85))
    film.add(BigText("DANGEROUS", 1500, 600, 760, W(13, "dangerous") - 0.05, rgb=REDT, hit=0.3))
    shot(L(13) + 0.5, 1500, 7000, 0.22, radius=12000, strength=0.15)
    shot(E(13) + 0.2, 1000, 5000, 0.26, radius=10000, strength=0.2)
    film.add(XMarker(*har, "HARYANA", t_in=W(14, "villages") - 0.2, side="left", size=2.6, label_size=150))
    KX, KY = -14800, 4200
    card(film, KX, KY, W(14, "khaps") - 0.2, "KHAP PANCHAYATS", ["Village councils"], REDC, w=5600, h=2000, ts=420, bs=280)
    film.add(StringLine(har, (KX + 2800, KY), t_in=W(14, "khaps"), dur=0.7, sag=0.04, width=14))
    film.add(Stamp("PUNISHED", KX, KY + 1500, size=420, rot=-8, t_in=W(14, "punished") - 0.05))
    shot(L(14) + 0.4, (har[0] + KX) / 2, KY - 200, 0.3, radius=9000, strength=0.2)
    shot(W(14, "punished") + 0.2, KX, KY + 600, 0.42)
    shot(E(14) + 0.2, KX + 300, KY + 700, 0.43)
    SX, SY = 19500, 6500
    film.add(BigText("2018", SX, SY - 3000, 1100, W(15, "eighteen") - 0.1, rgb=GOLD, hit=0.3))
    card(film, SX, SY, W(15, "Supreme") - 0.1, "SUPREME COURT OF INDIA", ["Two adults choose.", "No council can stop them."], TEAL, w=7200, h=2800, ts=420, bs=300)
    film.add(Stamp("ADULTS DECIDE", SX + 400, SY + 2100, size=440, rot=-6, rgb=(40, 110, 60), t_in=W(15, "stop") - 0.05))
    shot(L(15) + 0.4, SX, SY - 2500, 0.42)
    shot(W(15, "Supreme") + 0.3, SX, SY - 300, 0.4, rot=0.3)
    shot(W(15, "stop") + 0.2, SX, SY + 800, 0.4)
    shot(E(15) + 0.4, SX, SY + 900, 0.41)

    # ============================================================ 16-20  the answer
    WX, WY = 36000, 6000
    ind = world.w((0.6799 * 0.9659, -0.1222))     # 79E 22N in the world map's projection
    film.add(BigText("WHERE WE BEGAN", WX + 2500, WY - 6200, 640, L(16) + 0.3, rgb=WHITE, type_on=0.6))
    shot(L(16) + 0.4, WX + 2500, WY - 2500, 0.2, radius=14000, strength=0.15)
    film.add(MapPin(*ind, label="INDIA", t_in=W(17, "India") - 0.1))
    LY = WY + 8300
    card(film, WX + 2500 - 3600, LY, W(17, "love") - 0.1, "LOVE", [], ROSE, w=5200, h=1700, ts=560)
    card(film, WX + 2500 + 3600, LY, W(17, "pressure") - 0.1, "PRESSURE", [], REDC, w=5200, h=1700, ts=560)
    shot(W(17, "divorce"), ind[0], ind[1] + 1500, 0.3, radius=9000, strength=0.2)
    shot(W(17, "love") + 0.1, WX + 2500, LY - 1400, 0.3)
    shot(E(17) + 0.2, WX + 2500, LY - 1000, 0.3)
    film.add(Stamp("BOTH", WX + 2500, LY + 50, size=700, rot=-6, rgb=(200, 150, 20), t_in=W(18, "both") - 0.05))
    shot(L(18) + 0.3, WX + 2500, LY, 0.31)
    shot(E(18) + 0.3, WX + 2500, LY - 100, 0.32)
    FX, FY = WX - 1000, -9600
    film.add(Print("P01", FX, FY, 3100, rot=-1.4, t_in=W(19, "families") - 0.4, label="THERE COMES PAPA · RAVI VARMA, 1893", label_t=W(19, "families")))
    film.add(BigText("FAMILIES STAND BEHIND", FX, FY - 3300, 420, W(19, "stand") - 0.2, rgb=GOLD))
    shot(L(19) + 0.4, FX, FY - 600, 0.45, rot=-0.4)
    shot(E(19) + 0.2, FX, FY - 900, 0.46)
    RX = FX + 6600
    film.add(Print("P02", RX, FY, 3100, rot=1.4, t_in=L(20) + 0.2, label="REVERIE · RAVI VARMA, 1900", label_t=W(20, "leaving")))
    film.add(BigText("OR NO WAY OUT?", RX, FY - 3300, 420, W(20, "harder") - 0.2, rgb=REDT))
    shot(L(20) + 0.4, RX, FY - 600, 0.45, rot=0.4)
    shot(E(20) + 0.3, (FX + RX) / 2, FY - 900, 0.34)

    # ============================================================ 21-23  the promise
    GX, GY = WX + 1000, 21500
    film.add(Print("P03", GX - 3400, GY, 5000, rot=-0.8, t_in=L(21) + 0.2, label="A FIRE RITUAL (HAVAN)", label_t=W(21, "fire")))
    film.add(BigText("7 STEPS · 7 VOWS", GX - 3400, GY - 3200, 560, W(21, "Seven") - 0.1, rgb=GOLD))
    shot(L(21) + 0.5, GX - 3400, GY - 800, 0.42, rot=-0.4)
    shot(E(21) + 0.2, GX - 3400, GY - 1000, 0.43)
    film.add(Print("P04", GX + 3600, GY, 5000, rot=1.0, t_in=L(22) + 0.2, label="SHIVA AND PARVATI'S WEDDING · 19TH CENTURY", label_t=W(22, "promise")))
    film.add(BigText("WHO MAKES THE PROMISE?", GX + 3600, GY - 3200, 480, W(22, "who") - 0.1, rgb=WHITE))
    shot(L(22) + 0.4, GX + 3600, GY - 800, 0.42, rot=0.4)
    shot(E(22) + 0.2, GX, GY - 1200, 0.3)
    film.add(BigText("THE TWO PEOPLE WHO KEEP IT", GX, GY + 4300, 640, W(23, "two") - 0.1, rgb=GOLD, type_on=0.8))
    shot(L(23) + 0.4, GX, GY + 1600, 0.3)
    shot(E(23) + 0.2, GX, GY + 2200, 0.32)
    shot(film.duration, 12000, 2000, 0.055, radius=60000, strength=0.0)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 0.8, 3.0
    return film
