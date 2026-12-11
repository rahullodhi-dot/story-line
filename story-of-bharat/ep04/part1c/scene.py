"""EP04 Part 1 (cinematic) - The oldest wedding. Hook: the Sun's daughter marries the Moon.
No "Part 2" mentions: this part flows straight into Part 2 in the joined film."""
import math
from engine import (WHITE, BigText, Card, Counter, Film, GeoMap, MapPin, PenMark, Print, Route, Stamp, StringLine, XMarker)

GOLD = (246, 206, 110); PINK = (240, 120, 160); REDT = (230, 80, 60); BLUE = (90, 160, 220)
AMBER = (214, 168, 60)
RIVERS = [
    [(35.9, 74.5), (34.0, 72.9), (32.0, 71.5), (30.0, 70.9), (28.0, 69.7), (26.0, 68.4), (24.6, 67.7)],   # Indus
    [(34.1, 74.8), (33.2, 73.6), (32.5, 73.4), (31.2, 72.2)],                                             # Jhelum
    [(33.2, 75.8), (32.8, 74.6), (32.0, 73.6), (31.2, 72.2), (29.4, 71.0)],                               # Chenab
    [(32.4, 76.0), (31.6, 74.4), (30.8, 72.4)],                                                           # Ravi
    [(32.0, 77.1), (31.6, 75.9), (31.2, 75.0)],                                                           # Beas
    [(31.4, 77.5), (31.2, 76.4), (31.0, 75.0), (30.0, 73.5), (29.3, 71.0)],                               # Sutlej
    [(30.7, 77.0), (29.6, 75.7), (29.0, 74.3), (28.3, 72.8)],                                             # Sarasvati / Ghaggar
]


def proj(m, lat, lon):
    pr = m.data["projection"]; k = math.cos(math.radians(pr["lat0"]))
    return m.w((math.radians(lon - pr["lon0"]) * k, -math.radians(lat - pr["lat0"])))


