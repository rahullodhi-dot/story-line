"""EP04 Short 3 - 5 rules of Indian marriage (countdown). Cinematic wall, vertical 1080x1920."""
from engine import WHITE, BigText, Card, Counter, Film, GeoMap, MapPin, Print, RegionFill, Stamp, StringLine, XMarker

GOLD = (246, 206, 110); PINK = (240, 120, 160); REDT = (230, 80, 60)
AMBER = (214, 168, 60); ROSE = (226, 110, 150); REDC = (180, 30, 24); TEAL = (90, 160, 170)
NORTH = ["Haryana", "Punjab", "Delhi", "Uttar Pradesh", "Rajasthan", "Himachal Pradesh", "Uttarakhand", "Chandigarh"]
SOUTH = ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Telangana"]


def card(film, x, y, t, title, lines, acc, w=4600, h=1800, ts=480, bs=300):
    return film.add(Card(x, y, w, h, t, title=title, lines=lines, accent=acc, title_size=ts, body_size=bs))


def num(film, x, y, n, t):
    film.add(BigText(f"#{n}", x, y, 1100, t, rgb=GOLD, hit=0.35))


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")
    shot = film.shot
    india = film.add(GeoMap(doc.map("india"), 40000, look="explainer"))
    delhi, south, meg = india.place("Delhi"), india.place("South"), india.place("Meghalaya")

    # ---------------- 1 hook
    HY = -36500
    film.add(Print("P01", 0, HY + 1500, 4800, rot=-1.0, t_in=0.0, label="SHIVA AND PARVATI'S WEDDING · 19TH C.", label_t=1.0))
    film.add(BigText("5 RULES", 0, HY - 2600, 1300, 0.2, rgb=GOLD, hit=0.4))
    film.add(BigText("OF INDIAN MARRIAGE", 0, HY - 1500, 520, 0.6, rgb=WHITE))
    film.add(Stamp("UNBELIEVABLE", 0, HY + 3400, size=480, rot=-8, t_in=W(1, "unbelievable") - 0.05))
    shot(0.0, 0, HY - 600, 0.62)
    shot(E(1) + 0.2, 0, HY + 900, 0.6, rot=-0.5)

    # ---------------- 2 #5: 1955
    Y5 = -25500
    num(film, 0, Y5 - 3800, 5, L(2) - 0.05)
    film.add(BigText("BEFORE 1955", 0, Y5 - 2500, 560, W(2, "Before") - 0.1, rgb=WHITE))
    card(film, 0, Y5, W(2, "wife") - 0.2, "HINDU WIFE", ["Could not divorce"], ROSE)
    film.add(Stamp("NO DIVORCE", 300, Y5 + 700, size=420, rot=-8, t_in=W(2, "divorce") - 0.05))
    card(film, 0, Y5 + 2600, W(2, "marry") - 0.4, "HUSBAND", ["Could marry again"], AMBER)
    shot(L(2) + 0.3, 0, Y5 - 2300, 0.6)
    shot(W(2, "wife") + 0.2, 0, Y5 + 200, 0.6)
    shot(W(2, "marry") + 0.1, 0, Y5 + 1600, 0.58)

    # ---------------- 3 #4: same gotra
    Y4 = -17000
    num(film, 0, Y4 - 3800, 4, L(3) - 0.05)
    card(film, 0, Y4 - 1500, W(3, "strangers") - 0.2, "YOU", ["Gotra: Kashyap"], AMBER)
    card(film, 0, Y4 + 700, W(3, "gotra") - 0.2, "HER", ["Gotra: Kashyap"], ROSE)
    film.add(Stamp("BROTHER & SISTER", 0, Y4 + 2400, size=440, rot=-7, t_in=W(3, "brother") - 0.05))
    shot(L(3) + 0.3, 0, Y4 - 2300, 0.6)
    shot(W(3, "gotra") + 0.2, 0, Y4 - 200, 0.6)
    shot(W(3, "brother") + 0.1, 0, Y4 + 800, 0.58)

    # ---------------- 4 #3: the South, cousin marriage (map + Arjuna)
    num(film, -1000, -11200, 3, L(4) - 0.05)
    film.add(RegionFill(india, NORTH, (150, 44, 36), L(4) + 0.4, alpha=0.85))
    film.add(RegionFill(india, SOUTH, (222, 176, 52), W(4, "South") - 0.1, alpha=0.9))
    film.add(Stamp("PERFECT MATCH", south[0], south[1] + 300, size=620, rot=7, rgb=(150, 110, 10), t_in=W(4, "perfect") - 0.05))
    AY = 15200
    film.add(Print("P02", south[0], AY, 4000, rot=1.2, t_in=W(4, "cousin") - 0.3, label="ARJUNA MARRIED HIS COUSIN SUBHADRA", label_t=W(4, "mother's")))
    shot(L(4) + 0.3, 0, -3500, 0.3, radius=12000, strength=0.15)
    shot(W(4, "South") + 0.2, south[0], south[1] - 500, 0.42)
    shot(W(4, "cousin") + 0.3, south[0], (south[1] + AY) / 2 + 800, 0.4)
    shot(E(4) + 0.2, south[0], south[1] + 2500, 0.38)

    # ---------------- 5 #2: Khasi, Meghalaya
    num(film, meg[0], -14200, 2, L(5) - 0.05)
    film.add(XMarker(*meg, "MEGHALAYA", t_in=W(5, "Meghalaya") - 0.2, side="left", size=3.0, label_size=200))
    card(film, meg[0], -10200, W(5, "Khasis") - 0.2, "THE KHASIS", ["Youngest daughter", "inherits the home"], ROSE, h=2400)
    film.add(StringLine(meg, (meg[0], -9000), t_in=W(5, "Khasis") + 0.2, dur=0.5, sag=0.0, width=16))
    film.add(Stamp("NOT THE SON", meg[0], -8300, size=440, rot=-7, t_in=W(5, "son") - 0.1))
    shot(L(5) + 0.3, meg[0], -6500, 0.42)
    shot(W(5, "Khasis") + 0.2, meg[0], -10800, 0.55)
    shot(W(5, "son"), meg[0], -9600, 0.56)

    # ---------------- 6 #1: 1 in 10
    Y1 = 24500
    num(film, 0, Y1 - 3600, 1, L(6) - 0.05)
    film.add(BigText("EVEN TODAY", 0, Y1 - 2300, 560, W(6, "today") - 0.1, rgb=WHITE))
    film.add(Counter(0, Y1, 1300, 10, W(6, "fewer") - 0.1, dur=0.9, prefix="1 IN ", caption="CHOOSE THEIR PARTNER ALONE (SURVEYS)", rgb=GOLD))
    shot(L(6) + 0.3, 0, Y1 - 2200, 0.6)
    shot(W(6, "fewer") + 0.2, 0, Y1 - 700, 0.58)
    shot(E(6) + 0.2, 0, Y1 - 500, 0.6)

    # ---------------- 7 love or pressure
    Y0 = 31500
    film.add(BigText("LOVE...", 0, Y0 - 2300, 1100, W(7, "love") - 0.05, rgb=PINK))
    film.add(BigText("OR PRESSURE?", 0, Y0 - 900, 900, W(7, "pressure") - 0.05, rgb=REDT, hit=0.4))
    card(film, 0, Y0 + 1700, W(7, "full") - 0.2, "FULL STORY", ["On the channel"], TEAL, w=5000, h=2000)
    shot(L(7) + 0.3, 0, Y0 - 1600, 0.6)
    shot(W(7, "full") + 0.2, 0, Y0 + 100, 0.58)
    shot(film.duration, 0, Y0 + 200, 0.6)

    film.auto_whoosh = False
    film.fade_in, film.fade_out = 0.2, 1.0
    return film
