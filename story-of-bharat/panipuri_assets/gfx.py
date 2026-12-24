"""Animated graphics for the pani puri documentary. G[name](t, dur) -> BGR 1920x1080 frame, t in 0..1.
OV[name](draw, im, t, dur) draws on top of another shot. Keep y < 880: captions sit below.
python gfx.py -> build/gfx.jpg contact sheet (t = 0.95)."""
import math, os, re
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080
FT = {'hand': 'segoeprb.ttf', 'bold': 'segoeuib.ttf', 'black': 'seguibl.ttf', 'reg': 'segoeui.ttf', 'ser': 'georgiab.ttf'}
INK, RED, GOLD, GREEN, CREAM = (58, 42, 34), (184, 38, 30), (222, 160, 48), (40, 120, 70), (244, 232, 206)
DK = (20, 14, 12)
_F, _S = {}, {}


def F(k, s):
    s = max(8, int(s))
    if (k, s) not in _F: _F[k, s] = ImageFont.truetype('C:/Windows/Fonts/' + FT[k], s)
    return _F[k, s]


def e(t, a=0.0, b=1.0):
    k = min(1, max(0, (t - a) / max(b - a, 1e-6)))
    return k * k * (3 - 2 * k)


def pop(t, a, d=0.08):
    k = min(1, max(0, (t - a) / d))
    return 0 if k <= 0 else (1 + 0.18 * math.sin(k * math.pi) if k < 1 else 1)


def inr(n):
    s = str(int(n))
    if len(s) <= 3: return s
    h, r = s[:-3], s[-3:]; p = []
    while h: p.insert(0, h[-2:]); h = h[:-2]
    return ','.join(p) + ',' + r


def T(d, x, y, s, size, col=INK, a=1.0, f='bold', anchor='mm', halo=None):
    if a <= 0: return
    A = int(255 * min(1, a)); kw = {}
    if halo: kw = dict(stroke_width=max(3, int(size / 12)), stroke_fill=halo + (A,))
    if f == 'hand' and '₹' in s:          # Segoe Print has no rupee sign: draw it in Segoe UI Bold
        runs = [(r, F('bold' if r == '₹' else 'hand', size)) for r in re.split('(₹)', s) if r]
        w = sum(q.getlength(r) for r, q in runs)
        x -= {'l': 0, 'm': w / 2, 'r': w}[anchor[0]]
        for r, q in runs: d.text((x, y), r, font=q, anchor='lm', fill=col + (A,), **kw); x += q.getlength(r)
        return
    d.text((x, y), s, font=F(f, size), anchor=anchor, fill=col + (A,), **kw)


def bg(kind):
    if kind not in _S:
        if kind == 'dark':
            yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / W, (yy - H * .42) / H)
            a = np.clip(1 - r * 1.5, 0, 1)[..., None] * np.array([58, 44, 34]) + np.array([14, 11, 10])
            a = a + np.random.default_rng(3).normal(0, 2, (H, W, 1))
        else:
            rng = np.random.default_rng(7)
            n = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (270, 480)).astype(np.float32), (0, 0), 6), (W, H))[..., None] * 18
            a = np.array([238, 226, 200]) + n + rng.normal(0, 4, (H, W, 1))
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if kind == 'ledger':
            d = ImageDraw.Draw(im, 'RGBA')
            for y in range(130, H, 84): d.line([0, y, W, y], fill=(90, 130, 170, 90), width=3)
            for x in (250, 262): d.line([x, 0, x, H], fill=(190, 60, 50, 120), width=3)
        _S[kind] = im
    return _S[kind].copy()


def scene(kind):
    im = bg(kind)
    return im, ImageDraw.Draw(im, 'RGBA')


def out(im): return cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)


def puri_s():
    if 'puri' not in _S:
        n = 400; yy, xx = np.mgrid[0:n, 0:n]; x, y = (xx - n / 2) / (n / 2 - 4), (yy - n / 2) / (n / 2 - 4); r = np.hypot(x, y)
        sh = np.clip(1.05 - 0.55 * r ** 3 - 0.2 * (x + y), 0.3, 1.25)[..., None]
        b = cv2.resize(cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (50, 50)).astype(np.float32), (0, 0), 3), (n, n))[..., None]
        c = np.array([226, 160, 70]) * sh - np.clip(b * 260, 0, 60)
        hl = np.exp(-(((x + .35) ** 2 + (y + .4) ** 2) / .05))[..., None] * 70
        al = (np.clip((1 - r) * n / 4, 0, 1) * 255)[..., None]
        _S['puri'] = Image.fromarray(np.concatenate([np.clip(c + hl, 0, 255), al], 2).astype(np.uint8), 'RGBA')
    return _S['puri']