def card(film, x, y, t, title, lines, acc, w=4200, h=1700, ts=380, bs=240, t_out=None):
    return film.add(Card(x, y, w, h, t, title=title, lines=lines, accent=acc, title_size=ts, body_size=bs, t_out=t_out))


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")
    shot, cue = film.shot, film.cue
    world = film.add(GeoMap(doc.map("world"), 6500, look="explainer"))
    sindhu = film.add(GeoMap(doc.map("sindhu"), 60000, origin=(0, 22000), look="explainer"))

    # ============================================================ 1-3  hook: the oldest wedding
    HX = -26000
    film.add(Print("P04", HX, -12000, 4200, rot=-1.2, t_in=0.2, label="RIG VEDA MANUSCRIPT · 19TH CENTURY COPY", label_t=E(1) - 1.0))
    film.add(BigText("THE OLDEST WEDDING", HX, -15600, 620, 0.4, rgb=GOLD, type_on=0.8))
    film.add(BigText("IN INDIAN HISTORY", HX, -14800, 360, W(1, "Indian"), rgb=WHITE))
    film.add(Stamp("NOT HUMAN", HX + 300, -11300, size=420, rot=-8, t_in=W(1, "humans") - 0.05))
    shot(0.0, HX, -13700, 0.4)
    shot(W(1, "humans") + 0.2, HX, -13200, 0.42, rot=-0.5)
    sx, mx, py = HX - 3400, HX + 3400, -4300
    film.add(Print("P05", sx, py, 2900, rot=-1.5, t_in=W(2, "daughter") - 0.4, label="THE SUN · RAVI VARMA PRESS", label_t=W(2, "Sun")))
    film.add(Print("P06", mx, py, 3100, rot=1.4, t_in=W(2, "Moon") - 0.5, label="THE MOON · MEWAR, c. 1710", label_t=W(2, "Moon")))
    film.add(BigText("BRIDE", sx, py - 2700, 420, W(2, "bride"), rgb=GOLD))
    film.add(BigText("GROOM", mx, py - 2700, 420, W(2, "groom"), rgb=(200, 215, 255)))
    film.add(StringLine((sx + 1450, py - 600), (mx - 1550, py - 600), t_in=W(2, "Moon") + 0.2, dur=0.6, sag=0.08, width=22, persist=True))
    shot(L(2) + 0.4, HX, py - 1200, 0.42)
    shot(W(2, "Sun") + 0.2, sx, py - 500, 0.58, rot=-0.6)
    shot(W(2, "Moon") + 0.2, mx, py - 500, 0.58, rot=0.6)
    shot(E(2) + 0.2, HX, py - 300, 0.42)
    wy = 3600
    film.add(Print("P07", HX, wy, 4600, rot=0.8, t_in=L(3) + 0.2, label="A HINDU WEDDING TODAY", label_t=W(3, "spoken")))
    film.add(Counter(HX, wy + 4100, 760, 3000, W(3, "three") - 0.1, dur=1.2, caption="YEARS LATER", rgb=GOLD))
    shot(L(3) + 0.5, HX, wy + 1500, 0.37, rot=0.4)
    shot(W(3, "spoken") + 0.2, HX, wy + 1800, 0.37)
    shot(E(3) + 0.2, HX, wy + 1900, 0.36)

    # ============================================================ 4-7  today
    ind = proj(world, 22.0, 79.0)
    film.add(MapPin(*ind, label="INDIA", t_in=W(4, "India") - 0.1))
    film.add(BigText("ONE OF THE LOWEST", ind[0] - 1500, -6700, 520, W(4, "lowest") - 0.1, rgb=WHITE))
    film.add(BigText("DIVORCE RATES IN THE WORLD", ind[0] - 1500, -5900, 420, W(4, "divorce") - 0.1, rgb=GOLD))
    shot(L(4) + 0.5, 2300, -1500, 0.2, radius=12000, strength=0.15)
    shot(W(4, "divorce") + 0.3, ind[0] - 1500, -3400, 0.31, radius=7000, strength=0.25)
    shot(E(4) + 0.3, ind[0] - 1300, -3300, 0.32, radius=7000, strength=0.25)
    CX, R1, R2 = 21000, -11200, -7600
    card(film, CX - 3600, R1, W(5, "fall") - 0.3, "LOVE", ["First"], (226, 110, 150))
    card(film, CX + 3600, R1, W(5, "marry") - 0.2, "MARRIAGE", ["Then"], AMBER)
    film.add(Route((CX - 1400, R1), (CX + 1400, R1), t_in=W(5, "then") - 0.1, dur=0.6, bend=-0.3, width=34, sfx=False))
    film.add(BigText("MOST OF THE WORLD", CX, R1 - 1600, 340, L(5) + 0.4, rgb=WHITE))
    card(film, CX - 3600, R2, W(6, "married") - 0.2, "MARRIAGE", ["First"], AMBER)
    card(film, CX + 3600, R2, W(6, "Love") - 0.2, "LOVE", ["Later"], (226, 110, 150))
    film.add(Route((CX - 1400, R2), (CX + 1400, R2), t_in=W(6, "Love") - 0.1, dur=0.6, bend=0.3, width=34, rgb=GOLD, sfx=False))
    film.add(BigText("INDIA", CX, R2 + 1650, 420, W(6, "India") - 0.1, rgb=GOLD))
    shot(L(5) + 0.4, CX, R1 - 300, 0.32)
    shot(E(5) + 0.1, CX, R1, 0.33)
    shot(L(6) + 0.5, CX, R2 + 300, 0.32, rot=0.4)
    shot(E(6) + 0.2, CX, (R1 + R2) / 2 + 300, 0.28)
    film.add(BigText("WHO WROTE THESE RULES?", CX, R2 + 4000, 480, W(7, "wrote") - 0.2, rgb=WHITE, type_on=0.6))
    film.add(BigText("LOVE...", CX - 2700, R2 + 5600, 760, W(7, "love") - 0.05, rgb=PINK))
    film.add(BigText("OR PRESSURE?", CX + 2900, R2 + 5600, 760, W(7, "pressure") - 0.05, rgb=REDT, hit=0.4))
    shot(L(7) + 0.4, CX, R2 + 4400, 0.35)
    shot(W(7, "pressure") + 0.1, CX, R2 + 4900, 0.36)
    shot(E(7) + 0.4, CX, R2 + 5000, 0.36)

    # ============================================================ 8-11  the Veda
    TY = -17000
    film.add(Route((-9000, TY), (13000, TY), t_in=L(8) + 0.2, dur=1.6, bend=0.0, width=30, sfx=False))
    marks = [(-8000, "RIG VEDA", "c. 1500 BCE", GOLD, W(8, "song")), (1200, "ROME", "753 BCE", WHITE, W(8, "Rome")),
             (4200, "BUDDHA", "c. 500 BCE", WHITE, W(8, "Buddha")), (12200, "TODAY", "", WHITE, L(8) + 1.5)]
    for x, a, b, col, t0 in marks:
        film.add(MapPin(x, TY, label=None, t_in=t0))
        film.add(BigText(a, x, TY - 900, 520 if a == "RIG VEDA" else 400, t0, rgb=col))
        if b:
            film.add(BigText(b, x, TY + 1300, 300, t0 + 0.1, rgb=col))
    shot(L(8) + 0.4, 2000, TY, 0.22, radius=14000, strength=0.15)
    shot(W(8, "song") + 0.2, -6000, TY, 0.4)
    shot(W(8, "Buddha") + 0.2, 2600, TY, 0.38)
    shot(E(8) + 0.2, -2000, TY, 0.26, radius=12000, strength=0.15)
    for k, river in enumerate(RIVERS):
        pts = [proj(sindhu, la, lo) for la, lo in river]
        t0 = L(9) + 0.6 + k * 0.55
        for j, (a, b) in enumerate(zip(pts, pts[1:])):
            film.add(Route(a, b, t_in=t0 + j * 0.25, dur=0.3, bend=0.0, width=70, rgb=BLUE, sfx=False))
    ss = sindhu.place("Sapta Sindhu")
    film.add(XMarker(*ss, "SAPTA SINDHU", t_in=W(9, "rivers"), side="right", size=3.0, label_size=200))
    film.add(BigText("THE LAND OF SEVEN RIVERS", 0, 12600, 560, W(9, "seven") - 0.2, rgb=GOLD, type_on=0.6))
    shot(L(9) + 0.4, 0, 18000, 0.24, radius=12000, strength=0.15)
    shot(W(9, "Rig") + 0.2, ss[0], ss[1], 0.36, radius=6000, strength=0.25)
    shot(E(9) + 0.2, ss[0] + 300, ss[1], 0.38, radius=6000, strength=0.25)
    VX, VY = 15500, 18500
    film.add(Print("P04", VX, VY, 4600, rot=1.0, t_in=L(10) + 0.2, label="THE RIG VEDA", label_t=L(10) + 0.8))
    for i, (wd, t0) in enumerate((("STORM", W(10, "storm")), ("FIRE", W(10, "fire")), ("SKY", W(10, "sky")))):
        film.add(BigText(wd, VX - 3000 + i * 3000, VY - 3400, 520, t0 - 0.05, rgb=WHITE, t_out=W(10, "wedding") - 0.3))
    film.add(PenMark("highlight", VX, VY + 300, 3600, 0, t_in=W(10, "wedding") - 0.3, dur=0.5, width=220, rot=1.0))
    film.add(BigText("A WEDDING SONG", VX, VY - 3400, 640, W(10, "wedding"), rgb=GOLD))
    shot(L(10) + 0.4, VX, VY - 1700, 0.42, rot=0.4)
    shot(W(10, "wedding") + 0.2, VX, VY - 1300, 0.44)
    CHX = VX + 7000
    film.add(Print("P06", CHX, VY + 300, 3400, rot=-1.2, t_in=L(11) + 0.2, label="THE MOON'S CHARIOT · MEWAR, c. 1710", label_t=W(11, "chariot")))
    film.add(BigText("HER CHARIOT: HER MIND", CHX, VY + 3600, 440, W(11, "mind") - 0.3, rgb=GOLD))
    film.add(BigText("ITS CANOPY: THE SKY", CHX, VY + 4400, 440, W(11, "sky") - 0.2, rgb=(200, 215, 255)))
    shot(L(11) + 0.4, CHX, VY + 1200, 0.36, rot=-0.4)
    shot(W(11, "mind") + 0.1, CHX, VY + 1500, 0.37)
    shot(E(11) + 0.3, CHX, VY + 1600, 0.38)

    # ============================================================ 12-14  fire
    FX, FY = 24000, 5200
    pc = card(film, FX - 3000, FY - 4200, W(12, "priest") - 0.2, "PRIEST", ["Not him"], AMBER, w=4000, h=1500)
    pa = card(film, FX + 3000, FY - 4200, W(12, "parents") - 0.2, "PARENTS", ["Not them"], AMBER, w=4000, h=1500)
    film.add(PenMark("strike", FX - 3000, FY - 4200, 3800, 300, t_in=W(12, "priest") + 0.4, dur=0.3, width=40, rgb=(200, 30, 24)))
    film.add(PenMark("strike", FX + 3000, FY - 4200, 3800, 300, t_in=W(12, "parents") + 0.4, dur=0.3, width=40, rgb=(200, 30, 24), seed=4))
    film.add(Print("P03", FX, FY + 300, 5400, rot=-0.6, t_in=W(12, "Fire") - 0.3, label="A FIRE RITUAL (HAVAN)", label_t=W(12, "Fire") + 0.3))
    film.add(BigText("FIRE", FX, FY - 2300, 900, W(12, "Fire") - 0.05, rgb=(255, 150, 60), hit=0.5))
    film.add(BigText("ONE GUEST", FX, FY - 6200, 640, L(12) + 0.3, rgb=GOLD))
    shot(L(12) + 0.4, FX, FY - 5000, 0.36)
    shot(W(12, "priest") + 0.3, FX, FY - 4600, 0.36)
    shot(W(12, "Fire") + 0.2, FX, FY - 600, 0.4)
    shot(E(12) + 0.2, FX, FY - 300, 0.42)
    film.add(BigText("AGNI", FX - 1800, FY + 4300, 760, W(13, "Agni"), rgb=GOLD))
    film.add(BigText("MESSENGER OF THE GODS", FX + 1500, FY + 4300, 380, W(13, "messages"), rgb=WHITE))
    film.add(PenMark("arrow", FX + 3300, FY - 900, 2600, 500, t_in=W(13, "heaven") - 0.4, dur=0.5, width=34, rot=-80, rgb=GOLD))
    shot(L(13) + 0.4, FX, FY + 1500, 0.4, rot=-0.4)
    shot(W(13, "Agni") + 0.3, FX, FY + 2300, 0.4)
    shot(W(13, "heaven") - 0.2, FX + 1200, FY - 1000, 0.42)
    PX = FX + 9600
    film.add(Print("P02", PX, FY + 200, 5200, rot=1.0, t_in=L(14) + 0.3, label="SHIVA AND PARVATI'S WEDDING · 19TH CENTURY", label_t=W(14, "seven")))
    film.add(BigText("SAPTAPADI", PX, FY - 2900, 820, W(14, "Saptapadi") - 0.1, rgb=GOLD, hit=0.4))
    shot(L(14) + 0.4, PX, FY, 0.48, rot=0.5)
    shot(W(14, "Saptapadi") + 0.1, PX, FY - 900, 0.46)

    # ============================================================ 15-17  the seven vows
    OX, OY = PX, FY + 11500
    vows = [("FOOD", W(15, "Food")), ("STRENGTH", W(15, "Strength")), ("WEALTH", W(15, "Wealth")), ("HAPPINESS", W(15, "Happiness")),
            ("CHILDREN", W(16, "Children")), ("SEASONS", W(16, "seasons")), ("FRIENDSHIP", W(16, "friendship"))]
    film.add(BigText("7 VOWS", OX, OY + 250, 900, L(15) + 0.3, rgb=GOLD))
    for i, (v, t0) in enumerate(vows):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        x, y = OX + math.cos(a) * 6200, OY + math.sin(a) * 3600
        acc = (226, 110, 150) if v == "FRIENDSHIP" else AMBER
        card(film, x, y, t0 - 0.15, f"{i + 1}  {v}", [], acc, w=3600, h=1100, ts=380)
    film.add(PenMark("ellipse", OX + math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7) * 6200,
                     OY + math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7) * 3600, 4600, 1900, t_in=W(16, "friendship") + 0.3, dur=0.6, width=30, rgb=PINK))
    shot(L(15) + 0.3, OX, OY, 0.235, radius=10000, strength=0.15)
    shot(E(15) + 0.2, OX, OY, 0.23, radius=10000, strength=0.15)
    fx_, fy_ = OX + math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7) * 6200, OY + math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7) * 3600
    shot(W(16, "friendship") + 0.2, fx_, fy_, 0.5)
    shot(E(16) + 0.2, fx_ + 200, fy_, 0.52)
    SY_ = OY + 7600
    card(film, OX - 3000, SY_, W(17, "signature") - 0.2, "SIGNATURE", [], AMBER, w=4400, h=1300)
    card(film, OX + 3000, SY_, W(17, "ring") - 0.2, "RING", [], AMBER, w=4400, h=1300)
    film.add(PenMark("strike", OX - 3000, SY_, 4000, 300, t_in=W(17, "signature") + 0.3, dur=0.3, width=40, rgb=(200, 30, 24)))
    film.add(PenMark("strike", OX + 3000, SY_, 4000, 300, t_in=W(17, "ring") + 0.3, dur=0.3, width=40, rgb=(200, 30, 24), seed=6))
    film.add(Stamp("SEALED", OX, SY_ + 1900, size=520, rot=-6, t_in=W(17, "sealed") - 0.05))
    shot(L(17) + 0.4, OX, SY_, 0.34, rot=-0.4)
    shot(W(17, "sealed") + 0.2, OX, SY_ + 1000, 0.36)

    # ============================================================ 18  eight ways (flows into Part 2)
    EX, EY = OX - 16000, SY_ + 2500
    film.add(BigText("ONLY ONE WAY", EX, EY - 2600, 520, L(18) + 0.3, rgb=WHITE, t_out=W(18, "eight") - 0.2))
    film.add(BigText("8", EX, EY - 1200, 1800, W(18, "eight") - 0.05, rgb=GOLD, hit=0.4))
    film.add(BigText("WAYS TO MARRY", EX, EY + 200, 560, W(18, "eight") + 0.2, rgb=WHITE))
    film.add(Stamp("LOVE MARRIAGE", EX - 2600, EY + 2000, size=380, rot=-6, rgb=(200, 40, 90), t_in=W(18, "love") - 0.05))
    film.add(Stamp("KIDNAPPING", EX + 2600, EY + 2100, size=460, rot=7, t_in=W(18, "kidnapping") - 0.05))
    shot(L(18) + 0.5, EX, EY - 1800, 0.4)
    shot(W(18, "eight") + 0.2, EX, EY - 400, 0.36)
    shot(W(18, "kidnapping"), EX, EY + 300, 0.36)
    shot(film.duration, EX + 200, EY + 400, 0.37)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 0.8, 1.2
    return film
