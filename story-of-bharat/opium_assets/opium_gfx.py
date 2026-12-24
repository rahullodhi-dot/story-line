"""Animated graphics for the opium documentary. G[name](t, dur) -> BGR 1920x1080 frame (t 0..1).
OV[name](draw, im, t, dur) draws on top of another shot. Keep text above y 880: captions sit below.
Helpers come from panipuri_assets/gfx.py (same house style).  python opium_gfx.py -> build/gfx.jpg sheet."""
import importlib.util, math, os
import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('pp_gfx', os.path.join(HERE, '..', 'panipuri_assets', 'gfx.py'))
pp = importlib.util.module_from_spec(_s); _s.loader.exec_module(pp)
F, e, pop, T, bg, scene, out = pp.F, pp.e, pp.pop, pp.T, pp.bg, pp.scene, pp.out
INK, RED, GOLD, CREAM, DK = pp.INK, pp.RED, pp.GOLD, pp.CREAM, pp.DK
W, H = 1920, 1080
SILV = (190, 196, 206)


def dark(): return scene('dark')
def paper(): return scene('paper')


def big_words(lines, kind='dark', col=GOLD, size=130, gap=1.25, at=0.08, step=0.35):
    def g(t, D):
        im, d = scene(kind)
        n = len(lines)
        for j, s in enumerate(lines):
            a = e(t, at + step * j, at + step * j + 0.08)
            y = H * 0.45 + (j - (n - 1) / 2) * size * gap
            T(d, W / 2, y, s, size * pop(t, at + step * j), col if not isinstance(col, list) else col[j], a, 'black')
        return out(im)
    return g


def counter(to, label, kind='paper', fmt='{:,}', icon=None, sub=None):
    def g(t, D):
        im, d = scene(kind)
        k = e(t, 0.05, 0.75)
        val = int(round(to * k))
        if icon == 'chest':                                   # grid of small chests filling up
            cols, rows = 20, 6; n = int(cols * rows * k)
            for i in range(n):
                x = 260 + (i % cols) * 71; y = 470 + (i // cols) * 58
                d.rectangle([x, y, x + 58, y + 42], fill=(120, 78, 40), outline=(70, 44, 24), width=3)
                d.line([x, y + 14, x + 58, y + 14], fill=(70, 44, 24), width=2)
        T(d, W / 2, 250, fmt.format(val), 190, RED, 1, 'black')
        T(d, W / 2, 390, label, 62, INK, e(t, 0.1, 0.25), 'bold')
        if sub: T(d, W / 2, 860, sub, 50, INK, e(t, 0.75, 0.9), 'reg')
        return out(im)
    return g


def g_chest40(t, D):
    im, d = scene('paper')
    x0, y0, cw, ch = 560, 230, 800, 520
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(132, 88, 46), outline=(70, 44, 24), width=10)
    d.rectangle([x0 + 24, y0 + 24, x0 + cw - 24, y0 + ch - 24], fill=(92, 60, 32))
    n = int(40 * e(t, 0.08, 0.7))
    for i in range(n):
        cx = x0 + 105 + (i % 8) * 84; cy = y0 + 105 + (i // 8) * 78
        d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(60, 40, 26), outline=(30, 20, 12), width=3)
        d.ellipse([cx - 18, cy - 22, cx - 2, cy - 8], fill=(110, 80, 56))
    T(d, W / 2, 140, f'{n} BALLS', 96, RED, 1, 'black')
    T(d, W / 2, 830, 'one chest', 54, INK, e(t, 0.7, 0.85), 'reg')
    return out(im)


def g_weight(t, D):
    im, d = scene('paper')
    T(d, W / 2, 330, '≈ 65 KG', 220, RED, e(t, 0.05, 0.2), 'black')
    T(d, W / 2, 560, 'of opium in every chest', 64, INK, e(t, 0.25, 0.4), 'bold')
    T(d, W / 2, 700, 'as heavy as a grown man', 58, INK, e(t, 0.55, 0.7), 'reg')
    return out(im)