def paste(im, sp, x, y, w=None, a=1.0, rot=0):
    if a <= 0 or (w is not None and w < 2): return
    if w: sp = sp.resize((int(w), max(1, int(sp.height * w / sp.width))), Image.LANCZOS)
    if rot: sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
    m = sp.getchannel('A')
    if a < 1: m = m.point(lambda v: int(v * a))
    im.paste(sp.convert('RGB'), (int(x - sp.width / 2), int(y - sp.height / 2)), m)


def puri(im, x, y, r, a=1.0): paste(im, puri_s(), x, y, r * 2, a)


def plate(d, x, y, rx, ry):
    d.ellipse([x - rx, y - ry + 12, x + rx, y + ry + 18], fill=(60, 45, 35, 70))
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(198, 202, 206, 255), outline=(130, 134, 140, 255), width=5)
    d.ellipse([x - rx * .82, y - ry * .8, x + rx * .82, y + ry * .8], fill=(224, 227, 230, 255), outline=(170, 174, 180, 255), width=3)


def sprite(w, h):
    sp = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return sp, ImageDraw.Draw(sp)


def notice():
    if 'notice' not in _S:
        im, d = sprite(900, 1100); d.rectangle([22, 26, 890, 1090], fill=(0, 0, 0, 90))
        im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im)
        d.rectangle([8, 8, 878, 1076], fill=(253, 251, 245, 255), outline=(170, 160, 145, 255), width=3)
        T(d, 443, 110, 'TAX NOTICE', 84, INK, f='ser'); d.line([90, 175, 796, 175], fill=INK, width=5)
        for k, w in enumerate((700, 640, 690, 560)): d.rectangle([90, 225 + k * 46, 90 + w, 239 + k * 46], fill=(196, 190, 180, 255))
        T(d, 443, 470, 'Online payments, one year', 46, (110, 96, 86), f='reg')
        d.rectangle([60, 520, 826, 690], outline=RED + (255,), width=7)
        for k, w in enumerate((690, 610, 660)): d.rectangle([90, 750 + k * 46, 90 + w, 764 + k * 46], fill=(196, 190, 180, 255))
        T(d, 443, 1020, 'Illustration', 38, (140, 128, 118), f='reg'); _S['notice'] = im
    return _S['notice']


def draw_notice(im, x, y, w, rot, val):
    sp = notice().copy(); T(ImageDraw.Draw(sp), 443, 600, '₹' + inr(val), 128, RED, f='black')
    paste(im, sp, x, y, w, 1, rot)


def cart_s(col=(44, 104, 168)):
    k = ('cart', col)
    if k not in _S:
        im, d = sprite(900, 900); dk = tuple(int(c * .65) for c in col)
        for x in (150, 730): d.rectangle([x, 170, x + 20, 560], fill=dk)
        d.polygon([(70, 180), (160, 70), (740, 70), (830, 180)], fill=col)
        for j in range(8): d.pieslice([70 + j * 95, 145, 165 + j * 95, 225], 0, 180, fill=(250, 240, 220) if j % 2 else col)
        d.rectangle([110, 540, 790, 700], fill=col); d.rectangle([110, 540, 790, 562], fill=dk)
        d.rectangle([240, 330, 560, 540], fill=(225, 235, 238, 150), outline=(120, 130, 135), width=6)
        q = puri_s().resize((54, 54))
        for r, n in enumerate((6, 5, 6, 5)):
            for c in range(n): im.paste(q, (246 + c * 50 + (r % 2) * 25, 482 - r * 42), q)
        d.polygon([(600, 460), (740, 460), (725, 545), (615, 545)], fill=(170, 175, 180)); d.ellipse([600, 440, 740, 480], fill=(120, 160, 60))
        for x in (260, 640):
            d.ellipse([x - 92, 640, x + 92, 824], outline=(90, 76, 66), width=14)
            for g in range(6): d.line([x, 732, x + 86 * math.cos(g * math.pi / 3), 732 + 86 * math.sin(g * math.pi / 3)], fill=(90, 76, 66), width=5)
        _S[k] = im
    return _S[k]


