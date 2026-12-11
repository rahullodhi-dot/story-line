"""EP04 Part 3 - Gotra and Caste: the two invisible rules. Cinematic wall, 16:9, calm pace.
Board: strangers cluster (left), sages (top), India map (centre, cropped below Kashmir), south/law (right),
Kerala/Meghalaya (around the map), caste (bottom)."""
from engine import (HILITE, WHITE, BigText, Card, Counter, Film, GeoMap, PaperDoc, PenMark, Print, RegionFill, Route,
                    Stamp, StringLine, XMarker)

K = 40000
GOLD = (246, 206, 110); PINK = (226, 110, 150); AMBER = (214, 168, 60); ORNG = (214, 120, 40); REDC = (180, 30, 24)
NORTH = ["Haryana", "Punjab", "Delhi", "Uttar Pradesh", "Rajasthan", "Himachal Pradesh", "Uttarakhand", "Chandigarh"]
SOUTH = ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Telangana"]
LBL = dict(size=2.6, label_size=150)


def card(film, x, y, t, title, lines, acc, w=4400, h=1800, ts=360, bs=220, t_out=None):
    return film.add(Card(x, y, w, h, t, title=title, lines=lines, accent=acc, title_size=ts, body_size=bs, t_out=t_out))


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    res = doc.res()
    film = Film(doc.duration, fps=30, look="wall")
    shot = film.shot
    india = film.add(GeoMap(doc.map("india"), K, look="explainer"))
    har, south, ker, meg = (india.place(n) for n in ("Haryana", "South", "Kerala", "Meghalaya"))

    # ============================================================ 1-5  two strangers
    AX, AY = -22500, -4500
    him = (AX - 2600, AY); her = (AX + 2600, AY)
    card(film, *him, L(1) + 0.2, "HIM", ["A different city"], AMBER)
    card(film, *her, W(1, "Different") + 0.1, "HER", ["Never related"], PINK)
    film.add(StringLine((him[0] + 2200, AY), (her[0] - 2200, AY), t_in=W(1, "love") - 0.3, dur=0.6, sag=0.08, width=20, persist=True, t_out=W(2, "off") + 0.1))
    film.add(Stamp("WEDDING OFF", AX, AY + 1900, size=380, rot=-7, t_in=W(2, "off") - 0.05))
    film.add(BigText("WHAT IS YOUR GOTRA?", AX, AY - 3200, 560, W(3, "gotra") - 0.6, rgb=GOLD, type_on=0.6))
    film.add(Stamp("BROTHER & SISTER", AX, AY - 300, size=420, rot=6, t_in=W(4, "brother") - 0.05))
    shot(0.0, AX, AY, 0.38)
    shot(E(1), AX, AY + 200, 0.4, rot=-0.4)
    shot(W(2, "off") + 0.2, AX, AY + 700, 0.42, rot=0.4)
    shot(L(3) + 0.3, AX, AY - 1700, 0.42)
    shot(L(4) + 0.4, AX, AY - 500, 0.4, rot=-0.3)
    shot(E(4) + 0.2, AX, AY - 300, 0.41)
    RY = AY + 5600
    film.add(BigText("TWO INVISIBLE RULES", AX, RY - 2700, 560, W(5, "two") - 0.1, rgb=GOLD, type_on=0.6))
    card(film, AX - 3000, RY, W(5, "outside") - 0.3, "RULE 1", ["Marry OUTSIDE your gotra"], AMBER, w=5400, h=2200, ts=420, bs=280)
    card(film, AX + 3000, RY, W(5, "inside") - 0.3, "RULE 2", ["Marry INSIDE your caste"], REDC, w=5400, h=2200, ts=420, bs=280)
    shot(L(5) + 0.5, AX, RY - 1500, 0.32)
    shot(E(5) + 0.3, AX, RY - 200, 0.34)

    # ============================================================ 6-8  gotra: the sages
    SX, SY = -2500, -15200
    sap = film.add(Print("P01", SX - 2600, SY, 4300, rot=-1.0, t_in=L(6) + 0.3, label="THE SEVEN SAGES · FOLIO, c. 1700", label_t=W(6, "sages")))
    film.add(Print("P02", SX + 2800, SY - 300, 3000, rot=1.3, t_in=W(6, "Vishvamitra") - 0.2, label="VISHVAMITRA · RAVI VARMA, 1897", label_t=W(6, "Vishvamitra") + 0.2))
    film.add(BigText("VISHVAMITRA · VASISHTHA · BHARADVAJA · KASHYAPA", SX, SY - 3300, 300, W(6, "Vishvamitra") - 0.1, rgb=GOLD, type_on=2.2))
    shot(L(6) + 0.4, SX, SY - 600, 0.42, rot=-0.3)
    shot(W(6, "Vishvamitra") + 0.3, SX + 1500, SY - 900, 0.5)
    shot(E(6) + 0.2, SX + 600, SY - 1200, 0.45)
    FX = SX + 9200
    card(film, FX, SY - 2300, L(7) + 0.2, "FATHER", ["Gotra: Kashyap"], AMBER, w=4000, h=1700, ts=340, bs=220)
    card(film, FX - 2300, SY + 700, W(7, "son") - 0.1, "SON", ["Gotra: Kashyap"], AMBER, w=4000, h=1700, ts=340, bs=220)
    card(film, FX + 2300, SY + 700, W(7, "daughter") - 0.1, "DAUGHTER", ["Takes her husband's"], PINK, w=4000, h=1700, ts=340, bs=220)
    film.add(StringLine((FX, SY - 1450), (FX - 2300, SY - 150), t_in=W(7, "son") - 0.1, dur=0.4, sag=0.0, width=12, persist=True))
    film.add(StringLine((FX, SY - 1450), (FX + 2300, SY - 150), t_in=W(7, "daughter"), dur=0.4, sag=0.0, width=12, persist=True))
    shot(L(7) + 0.4, FX, SY - 700, 0.42, rot=0.3)
    shot(E(7) + 0.2, FX, SY - 500, 0.43)
    YX, YY = SX - 2600, SY + 5200
    card(film, YX - 2600, YY, W(8, "same") - 0.1, "YOU", ["Kashyap"], AMBER, w=4000, h=1600, ts=340, bs=230)
    card(film, YX + 2600, YY, W(8, "same") + 0.2, "HER", ["Kashyap"], PINK, w=4000, h=1600, ts=340, bs=230)
    film.add(StringLine((SX - 2600, SY + 2500), (YX - 2600, YY - 800), t_in=W(8, "ancient") - 0.2, dur=0.5, sag=0.02, width=14))
    film.add(StringLine((SX - 2600, SY + 2500), (YX + 2600, YY - 800), t_in=W(8, "ancient"), dur=0.5, sag=0.02, width=14))
    film.add(Stamp("SIBLINGS", YX, YY + 300, size=420, rot=-8, t_in=W(8, "sibling") - 0.05))
    shot(L(8) + 0.4, YX, YY - 2500, 0.36, radius=6000, strength=0.3)
    shot(W(8, "sibling") - 0.2, YX, YY, 0.4)
    shot(E(8) + 0.2, YX, YY + 200, 0.41)

    # ============================================================ 9-14  north vs south
    film.add(RegionFill(india, NORTH, (186, 52, 40), L(9) + 0.6, alpha=0.88))
    film.add(PenMark("ellipse", har[0], har[1], 2600, 2000, t_in=W(9, "village") - 0.3, dur=0.6, width=28, seed=5, rgb=WHITE))
    film.add(XMarker(*har, "HARYANA", t_in=L(9) + 0.8, side="left", **LBL))
    shot(L(9) + 0.5, har[0] + 800, har[1] + 600, 0.42, radius=6000, strength=0.3)
    shot(W(9, "village"), har[0], har[1], 0.6)
    shot(E(9) + 0.2, har[0] + 100, har[1] + 100, 0.62)
    AJX, AJY = 17800, -2200
    film.add(Print("P03", AJX, AJY, 3300, rot=1.2, t_in=W(10, "Arjuna") - 0.3, label="ARJUNA AND SUBHADRA · RAVI VARMA", label_t=W(10, "Subhadra")))
    film.add(Stamp("COUSIN", AJX, AJY + 1400, size=380, rot=-8, t_in=W(10, "brother") + 0.2))
    shot(L(10) + 0.4, AJX - 2500, AJY, 0.4)
    shot(W(10, "Arjuna") + 0.3, AJX, AJY, 0.62, rot=0.5)
    shot(E(10) + 0.2, AJX, AJY + 400, 0.64)
    film.add(Route(har, south, t_in=W(11, "South") - 0.6, dur=1.4, bend=-0.25, width=60))
    film.add(RegionFill(india, SOUTH, (222, 176, 52), W(12, "Tamil") - 0.1, alpha=0.9))
    shot(L(11) + 0.4, 0, 0, 0.2, radius=14000, strength=0.15)
    shot(E(11) + 0.3, -600, 2500, 0.24, radius=12000, strength=0.15)
    shot(W(12, "Tamil") + 0.3, south[0], south[1], 0.4, radius=6000, strength=0.3)
    shot(E(12) + 0.2, south[0], south[1] + 200, 0.42, radius=6000, strength=0.3)
    TX, TY = 17800, 5600
    card(film, TX, TY, L(13) + 0.2, "MOTHER'S BROTHER", ["Another family line"], ORNG, w=5200, h=1800, ts=340, bs=230)
    card(film, TX, TY + 2600, W(13, "daughter") - 0.1, "HIS DAUGHTER", ["Never a sister"], PINK, w=5200, h=1800, ts=340, bs=230)
    film.add(StringLine((TX, TY + 900), (TX, TY + 1700), t_in=W(13, "daughter"), dur=0.3, sag=0.0, width=12, persist=True))
    film.add(Stamp("LAND STAYS IN THE FAMILY", TX, TY + 4300, size=300, rot=6, rgb=(150, 110, 10), t_in=W(13, "land") - 0.05))
    shot(L(13) + 0.4, TX, TY + 1300, 0.48, rot=-0.3)
    shot(W(13, "land"), TX, TY + 2600, 0.5)
    shot(E(13) + 0.2, TX, TY + 2800, 0.52)
    DX, DY = 24600, 2600
    hma = film.add(PaperDoc(DX, DY, 3800, 5000, rot=1.2, t_in=W(14, "Hindu") - 0.3, rows=14, sentence_row=5, sentence_size=120,
                            header=(("THE HINDU MARRIAGE ACT, 1955", 150, "serif"), ("SECTION 5  ·  CONDITIONS", 90, "mono")),
                            sentence="(iv) the parties are not within the degrees of prohibited relationship, unless the custom or usage governing each of them permits of a marriage between the two;"))
    for k, ((hx, hy), hw) in enumerate(hma.phrase_spans(res, "unless the custom or usage")):
        film.add(PenMark("highlight", hx, hy - 30, hw + 60, 0, t_in=W(14, "unless") - 0.3 + 0.3 * k, dur=0.4, width=150, rot=1.2, seed=7 + k))
    shot(W(14, "Hindu") + 0.2, DX, DY - 600, 0.55, rot=0.6)
    shot(W(14, "unless") + 0.2, DX, DY, 0.62, rot=0.8)
    shot(E(14) + 0.3, DX, DY + 100, 0.64)

    # ============================================================ 15-17  descent through women
    KX, KY = -13000, 8200
    film.add(XMarker(*ker, "KERALA", t_in=W(15, "Kerala") - 0.2, side="left", **LBL))
    film.add(Print("P04", KX, KY, 3200, rot=-1.4, t_in=W(15, "Nair") - 0.3, label="A KERALA LADY · RAVI VARMA, 1900", label_t=W(15, "women")))
    film.add(StringLine(ker, (KX + 1600, KY - 1800), t_in=W(15, "Nair"), dur=0.6, sag=0.04, width=14))
    shot(L(15) + 0.3, (ker[0] + KX) / 2, (ker[1] + KY) / 2, 0.34, radius=8000, strength=0.25)
    shot(W(15, "women") - 0.3, KX, KY, 0.55, rot=-0.4)
    film.add(Print("P05", KX, KY + 5000, 4600, rot=1.0, t_in=L(16) + 0.2, label="NAIR JOINT FAMILY (TARAVAD) · 1918", label_t=W(16, "mother's")))
    film.add(Stamp("MOTHER'S LINE", KX, KY + 6300, size=330, rot=-6, t_in=W(16, "women") - 0.05))
    shot(L(16) + 0.4, KX, KY + 4600, 0.55)
    shot(E(16) + 0.2, KX, KY + 5000, 0.58)
    MX, MY = 17500, -9800
    film.add(XMarker(*meg, "MEGHALAYA", t_in=W(17, "Meghalaya") - 0.2, side="right", **LBL))
    card(film, MX, MY, W(17, "Khasis"), "THE KHASIS", ["The youngest daughter", "inherits the home"], PINK, w=5400, h=2400, ts=400, bs=260)
    film.add(StringLine(meg, (MX - 2700, MY + 600), t_in=W(17, "Khasis") + 0.2, dur=0.6, sag=0.04, width=14))
    shot(L(17) + 0.3, (meg[0] + MX) / 2, (meg[1] + MY) / 2, 0.36, radius=7000, strength=0.25)
    shot(W(17, "youngest") - 0.3, MX, MY, 0.55)
    shot(E(17) + 0.3, MX, MY + 200, 0.57)

    # ============================================================ 18-22  caste
    CX_, CY_ = 0, 17200
    film.add(BigText("CASTE", CX_, CY_ - 2600, 1100, W(18, "Caste") - 0.05, rgb=(230, 80, 60), hit=0.5))
    card(film, CX_, CY_, L(19) + 0.3, "JATI", ["Marry inside your community"], REDC, w=6000, h=2200, ts=440, bs=280)
    film.add(PenMark("ellipse", CX_, CY_, 7600, 3600, t_in=W(19, "inside") - 0.2, dur=0.7, width=30, seed=11, rgb=WHITE))
    shot(L(18) + 0.3, CX_, CY_ - 2500, 0.5)
    shot(L(19) + 0.5, CX_, CY_ - 500, 0.42)
    shot(E(19) + 0.2, CX_, CY_ - 300, 0.44)
    ay = CY_ + 4200
    card(film, CX_ - 3500, ay, W(20, "Anuloma") - 0.1, "ANULOMA", ["Man of higher caste"], AMBER, w=5600, h=1900, ts=380, bs=250)
    card(film, CX_ + 3500, ay, W(20, "pratiloma") - 0.1, "PRATILOMA", ["Woman of higher caste"], REDC, w=5600, h=1900, ts=380, bs=250)
    film.add(Stamp("CONDEMNED", CX_ + 3500, ay + 1300, size=340, rot=-8, t_in=W(20, "condemned") - 0.05))
    shot(L(20) + 0.4, CX_, ay - 800, 0.32)
    shot(W(20, "pratiloma"), CX_ + 1500, ay, 0.38)
    shot(E(20) + 0.2, CX_ + 2500, ay + 400, 0.42)
    SMX, SMY = CX_ + 10500, CY_ + 1500
    sma = film.add(PaperDoc(SMX, SMY, 3800, 4800, rot=-1.2, t_in=W(21, "Special") - 0.4, rows=13, sentence_row=4, sentence_size=120,
                            header=(("THE SPECIAL MARRIAGE ACT, 1954", 145, "serif"), ("ACT No. 43 OF 1954", 90, "mono")),
                            sentence="An Act to provide a special form of marriage in certain cases, for the registration of such and certain other marriages and for divorce."))
    shot(L(21) + 0.4, SMX - 1500, SMY, 0.45, rot=-0.4)
    shot(W(21, "Special") + 0.3, SMX, SMY, 0.6, rot=-0.8)
    shot(E(21) + 0.2, SMX, SMY + 200, 0.62)
    film.add(Counter(CX_, CY_ + 8600, 900, 20, W(22, "one") - 0.1, dur=1.0, prefix="1 IN ", caption="MARRIAGES CROSS CASTE (SURVEYS)"))
    shot(L(22) + 0.4, CX_, CY_ + 7500, 0.5)
    shot(E(22) + 0.3, CX_, CY_ + 8000, 0.52)

    # ============================================================ 23  close
    film.add(BigText("PART 4", CX_, CY_ + 12000, 1400, E(23) + 0.4, rgb=GOLD, hit=0.4))
    shot(L(23) + 0.8, 0, 3000, 0.075, radius=40000, strength=0.05)
    shot(E(23) + 0.3, 0, 4500, 0.075, radius=40000, strength=0.05)
    shot(film.duration, CX_, CY_ + 11000, 0.32)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 1.0, 2.5
    return film