def g_bars(t, D):
    im, d = scene('paper')
    T(d, W / 2, 130, "BRITISH INDIA'S INCOME", 64, INK, 1, 'black')
    T(d, W / 2, 200, 'much of the 19th century', 40, INK, 0.8, 'reg')
    items = [('LAND TAX', 1.0, (120, 110, 100)), ('OPIUM', 0.36, RED)]
    for j, (s, v, c) in enumerate(items):
        y = 330 + j * 170; k = e(t, 0.1 + 0.2 * j, 0.35 + 0.2 * j)
        T(d, 470, y + 50, s, 54, INK, k, 'bold', 'rm')
        d.rectangle([510, y, 510 + int(1100 * v * k), y + 100], fill=c + (255,))
    T(d, W / 2, 860, 'Opium: second only to land tax', 50, RED, e(t, 0.8, 0.95), 'bold')
    return out(im)


def g_rupee7(t, D):
    im, d = scene('paper')
    for j in range(7):
        a = e(t, 0.05 + 0.06 * j, 0.12 + 0.06 * j); x = 360 + j * 200; y = 450
        red = j == 6 and t > 0.62
        d.ellipse([x - 80, y - 80, x + 80, y + 80], fill=(RED if red else SILV) + (int(255 * a),), outline=(80, 70, 60, int(255 * a)), width=6)
        T(d, x, y, '₹1', 70, CREAM if red else INK, a, 'bold')
    T(d, W / 2, 720, '1 RUPEE IN EVERY 7', 100, RED, e(t, 0.62, 0.75), 'black')
    T(d, W / 2, 830, 'came from opium', 54, INK, e(t, 0.7, 0.85), 'reg')
    return out(im)


def g_dollars(t, D):
    im, d = scene('paper')
    v = int(21_000_000 * e(t, 0.05, 0.55))
    T(d, W / 2, 300, f'${v:,}', 170, RED, 1, 'black')
    T(d, W / 2, 440, 'silver dollars China must pay', 58, INK, e(t, 0.1, 0.25), 'bold')
    parts = [('12M  war costs', (120, 110, 100)), ('6M  the opium Lin destroyed', RED), ('3M  merchant debts', (150, 140, 128))]
    for j, (s, c) in enumerate(parts):
        a = e(t, 0.55 + 0.1 * j, 0.62 + 0.1 * j); y = 560 + j * 95
        d.rectangle([560, y, 600, y + 60], fill=c + (int(255 * a),))
        T(d, 630, y + 30, s, 50, RED if j == 1 else INK, a, 'bold', 'lm')
    return out(im)


def g_founders(t, D):
    im, d = scene('dark')
    T(d, W / 2, 150, 'FOUNDING COMMITTEE, 1865', 60, GOLD, 1, 'black')
    for j, s in enumerate(['BOMBAY MERCHANTS', 'D. SASSOON & CO.', 'DENT & CO.']):
        a = e(t, 0.12 + 0.25 * j, 0.2 + 0.25 * j); y = 340 + j * 170 - (1 - a) * 40
        d.rectangle([520, y - 60, 1400, y + 60], fill=(244, 232, 206, int(240 * a)), outline=(150, 120, 60, int(255 * a)), width=4)
        T(d, W / 2, y, s, 66, RED if j else INK, a, 'black')
    return out(im)


def g_rich(t, D):
    im, d = scene('dark')
    T(d, W / 2, 120, 'WHO GOT RICH?', 80, GOLD, 1, 'black')
    for j, s in enumerate(['THE COMPANY', 'THE BRITISH FIRMS', 'A NEW BRITISH CITY', "INDIA'S OWN MERCHANTS"]):
        a = e(t, 0.08 + 0.2 * j, 0.16 + 0.2 * j); x = 540 + (j % 2) * 840; y = 400 + (j // 2) * 280
        d.rectangle([x - 380, y - 100, x + 380, y + 100], fill=(48, 38, 30, int(240 * a)), outline=(222, 160, 48, int(255 * a)), width=4)
        T(d, x, y, s, 50, CREAM, a, 'black')
    return out(im)


def g_timeline(t, D):
    im, d = scene('paper')
    x0, x1, y = 220, 1700, 520; k = e(t, 0.05, 0.7)
    d.line([x0, y, x0 + (x1 - x0) * k, y], fill=RED + (255,), width=14)
    for yr, f in ((1773, 0.0), (1839, 0.47), (1842, 0.49), (1865, 0.66), (1913, 1.0)):
        a = e(t, 0.05 + 0.65 * f, 0.12 + 0.65 * f); x = x0 + (x1 - x0) * f
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=INK + (int(255 * a),))
        if yr in (1773, 1913, 1839): T(d, x, y - 70, str(yr), 56, INK, a, 'black')
    T(d, x0, y + 70, 'Company opium monopoly', 40, INK, e(t, 0.1, 0.2), 'reg', 'lm')
    T(d, x1, y + 140, 'INDIA STOPS SELLING OPIUM FOR CHINA', 56, RED, e(t, 0.75, 0.9), 'black', 'rm')
    return out(im)