def box(d, x, y, n, o, body=None, glow=0):
    """Clue box: o = 0 closed .. 1 open."""
    w, h = 250, 190
    if glow > 0: d.rounded_rectangle([x - w - 22, y - h - 22, x + w + 22, y + h + 22], 34, outline=GOLD + (int(170 * glow),), width=12)
    d.rounded_rectangle([x - w, y - h, x + w, y + h], 22, fill=(252, 244, 224, 255) if o > 0 else (92, 58, 36, 255), outline=GOLD + (255,), width=7)
    if body and o > .3: body(x, y, e(o, .5, 1))
    if o < 1: d.rounded_rectangle([x - w, y - h, x + w, y - h + max(int(2 * h * (1 - o)), 50)], 22, fill=(110, 70, 42, 255), outline=GOLD + (255,), width=7)
    T(d, x, y - h - 60, f'CLUE {n}', 54, GOLD, f='black')
    if o < .3: T(d, x, y - h * o, '?', 190, GOLD, 1 - o / .3, 'ser')


def body1(d): return lambda x, y, a: (T(d, x, y - 24, '₹22,500', 98, RED, a, 'black'), T(d, x, y + 72, 'a month', 46, INK, a))
def body2(d): return lambda x, y, a: (T(d, x, y - 40, 'FAR FROM', 74, RED, a, 'black'), T(d, x, y + 50, 'HOME', 90, RED, a, 'black'))


# ------------------------------------------------------------------ scenes
def g_notice(t, D):
    im, d = scene('dark'); k = e(t, 0, .22)
    draw_notice(im, 960, 455 - (1 - k) * 1000, 690, 14 * (1 - k) - 3, 4011019 * e(t, .2, .8)); return out(im)


def g_notice_back(t, D):
    im, d = scene('dark'); k = e(t, 0, .3)
    draw_notice(im, 960 + (1 - k) * 1300, 455, 690, -3 - 10 * (1 - k), 4011019); return out(im)


def g_phone(t, D):
    im, d = scene('dark')
    d.rounded_rectangle([660, 40, 1260, 1140], 60, fill=(24, 24, 28), outline=(120, 120, 128), width=8)
    d.rounded_rectangle([690, 80, 1230, 1120], 34, fill=(248, 248, 250))
    n = t * D * 4.2
    for j in range(7):
        y = 310 + (j + (n % 1)) * 96; i = int(n) - j
        if i < 0: continue
        v = (20, 40, 20, 60, 20, 40, 80)[i % 7]; d.rounded_rectangle([715, y, 1205, y + 82], 18, fill=(228, 244, 232))
        T(d, 745, y + 41, 'Payment received', 32, INK, f='reg', anchor='lm'); T(d, 1185, y + 41, f'+₹{v}', 38, GREEN, anchor='rm')
    d.rectangle([694, 110, 1226, 305], fill=(248, 248, 250))
    T(d, 960, 150, 'This year', 44, (110, 110, 120), f='reg'); T(d, 960, 235, '₹' + inr(4011019 * e(t, 0, .75)), 88, GREEN, f='black')
    T(d, 330, 400, 'PAYMENTS,', 84, CREAM, e(t, .25, .35), 'black'); T(d, 330, 500, 'NOT TAX', 84, GOLD, e(t, .3, .4), 'black')
    T(d, 1590, 450, 'Illustration', 36, (150, 136, 120), f='reg'); return out(im)


def g_clues0(t, D):
    im, d = scene('dark')
    if t > .05: box(d, 600, 500, 1, 0, glow=.5 + .5 * math.sin(t * D * 5))
    if t > .22: box(d, 1320, 500, 2, 0, glow=.5 + .5 * math.sin(t * D * 5 + 1))
    return out(im)


def _clue(a, b):
    def f(t, D):
        im, d = scene('dark'); o1, o2 = a(t), b(t)
        box(d, 600, 500, 1, o1, body1(d), glow=.6 if o2 == 0 else 0); box(d, 1320, 500, 2, o2, body2(d), glow=.6 if o2 > 0 else 0)
        return out(im)
    return f


def g_puff(t, D):
    im, d = scene('paper'); d.rectangle([0, 700, W, H], fill=(214, 160, 50, 235)); rng = np.random.default_rng(4)
    for j in range(46):
        x = rng.uniform(0, W); ph = (rng.uniform() + t * 2) % 1; r = rng.uniform(5, 15); y = 1080 - ph * 380
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 235, 170, 190), width=3)
    k = e(t, .3, .8); w, h = 250 + 40 * k, 34 + 250 * k; paste(im, puri_s().resize((int(2 * w), int(2 * h))), 960, 700 - h * .45)
    if t > .25:
        for g in (-60, -30, 0, 30, 60):
            s, c = math.sin(math.radians(g)), math.cos(math.radians(g)); x, y = 960 + s * w * .25, 700 - h * .3; L = h * .6
            d.line([x, y, x + s * L, y - c * L], fill=(255, 255, 255, 220), width=9)
            d.ellipse([x + s * L - 12, y - c * L - 12, x + s * L + 12, y - c * L + 12], fill=(255, 255, 255, 235))
    T(d, 960, 110, 'WATER TURNS TO STEAM', 92, RED, e(t, .35, .45), 'black'); return out(im)


ROWS = [('Potato, 2 kg', '₹70'), ('Onions', '₹60'), ('Black gram', '₹30'), ('Mint, coriander', '₹33'), ('Spices, tamarind, flour', '+')]


def ledger(stage):
    def f(t, D):
        im, d = scene('ledger'); T(d, 320, 70, 'One stall, one day', 64, RED, f='hand', anchor='lm')
        for j, (a, b) in enumerate(ROWS):
            y = 172 + j * 84; T(d, 320, y, a, 52, INK, f='hand', anchor='lm'); T(d, 1250, y, b, 52, INK, f='hand', anchor='rm')
        d.line([320, 590, 1260, 590], fill=INK, width=5); a = e(t, .15, .35) if stage == 0 else 1
        T(d, 320, 644, 'Ingredients, total', 58, INK, a, 'hand', 'lm'); T(d, 1250, 644, '₹270', 70, RED, a, 'hand', 'rm')
        if stage >= 1:
            a = e(t, .15, .4) if stage == 1 else 1
            T(d, 320, 728, 'Sales', 58, INK, a, 'hand', 'lm'); T(d, 1250, 728, 'about ₹1,000', 70, GREEN, a, 'hand', 'rm')
        if stage >= 2 and pop(t, .2):
            T(d, 1590, 400, '₹22,500', 96 * pop(t, .2), RED, f='hand'); T(d, 1590, 500, 'a month, on paper', 42, INK, f='hand')
            T(d, 1590, 580, '(before wages)', 42, INK, e(t, .5, .6), 'hand'); d.arc([1320, 290, 1870, 660], -90, -90 + 360 * e(t, .35, .7), fill=RED, width=9)
        return out(im)
    return f


def g_calc(t, D):
    im, d = scene('ledger'); T(d, 960, 260, '₹40,11,019', 120, INK, e(t, 0, .12), 'hand'); T(d, 960, 420, '÷ 365 days', 84, INK, e(t, .2, .32), 'hand')
    d.line([560, 510, 560 + 800 * e(t, .35, .5), 510], fill=RED, width=8)
    if t > .5: T(d, 960, 650, 'about ₹11,000 a day', 104 * max(pop(t, .5), .1), RED, 1, 'hand')
    return out(im)


def g_blank(t, D):
    im, d = scene('ledger'); s = 'Do the maths...'; T(d, 320, 420, s[:int(len(s) * e(t, .05, .7) + .5)], 120, INK, f='hand', anchor='lm'); return out(im)