def g_hidden(t, D):
    im, d = scene('dark')
    for j, s in enumerate(['HOSPITAL', 'DOCK']):
        a = e(t, 0.05 + 0.35 * j, 0.15 + 0.35 * j); y = 380 + j * 240
        d.rectangle([420, y - 70, 1000, y + 70], fill=(20, 16, 14, int(255 * a)), outline=(222, 160, 48, int(255 * a)), width=4)
        for k in range(9): d.rectangle([450 + k * 60, y - 30, 495 + k * 60, y + 30], fill=(90, 80, 70, int(255 * a)))
        T(d, 1060, y, s, 100, GOLD, a, 'black', 'lm')
    T(d, W / 2, 860, 'MUMBAI', 54, CREAM, e(t, 0.6, 0.75), 'bold')
    return out(im)


def g_endcard(t, D):
    im, d = scene('dark')
    T(d, W / 2, 400, 'STORY OF BHARAT', 120, GOLD, e(t, 0.03, 0.15), 'black')
    T(d, W / 2, 540, "India's hidden truths, one story at a time", 58, CREAM, e(t, 0.2, 0.35), 'reg')
    return out(im)


def g_black(t, D): return np.zeros((H, W, 3), np.uint8)


G = {'question': big_words(['WHO GOT RICH?', 'WHO PAID?'], col=[GOLD, (220, 70, 60)], step=0.45),
     'opium': big_words(['OPIUM'], size=230, col=(220, 70, 60), at=0.02),
     'jjname': big_words(['J.J. HOSPITAL', 'MUMBAI'], col=[GOLD, CREAM], step=0.45),
     'sellburn': big_words(['SELL IT?  NO.', 'BURN IT?  NO.'], size=120, col=[CREAM, CREAM], step=0.45),
     'tonnes': big_words(['1,000+ TONNES', 'GONE'], size=140, col=[GOLD, (220, 70, 60)], step=0.5),
     'hsbc': big_words(['HSBC'], size=260, col=GOLD, at=0.05),
     'paid': big_words(['AND WHO PAID?'], size=140, col=(220, 70, 60), at=0.02),
     'c40k': counter(40000, 'chests reaching China every year, by 1838', icon='chest', sub='Most of it from India'),
     'c20k': counter(20000, 'chests handed over to Lin Zexu', icon='chest'),
     'chest40': g_chest40, 'weight': g_weight, 'bars': g_bars, 'rupee7': g_rupee7, 'dollars': g_dollars,
     'founders': g_founders, 'rich': g_rich, 'timeline': g_timeline, 'hidden': g_hidden, 'endcard': g_endcard, 'black': g_black}


# ---------- overlays
def stamp(s, col=RED, at=0.3, x=W / 2, y=430, rot=-8, size=110):
    def f(d, im, t, D):
        a = e(t, at, at + 0.06)
        if a <= 0: return
        z = 1 + 0.5 * (1 - min(1, (t - at) / 0.06))
        fnt = F('black', size * z); w = int(fnt.getlength(s)) + 80; h = int(size * z * 1.5)
        lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rectangle([6, 6, w - 7, h - 7], outline=col + (int(230 * a),), width=10)
        ld.text((w / 2, h / 2), s, font=fnt, anchor='mm', fill=col + (int(230 * a),))
        lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
        im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)
    return f


def lt(title, sub=''):
    def f(d, im, t, D):
        a = e(t, 0.08, 0.2) * (1 - e(t, 0.88, 0.98))
        if a <= 0: return
        d.rectangle([70, 760, 70 + 18, 860], fill=GOLD + (int(255 * a),))
        T(d, 110, 790, title, 54, CREAM, a, 'black', 'lm', halo=DK)
        if sub: T(d, 110, 845, sub, 36, CREAM, a, 'reg', 'lm', halo=DK)
    return f


def src(s):
    def f(d, im, t, D): T(d, W - 60, 60, s, 28, CREAM, 0.85, 'reg', 'rm', halo=DK)
    return f


def words(s, y=150, size=110, col=GOLD, at=0.1):
    return lambda d, im, t, D: T(d, W / 2, y, s, size, col, e(t, at, at + 0.1), 'black', halo=DK)


def illus(d, im, t, D): T(d, 50, 56, 'Illustration', 34, CREAM, .9, 'reg', 'lm', halo=DK)


def cross(d, im, t, D):
    k = e(t, 0.4, 0.55)
    if k > 0:
        d.line([300, 200, 300 + 1320 * k, 200 + 680 * k], fill=RED + (230,), width=26)
        d.line([1620, 200, 1620 - 1320 * k, 200 + 680 * k], fill=RED + (230,), width=26)


def both(*fs):
    def f(d, im, t, D):
        for g in fs: g(d, im, t, D)
    return f


OV = {'illus': illus, 'cross': both(cross, words('NOT ON COMPANY SHIPS', 820, 80, CREAM, 0.5)),
      'dept': stamp('OPIUM DEPARTMENT', at=0.25, size=96), 'price': stamp('PRICE FIXED', at=0.45),
      'banned': stamp('BANNED', at=0.35, size=150), 'still': stamp('STILL RUNNING', at=0.05, size=130),
      'ends': stamp('TRADE ENDS', at=0.3),
      'lt_bihar': both(illus, lt('BIHAR, 1830s')), 'lt_hk': lt('HONG KONG, 1830s', 'a quiet island with a deep harbour'),
      'lt_lin': both(lt('LIN ZEXU', 'Imperial Commissioner, 1839'), src('Portrait by Lam Qua')),
      'lt_war': lt('FIRST OPIUM WAR', '1839-1842'), 'lt_jj': lt('SIR JAMSETJEE JEJEEBHOY', '1783-1859'),
      'lt_jardine': both(lt('WILLIAM JARDINE', 'Jardine Matheson & Co.'), src('Portrait by George Chinnery')),
      'lt_sassoon': lt('DAVID SASSOON', '1792-1864'), 'lt_tata': lt('JAMSETJI TATA', 'sent to China, 1859'),
      'jj': both(words('J.J. HOSPITAL', 820, 110, GOLD, 0.35), lt('SIR JAMSETJEE JEJEEBHOY', 'gave Rs 1 lakh towards it')),
      'dock': both(words('SASSOON DOCK, 1875', 820, 100, GOLD, 0.35)),
      'hk1842': words('HONG KONG, 1842', 820, 110, GOLD, 0.15),
      'hkname': words('HONG KONG', 820, 130, GOLD, 0.2),
      'next': both(words('NEXT: INDIGO', 150, 120, (120, 170, 255), 0.1), illus),
      'src_sherwill': src('Lithograph after W. S. Sherwill, c.1850'), 'src_huggins': src('W. J. Huggins, The opium ships at Lintin, 1824'),
      'src_nemesis': src('E. Duncan, Nemesis destroying the Chinese war junks, 1843'), 'src_humen': src('Museum model, Humen destruction, 1839'),
      'src_nanking': src('Signing of the Treaty of Nanking, 1842'), 'src_canton': src('A. Borget, European factories at Canton'),
      'src_den': src('Opium smokers, China, 19th century')}

if __name__ == '__main__':
    ims = []
    for n, g in G.items():
        fr = cv2.resize(g(0.95, 4), (480, 270)); cv2.putText(fr, n, (8, 26), 0, .8, (0, 0, 255), 2); ims.append(fr)
    while len(ims) % 5: ims.append(np.zeros_like(ims[0]))
    os.makedirs(os.path.join(HERE, 'build'), exist_ok=True)
    cv2.imwrite(os.path.join(HERE, 'build', 'gfx.jpg'), np.vstack([np.hstack(ims[i:i + 5]) for i in range(0, len(ims), 5)]))
    print('ok', len(G))