def g_grid(t, D):
    im, d = scene('paper'); n = int(550 * e(t, .08, .75)); s = puri_s().resize((24, 24)); cols = 37
    for j in range(n):
        x, y = 70 + (j % cols) * 49.5, 230 + (j // cols) * 43
        d.ellipse([x - 21, y - 16, x + 21, y + 16], fill=(206, 210, 214), outline=(140, 144, 150), width=2); im.paste(s, (int(x - 12), int(y - 14)), s)
    T(d, 960, 110, f'{n} plates a day', 110, RED, f='black'); return out(im)


def g_fifty(t, D):
    im, d = scene('paper'); n = int(50 * e(t, .05, .6)); T(d, 960, 110, f'{n} plates  ×  ₹20', 110, RED, f='black')
    for j in range(n):
        x, y = 240 + (j % 10) * 160, 260 + (j // 10) * 140; plate(d, x, y, 66, 44)
        for q in range(6): puri(im, x - 30 + (q % 3) * 30, y - 12 + (q // 3) * 24, 15)
    return out(im)


def g_coin(t, D):
    im, d = scene('paper'); k = e(t, .3, .6); R = 270; a = 1 if k > .5 else 0
    for a0, a1, col, ox in ((-90, 0, RED, 100), (0, 270, GREEN, -60)):
        dy = -60 * k if col == RED else 20 * k
        d.pieslice([960 + ox * k - R, 450 + dy - R, 960 + ox * k + R, 450 + dy + R], a0, a1, fill=col + (255,), outline=CREAM, width=8)
    if k < .1: d.ellipse([960 - R, 450 - R, 960 + R, 450 + R], fill=GOLD + (255,), outline=INK, width=9); T(d, 960, 450, '₹20', 190, INK, f='black')
    T(d, 1165, 285, '₹5', 100, CREAM, a, 'black'); T(d, 830, 530, '₹15', 130, CREAM, a, 'black')
    T(d, 1560, 300, 'ingredients', 66, RED, e(t, .5, .65)); T(d, 340, 520, 'left over', 66, GREEN, e(t, .6, .75))
    T(d, 960, 820, 'roughly, for each ₹20 plate', 50, INK, e(t, .6, .75), 'hand'); return out(im)


def _puris(n0, n1, ta, tb, head0, head1, missing=False):
    def f(t, D):
        im, d = scene('paper'); plate(d, 960, 530, 720, 290); cols = 5 if n0 > 6 else 3
        for j in range(n0):
            x = 960 + ((j % cols) - (cols - 1) / 2) * 235; y = 440 + (j // cols) * 180; gone = 0
            if j >= n1: st = (tb - ta) / (n0 - n1); gone = e(t, ta + st * (j - n1), ta + st * (j - n1 + 1))
            if gone and missing: d.ellipse([x - 84, y - 84, x + 84, y + 84], outline=RED + (int(230 * gone),), width=7); T(d, x, y, '?', 100, RED, gone, 'black')
            puri(im, x, y - (0 if missing else 60 * gone), 88, 1 - gone)
        T(d, 960, 120, head1 if t > tb else head0, 104, RED, f='black'); return out(im)
    return f


def g_list(t, D):
    im, d = scene('paper'); hs = [.35, .22, .5, .86, .3, .64, .95, .42, .28, .78]; lim = 760 - 500 * .7
    for j, h in enumerate(hs):
        k = e(t, .03 * j, .03 * j + .25); over = h > .7; x = 210 + j * 160
        d.rectangle([x, 759 - 500 * h * k, x + 105, 760], fill=(RED if over and t > .55 else (86, 120, 150)) + (255,))
        if over and t > .6: T(d, x + 52, 705 - 500 * h, '!', 90, RED, f='black')
    d.line([130, 760, 1800, 760], fill=INK, width=6); d.line([130, lim, 130 + 1670 * e(t, .35, .55), lim], fill=RED, width=7)
    T(d, 160, lim - 46, '₹40 lakh a year', 56, RED, e(t, .45, .55), anchor='lm'); T(d, 960, 110, 'UPI PAYMENTS', 88, INK, f='black')
    T(d, 960, 830, 'Illustration, not real accounts', 34, (120, 100, 85), f='reg'); return out(im)


def g_sign(t, D):
    im, d = scene('dark'); sp, q = sprite(1100, 640); q.rectangle([10, 60, 1090, 630], fill=(186, 142, 92))
    for y in range(80, 630, 26): q.line([10, y, 1090, y], fill=(174, 130, 82), width=3)
    q.line([300, 62, 550, 4, 800, 62], fill=(220, 210, 190), width=6); T(q, 550, 220, 'UPI', 180, (40, 30, 28), f='hand'); T(q, 550, 460, 'NOT ACCEPTED', 108, RED, f='hand')
    k = e(t, 0, .25); paste(im, sp, 960, 440 - (1 - k) * 800, 1150, 1, 5 * math.sin(t * D * 2.4) * math.exp(-t * D * .5))
    T(d, 960, 845, 'Illustration', 34, (150, 136, 120), f='reg'); return out(im)


def coins(im, d, t, x0, sp, fade):
    for j in range(7):
        k = (t * sp + j / 7) % 1; x = x0 + k * 900; y = 470 + 40 * math.sin(k * 6 + j); a = min(1, k * 5) * fade(k); A = int(255 * max(0, a))
        d.ellipse([x - 46, y - 46, x + 46, y + 46], fill=GOLD + (A,), outline=CREAM + (A,), width=4); T(d, x, y, '₹', 56, INK, a)


def g_in(t, D):
    im, d = scene('dark'); paste(im, cart_s(), 1250, 500, 720); coins(im, d, t, 120, 1.6, lambda k: min(1, (1 - k) * 5)); return out(im)


def g_out(t, D):
    im, d = scene('dark'); paste(im, cart_s(), 560, 500, 640); coins(im, d, t, 820, 1.3, lambda k: 1 - k * 1.1); T(d, 1630, 460, '?', 330, GOLD, e(t, .4, .7), 'ser'); return out(im)


def _frame(label, sil=False):
    def f(t, D):
        im, d = scene('paper'); d.rectangle([670, 70, 1250, 720], fill=(120, 76, 40)); d.rectangle([725, 125, 1195, 665], fill=(70, 58, 50))
        if sil: d.ellipse([870, 210, 1050, 430], fill=DK); d.pieslice([770, 445, 1150, 885], 180, 360, fill=DK)
        d.rectangle([700, 100, 1220, 690], outline=GOLD, width=8)
        T(d, 960, 330 if sil else 400, '?', 130 if sil else 260, GOLD, e(t, .3, .5) if sil else 1, 'ser'); T(d, 960, 800, label, 88, RED, e(t, .1, .3), 'ser'); return out(im)
    return f


def g_cards(t, D):
    im, d = scene('paper')
    for j, s in enumerate(('NAME', 'DATE', 'PROOF')):
        x = 400 + j * 560; d.rectangle([x - 220, 230, x + 220, 730], fill=(252, 248, 236), outline=INK, width=5); T(d, x, 320, s, 80, INK, f='ser')
        for y in (430, 510, 590): d.line([x - 160, y, x + 160, y], fill=(190, 178, 160), width=4)
        p = pop(t, (.32, .55, .74)[j], .07)
        if p: sp, q = sprite(460, 200); q.rectangle([8, 8, 452, 192], outline=RED, width=12); T(q, 230, 98, 'NONE', 130, RED, f='black'); paste(im, sp, x, 520, 400 * p, 1, 12)
    return out(im)


def g_black(t, D): return np.zeros((H, W, 3), np.uint8)


def g_tag(t, D):
    im, _ = scene('dark'); paste(im, cart_s(), 700, 500, 780); k = e(t, .1, .4); sp, d = sprite(620, 300)
    d.polygon([(0, 150), (90, 10), (610, 10), (610, 290), (90, 290)], fill=(250, 236, 200), outline=INK); d.ellipse([60, 128, 104, 172], fill=DK)
    T(d, 350, 95, 'OWNER', 64, INK, f='ser'); T(d, 350, 195, 'THE BOSS', 88, RED, f='black')
    paste(im, sp, 1420, 430 - (1 - k) * 700, 640, 1, -6 + 8 * math.sin(t * D * 3) * math.exp(-t * D)); return out(im)


def bar(mode):
    def f(t, D):
        im, d = scene('paper'); x0, x1, y0, y1 = 210, 1710, 400, 590; xm = int(x0 + (x1 - x0) * .4); xc = (x0 + xm) / 2
        T(d, 960, 110, 'What the cart makes in a month', 60, INK, f='ser'); T(d, 960, 225, '₹22,500', 130, INK, f='black'); d.rectangle([x0, y0, x1, y1], fill=(226, 206, 160), outline=INK, width=6)
        if mode >= 1:
            a = int(190 * (e(t, .1, .4) if mode == 1 else 1))
            for x in range(xm + 10, x1 - 90, 46): d.line([x, y1 - 6, x + 90, y0 + 6], fill=(150, 110, 60, a), width=6)
            a = e(t, .1, .4) if mode == 1 else 1; T(d, (xm + x1) / 2, 660, 'his food, his bed,', 54, INK, a); T(d, (xm + x1) / 2, 730, 'other costs, and the boss', 54, INK, a)
        k = e(t, .1, .5) if mode == 0 else 1; d.rectangle([x0, y0, x0 + (xm - x0) * k, y1], fill=GREEN + (255,), outline=INK, width=6)
        T(d, xc, 495, '₹9,000', 100, CREAM, e(t, .3, .5) if mode == 0 else 1, 'black'); T(d, xc, 660, "Ajay's salary" if mode < 2 else 'Ajay: about 40%', 60, GREEN)
        if mode == 2: T(d, xc, 735, 'plus food and a bed', 46, INK, e(t, .4, .6))
        return out(im)
    return f


def g_torn(t, D):
    im, d0 = scene('dark'); sp, d = sprite(900, 460); d.rectangle([0, 0, 900, 460], fill=(226, 238, 222)); d.rectangle([24, 24, 876, 436], outline=GREEN, width=7)
    T(d, 380, 200, '₹9,000', 160, GREEN, f='black'); T(d, 380, 345, 'salary', 64, INK)
    edge = [(700, 0), (735, 70), (690, 140), (740, 220), (695, 300), (742, 380), (705, 460)]
    m = Image.new('L', sp.size, 0); ImageDraw.Draw(m).polygon([(0, 0)] + edge + [(0, 460)], fill=255)
    L, R = sp.copy(), sp.copy(); L.putalpha(m); R.putalpha(m.point(lambda v: 255 - v)); k = e(t, .35, .8)
    paste(im, L, 860, 460, 1000); paste(im, R, 860 + 130 * k, 460 + 60 * k, 1000, 1, -9 * k); T(d0, 1640, 300, '?', 260, RED, e(t, .5, .7), 'ser'); return out(im)


def g_three(t, D):
    im, d = scene('paper')
    for j, c in enumerate(((44, 104, 168), (184, 70, 44), (56, 128, 84))): paste(im, cart_s(c), 400 + j * 560, 480 + (1 - e(t, .08 + .16 * j, .3 + .16 * j)) * 900, 520)
    return out(im)


def g_income(t, D):
    im, d = scene('ledger'); T(d, 330, 160, 'Two people, three carts', 70, INK, f='hand', anchor='lm'); T(d, 330, 290, '₹20,000 to ₹25,000 a month', 88, GREEN, e(t, .05, .2), 'hand', 'lm')
    for j, s in enumerate(('Rent', 'Business costs', 'School fees')): T(d, 330, 440 + j * 100, '–  ' + s, 70, RED, e(t, .42 + .1 * j, .5 + .1 * j), 'hand', 'lm')
    T(d, 330, 790, 'Left to save: very little', 84, INK, e(t, .78, .9), 'hand', 'lm'); return out(im)


G = {'notice': g_notice, 'notice_back': g_notice_back, 'phone': g_phone, 'clues0': g_clues0, 'puff': g_puff, 'blank': g_blank, 'calc': g_calc, 'grid': g_grid,
     'led0': ledger(0), 'led1': ledger(1), 'led2': ledger(2), 'fifty': g_fifty, 'coin': g_coin, 'ten': _puris(10, 6, .42, .66, '₹20  =  10 puris', '₹20  =  6 puris'),
     'vad': _puris(6, 4, .15, .45, 'She expected 6', 'She says she got 4'), 'two': _puris(6, 4, 0, .2, 'TWO MISSING', 'TWO MISSING', True), 'list': g_list, 'sign': g_sign,
     'in': g_in, 'out': g_out, 'clue1a': _clue(lambda t: e(t, .5, 1) * .25, lambda t: 0), 'clue1': _clue(lambda t: .25 + .75 * e(t, 0, .25), lambda t: 0),
     'clue1b': _clue(lambda t: e(t, .1, .4), lambda t: 1), 'clue2': _clue(lambda t: 1, lambda t: e(t, .1, .8)), 'clues': _clue(lambda t: 1, lambda t: 1), 'inventor0': _frame('Inventor: ?'), 'inventor': _frame('Inventor: unknown'), 'nameless': _frame('His name?', True),
     'cards': g_cards, 'black': g_black, 'tag': g_tag, 'bar0': bar(0), 'bar1': bar(1), 'bar2': bar(2), 'torn': g_torn, 'three': g_three, 'income': g_income}


# ------------------------------------------------------------------ overlays
def tags(items):
    def f(d, im, t, D):
        for j, (s, p) in enumerate(items):
            k = min(1, pop(t, .12 + .3 * j, .1))
            if not k: continue
            y = 130 + j * 135; w = F('bold', 56).getlength(s) + F('black', 62).getlength(p) + 150
            d.rounded_rectangle([1850 - w, y - 54, 1850, y + 54], 16, fill=(250, 238, 206, 245), outline=RED + (255,), width=5)
            T(d, 1810, y, p, 62, RED, f='black', anchor='rm'); T(d, 1890 - w, y, s, 56, INK, anchor='lm')
    return f


def cross(d, im, t, D):
    a, b = e(t, .25, .45), e(t, .45, .65)
    if a: d.line([560, 180, 560 + 800 * a, 180 + 660 * a], fill=RED + (255,), width=44)
    if b: d.line([1360, 180, 1360 - 800 * b, 180 + 660 * b], fill=RED + (255,), width=44)


def words(s, y=140, size=100, col=GOLD, at=.1): return lambda d, im, t, D: T(d, 960, y, s, size, col, e(t, at, at + .1), 'black', halo=DK)
def illus(d, im, t, D): T(d, 50, 56, 'Illustration', 34, CREAM, .9, 'reg', 'lm', halo=DK)


def both(*fs):
    def f(d, im, t, D):
        for g in fs: g(d, im, t, D)
    return f


def stamp(s1, s2):
    def f(d, im, t, D):
        p = pop(t, .35, .08)
        if p:
            sp, q = sprite(1060, 320); q.rectangle([10, 10, 1050, 310], fill=(250, 244, 226, 238), outline=RED, width=14)
            T(q, 530, 110, s1, 96, RED, f='black'); T(q, 530, 230, s2, 60, INK); paste(im, sp, 960, 420, 1060 * p, 1, 6)
    return f


def clock(h0, h1):
    def f(d, im, t, D):
        h = h0 + (h1 - h0) * e(t, .15, .85); x, y, r = 1630, 280, 180; d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 242, 222, 240), outline=INK + (255,), width=12)
        for g in range(12): a = g * math.pi / 6; d.line([x + (r - 34) * math.sin(a), y - (r - 34) * math.cos(a), x + (r - 16) * math.sin(a), y - (r - 16) * math.cos(a)], fill=INK + (255,), width=7)
        a, m = h * math.pi / 6, (h % 1) * 2 * math.pi
        d.line([x, y, x + 88 * math.sin(a), y - 88 * math.cos(a)], fill=INK + (255,), width=14); d.line([x, y, x + 132 * math.sin(m), y - 132 * math.cos(m)], fill=RED + (255,), width=8)
        n = int(h + .01) % 24; T(d, x, y + r + 58, f'{(n - 1) % 12 + 1} {"AM" if n < 12 else "PM"}', 66, CREAM, f='black', halo=DK)
    return f


def spot(d, im, t, D):
    """Darkens the seller on the left of G4 and keeps the cart lit."""
    k = e(t, 0, .5); a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    m = np.clip(np.exp(-(((xx - 1230) / 430.) ** 2 + ((yy - 560) / 330.) ** 2)) * 1.35, .1, 1)[..., None]
    im.paste(Image.fromarray((a * (1 - k + k * m)).astype(np.uint8)))


OV = {'cross': cross, 'potato': tags([('Potato', '₹70')]), 'onion': tags([('Onions', '₹60')]), 'gram': tags([('Black gram', '₹30')]), 'mint': tags([('Mint, coriander', '₹33')]),
      'spice': tags([('Spices, tamarind, flour', '+')]), 'illus': illus, 'miss': words('SOMETHING IS MISSING'), 'sales': words('SALES ARE NOT PROFIT'),
      'vad25': words('Reported, September 2025', 80, 50, CREAM, 0), 'waive': stamp('OLD DUES WAIVED', 'if they register for GST'), 'c17': words('17th CENTURY', 130, 120),
      'notyet': stamp('NOT IN INDIA YET', 'the potato came in the 1600s'), 'spot': both(spot, words("HE DOESN'T OWN THE CART", 120, 92, GOLD, .35), illus),
      'c38': clock(15, 20), 'c412': clock(4, 24), 'ask': words('ASK HIS NAME', 160, 130, GOLD, .1)}

if __name__ == '__main__':
    ns = list(G); s = np.zeros((7 * 204, 6 * 362, 3), np.uint8)
    for j, n in enumerate(ns):
        y, x = (j // 6) * 204, (j % 6) * 362; s[y:y + 202, x:x + 360] = cv2.resize(G[n](.95, 4), (360, 202), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(HERE, 'build', 'gfx.jpg'), s, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(len(ns), ns)
