# Текстуры окружения: чистый рисунок, крупные формы, насыщенные палитры со сдвигом оттенка. 128 px на 4 м (32 px/м), точечная фильтрация.
#   python dev/tools/tex_juicy.py [папка для png и листа] → models/textures.js (window.__UGT)
# Материал честный: бетон — бетон, сталь — сталь, медь — медь; сочность даёт свет (vibe.json). Узор — только там, где он бывает в жизни (плитка, инкрустация).
# Правила: 5–7 цветов на палитру, тень уходит в соседний оттенок, блик и тень — полоски в 1–2 пикселя, шума нет, только редкие крупные мазки.
import base64, io, json, os, sys, zlib
import numpy as np
from PIL import Image
MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'models')
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
math_cos, math_sin = np.cos, np.sin
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
OUT = {}


def ramp(*stops, n=7):
    P = np.array([hx(s) for s in stops]); t = np.linspace(0, len(P) - 1, n); i = np.minimum(t.astype(int), len(P) - 2); f = (t - i)[:, None]; return P[i] * (1 - f) + P[i + 1] * f


class T:
    """холст: v — светлота 0..1 внутри палитры, r — номер палитры; всё рисуется по модулю размера, поэтому бесшовно"""
    def __init__(s, name, pal, n=128, v=.5): s.name, s.n, s.p = name, n, [pal]; s.v = np.full((n, n), float(v)); s.r = np.zeros((n, n), int); s.Y, s.X = np.mgrid[0:n, 0:n]; s.R = np.random.default_rng(zlib.crc32(name.encode()))
    def pal(s, p): s.p.append(p); return len(s.p) - 1
    def m(s, x, y, w, h): return (((s.X - x) % s.n) < w) & (((s.Y - y) % s.n) < h)
    def put(s, k, v=None, r=None, a=None):
        if v is not None: s.v[k] = v
        if a is not None: s.v[k] += a
        if r is not None: s.r[k] = r
        return s
    def rect(s, x, y, w, h, v=None, r=None, a=None): return s.put(s.m(x, y, w, h), v, r, a)
    def grad(s, x, y, w, h, g):
        """плавный переход сверху вниз: верх светлее на g, низ темнее — даёт полосы палитры, как кистью"""
        k = s.m(x, y, w, h); s.v[k] += (g * (1 - 2 * ((s.Y - y) % s.n) / max(1, h - 1)))[k]; return s
    def gradx(s, x, y, w, h, f):
        k = s.m(x, y, w, h); s.v[k] += f(((s.X - x) % s.n) / max(1, w - 1))[k]; return s
    def bev(s, x, y, w, h, hi=.3, lo=-.3, t=1):
        for i in range(t): s.rect(x + i, y + i, w - 2 * i, 1, a=hi).rect(x + i, y + i + 1, 1, h - 2 * i - 1, a=hi * .6); s.rect(x + i, y + h - 1 - i, w - 2 * i, 1, a=lo).rect(x + w - 1 - i, y + i, 1, h - 2 * i - 1, a=lo * .7)
        return s
    def sink(s, x, y, w, h, hi=.22, lo=-.32, t=1): return s.bev(x, y, w, h, lo, hi, t)
    def d1(s, cx, cy): n = s.n; dx = np.abs((s.X - cx + n / 2) % n - n / 2); dy = np.abs((s.Y - cy + n / 2) % n - n / 2); return dx, dy
    def dia(s, cx, cy, r, v=None, r_=None, a=None, t=0):
        dx, dy = s.d1(cx, cy); d = dx + dy; return s.put((d <= r) & (d > r - t if t else d >= 0), v, r_, a)
    def disc(s, cx, cy, r, v=None, r_=None, a=None, t=0):
        dx, dy = s.d1(cx, cy); d = np.hypot(dx, dy); return s.put((d <= r) & (d > r - t if t else d >= 0), v, r_, a)
    def bolt(s, x, y, v=.95, dk=.12): return s.rect(x, y, 3, 3, dk).rect(x, y, 2, 2, v)
    def strokes(s, k, n, w, h, a):
        """редкие крупные мазки: прямоугольники в пределах маски"""
        for _ in range(n):
            x, y = s.R.integers(0, s.n, 2); ww, hh = s.R.integers(*w), s.R.integers(*h); q = s.m(x, y, ww, hh) & k; s.v[q] += a * (1 if s.R.random() < .5 else -1)
        return s
    def save(s, dith=.28, sat=1.06, al=None):
        n = s.n; b = np.tile(BAYER, (n // 4, n // 4)); c = np.zeros((n, n, 3))
        for i, p in enumerate(s.p): k = np.clip(np.round(s.v * (len(p) - 1) + b * dith), 0, len(p) - 1).astype(int); q = s.r == i; c[q] = p[k[q]]
        g = c.mean(2, keepdims=True); c = np.clip(g + (c - g) * sat, 0, 255).astype(np.uint8); im = Image.fromarray(c); f = io.BytesIO()
        if al is not None: im = Image.fromarray(np.dstack([c, (al * 255).astype(np.uint8)])); im.save(f, 'PNG', optimize=True); OUT[s.name] = (f.getvalue(), im); return s
        im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f, 'PNG', optimize=True); OUT[s.name] = (f.getvalue(), im); return s


# ---------- палитры: тень → основа → блик; тень всегда со сдвигом к соседнему оттенку
CONC, SHEET = ramp('#22263c', '#4a5266', '#848a92', '#ccc8bc'), ramp('#503c50', '#a4805c', '#dcb880', '#fff0c8')
RED, GOLD, CREAM = ramp('#3c0424', '#9c0c28', '#dc2430', '#ff9478'), ramp('#402010', '#9c6414', '#e4a828', '#fff0a0'), ramp('#5c4450', '#b89470', '#f0d8a4', '#fff8e0')
STEEL, IRON, GRAPH = ramp('#1c2034', '#48546c', '#8494a4', '#dce4e4'), ramp('#0c1018', '#1c2a30', '#36504c', '#7c9888'), ramp('#080810', '#1a1c28', '#343848', '#6c7484')
COP, COPD, BRICK = ramp('#300a1c', '#8c341c', '#d8743c', '#ffd088'), ramp('#1c0a18', '#582418', '#a0542c', '#eca85c'), ramp('#1c0c18', '#4c201c', '#904828', '#d89058')
WOOD, WOODD, AMB = ramp('#3a1420', '#904c20', '#d48c3c', '#ffdc94'), ramp('#260e18', '#5c2c18', '#9c5828', '#e0a05c'), ramp('#7a2000', '#d86800', '#ffa81c', '#fff0a0')
SAND, GRASS, GRASD = ramp('#b88850', '#e4c07c', '#ffe4ac', '#fff8dc'), ramp('#0c3430', '#247034', '#5ca830', '#c8e058'), ramp('#082a30', '#14543c', '#348040', '#88c04c')
ROCK, STONE, WHITE = ramp('#3c2c48', '#84706c', '#c8a884', '#fce8bc'), ramp('#54404c', '#a88060', '#e0bc88', '#fff0cc'), ramp('#7890b8', '#c8d4dc', '#f6f0e0', '#ffffff')
AQUA, MARB, GREEN = ramp('#0c4c8c', '#1c9cc4', '#68dcdc', '#e4fff4'), ramp('#0a0a14', '#20202e', '#42425a', '#9c9cb4'), ramp('#06201c', '#0e4434', '#248058', '#8cd09c')


# ---------- завод (уровень 1, арена)
def sheet(n, pal):
    """профнастил: вертикальная волна, нахлёст листов через 4 м по высоте и 2 м по ширине, саморезы"""
    t = T(n, pal)
    for x in range(0, 128, 16): t.rect(x, 0, 16, 128, .5).rect(x, 0, 2, 128, .78).rect(x + 2, 0, 6, 128, .62).rect(x + 8, 0, 2, 128, .42).rect(x + 10, 0, 5, 128, .34).rect(x + 15, 0, 1, 128, .2)
    for x in (0, 64): t.rect(x, 0, 1, 128, .08).rect(x + 1, 0, 1, 128, .9)
    t.grad(0, 0, 128, 128, .05).rect(0, 120, 128, 1, .06).rect(0, 121, 128, 1, .9).rect(0, 122, 128, 3, a=-.1)
    for x in range(4, 128, 16): t.bolt(x, 116, .9, .1); t.bolt(x, 4, .9, .1)
    t.strokes(t.v > .1, 8, (6, 16), (3, 8), .05); return t


sheet('ribs', SHEET).save()
# крашеный низ стены: красная эмаль, белая полоса, тёмный плинтус (нижние 2 м)
t = T('dado', RED, v=.5); q, k = t.pal(CREAM), t.pal(GRAPH); t.grad(0, 64, 128, 64, .1).rect(0, 64, 128, 1, .05, k).rect(0, 65, 128, 5, .8, q).rect(0, 70, 128, 1, .2, q).rect(0, 71, 128, 2, .16).rect(0, 119, 128, 9, .35, k).rect(0, 119, 128, 1, .8, k)
for x in range(0, 128, 64): t.rect(x, 71, 1, 48, .08).rect(x + 1, 73, 1, 46, .72); t.bolt(x + 4, 75); t.bolt(x + 58, 75); t.bolt(x + 4, 113); t.bolt(x + 58, 113)
t.rect(0, 0, 128, 64, .5).strokes(t.r == 0, 8, (10, 30), (2, 5), .06).save()


def slab(n, pal, acc, s=64, gap=.06, jit=.07, cor=True, ring=True):
    t = T(n, pal); q = t.pal(acc)
    for i, x in enumerate(range(0, 128, s)):
        for j, y in enumerate(range(0, 128, s)):
            t.rect(x, y, s, s, .46 + jit * (1 if (i + j) % 2 else -1)).rect(x, y, s, 1, gap).rect(x, y, 1, s, gap).bev(x + 1, y + 1, s - 1, s - 1, .24, -.2)
            if ring: t.rect(x + 7, y + 7, s - 13, s - 13, a=-.05).sink(x + 7, y + 7, s - 13, s - 13, .12, -.14)
    t.strokes(t.v > .25, 26, (6, 20), (2, 5), .06)
    if cor:
        for x in range(0, 128, s):
            for y in range(0, 128, s): t.dia(x, y, 9, .08, 0).dia(x, y, 7, .6, q).dia(x, y, 7, .95, q, t=1).dia(x, y, 2, .15, q)
    return t


t = slab('conc', CONC, STEEL, 64, .1, .04, cor=False, ring=False); t.v[(t.v > .34) & (t.v < .6)] = .5
for x, y in ((0, 0), (64, 64), (0, 64), (64, 0)): t.disc(x + 1, y + 1, 4, .15).disc(x + 1, y + 1, 3, .5, 1).rect(x, y, 2, 1, .9, 1)
t.strokes((t.r == 0) & (t.v > .4), 3, (8, 26), (2, 4), .13).save(dith=.12)


def plate(n, pal, acc):
    """рифлёный стальной лист: чечевица рядами, шов с заклёпками"""
    t = T(n, pal, v=.5)
    for x in (0, 64):
        for y in (0, 64): t.rect(x, y, 64, 64, .5 + (.04 if (x + y) % 128 else -.03)).rect(x, y, 64, 1, .05).rect(x, y, 1, 64, .05).bev(x + 1, y + 1, 63, 63, .24, -.22)
    for x in range(8, 128, 16):
        for y in range(8, 128, 16):
            if (x // 16 + y // 16) % 2: t.rect(x - 4, y - 1, 8, 2, a=.17).rect(x - 4, y + 1, 8, 1, a=-.15)
            else: t.rect(x - 1, y - 4, 2, 8, a=.15).rect(x + 1, y - 4, 1, 8, a=-.14)
    return t


plate('stl', STEEL, GOLD).save()
t = plate('plat', ramp('#1c2034', '#3c4860', '#707c90', '#ccd4d8'), GOLD); q = t.pal(GOLD); t.save()
# потолок цеха: профнастил между стальными балками
t = T('ceil', ramp('#101824', '#243440', '#445c64', '#8ca0a0'))
for x in range(0, 128, 16): t.rect(x, 0, 16, 128, .36).rect(x, 0, 8, 128, .46).rect(x, 0, 1, 128, .6).rect(x + 8, 0, 1, 128, .16)
t.rect(0, 0, 128, 14, .56).rect(0, 0, 128, 2, .9).rect(0, 12, 128, 2, .12).rect(0, 14, 128, 5, a=-.2); [t.bolt(x, 5, .95, .2) for x in range(4, 128, 16)]; t.save()
# потолок сироповарни: чугунные кессоны; биржа: чёрные кессоны с золотым кантом
def coffer(n, pal, acc, lw):
    t = T(n, pal, v=.2); q = t.pal(acc); t.rect(0, 0, 128, 128, .52).bev(0, 0, 128, 128, .22, -.25, 2).rect(14, 14, 100, 100, .34).sink(14, 14, 100, 100, .2, -.26, 3).rect(22, 22, 84, 84, .26)
    if lw: t.rect(14, 14, 100, lw, .6, q).rect(14, 114 - lw, 100, lw, .35, q).rect(14, 14, lw, 100, .55, q).rect(114 - lw, 14, lw, 100, .35, q)
    for k in range(6, 128, 16): t.bolt(k, 5, .9, .1); t.bolt(5, k, .9, .1)
    return t.strokes(t.r == 0, 8, (14, 40), (5, 10), .03)


t = coffer('cei', IRON, COP, 0); t.rect(22, 62, 84, 4, .48).rect(22, 62, 84, 1, .75).rect(62, 22, 4, 84, .48).rect(62, 22, 1, 84, .75).save(); coffer('exceil', GRAPH, GOLD, 2).save()
t = T('grt', STEEL, v=.02)
for k in range(0, 128, 16): t.rect(0, k, 128, 4, .42).rect(0, k, 128, 1, .75).rect(0, k + 3, 128, 1, .2)
for k in range(0, 128, 8): t.rect(k, 0, 3, 128, .52).rect(k, 0, 1, 128, .88).rect(k + 2, 0, 1, 128, .25)
for k in (0, 64): t.rect(0, k, 128, 6, .55).rect(0, k, 128, 1, .95).rect(0, k + 5, 128, 1, .1)
t.save()


# ---------- оборудование завода (уровень 1): 128 px на 2 м, кроме отмеченного
def glyph(txt, size, w, h):
    """маска надписи без сглаживания"""
    from PIL import ImageDraw, ImageFont
    im = Image.new('1', (w, h), 0); d = ImageDraw.Draw(im); d.fontmode = '1'; f = ImageFont.truetype('arialbd.ttf', size); b = d.textbbox((0, 0), txt, font=f); d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), txt, 1, font=f); return np.asarray(im)


def stamp(t, txt, size, x, y, w, h, v, r=None): k = np.zeros((t.n, t.n), bool); k[y:y + h, x:x + w] = glyph(txt, size, w, h); return t.put(k, v, r)


# станина: воронёная сталь, крышки на болтах, жалюзи
t = T('frm', ramp('#12141f', '#2c3444', '#515d70', '#9cabb8'))
for x in (0, 64):
    for y in (0, 64):
        t.rect(x, y, 64, 64, .46).grad(x, y, 64, 64, .1).bev(x, y, 64, 64, .28, -.3).rect(x + 6, y + 6, 52, 52, a=-.06).sink(x + 6, y + 6, 52, 52, .12, -.16)
        if (x + y) % 128:
            for k in range(5): t.rect(x + 16, y + 16 + k * 7, 32, 3, .08).rect(x + 16, y + 19 + k * 7, 32, 1, .8)
        [t.bolt(x + a, y + b) for a, b in ((9, 9), (52, 9), (9, 52), (52, 52))]
t.save()
# красный кожух пресса: литые рёбра, заклёпки, табличка
t = T('mach', RED); q, k_ = t.pal(CREAM), t.pal(GRAPH)
for x in (0, 64):
    t.rect(x, 0, 64, 128, .5).grad(x, 0, 64, 128, .16).rect(x, 0, 8, 128, .68).rect(x, 0, 1, 128, .95).rect(x + 7, 0, 1, 128, .2).rect(x + 56, 0, 8, 128, .4).rect(x + 63, 0, 1, 128, .06)
    for y in range(4, 128, 12): t.bolt(x + 2, y, .98, .12)
for y in (0, 108): t.rect(0, y, 128, 14, .6).rect(0, y, 128, 1, .95).rect(0, y + 13, 128, 1, .08).rect(0, y + 14, 128, 2, a=-.2)
t.rect(16, 40, 34, 22, .8, q).bev(16, 40, 34, 22, .15, -.4).rect(20, 45, 26, 4, .2, k_).rect(20, 52, 18, 3, .3, k_)
t.strokes(t.r == 0, 10, (4, 16), (2, 4), .06).save()
# жёлтая стойка: швеллер, болты, накладки
t = T('machy', ramp('#4c2410', '#94600c', '#c8901c', '#f0cc70')); k_ = t.pal(GRAPH)
for x in (0, 64): t.rect(x, 0, 64, 128, .52).rect(x, 0, 12, 128, .72).rect(x, 0, 1, 128, .98).rect(x + 11, 0, 1, 128, .25).rect(x + 12, 0, 40, 128, .42).rect(x + 12, 0, 3, 128, .26).rect(x + 52, 0, 12, 128, .6).rect(x + 52, 0, 1, 128, .9).rect(x + 63, 0, 1, 128, .06)
for y in (0, 64): t.rect(0, y, 128, 14, .6).bev(0, y, 128, 14, .3, -.3); [t.bolt(x, y + 5, 1, .1) for x in range(5, 128, 16)]
t.strokes(t.v > .2, 12, (3, 9), (4, 12), .07).save()
# пластиковый ящик под бутылки, модуль 1×0,5 м
t = T('case', ramp('#34041c', '#8c0c24', '#d42030', '#ff8068')); q, k_ = t.pal(CREAM), t.pal(GRAPH)
for x in (0, 64):
    for y in range(0, 128, 32):
        t.rect(x, y, 64, 32, .52).bev(x, y, 64, 32, .32, -.36).rect(x + 4, y + 4, 56, 2, a=.14); [t.rect(x + 6 + i * 14, y + 10, 10, 17, .08, k_).rect(x + 6 + i * 14, y + 10, 10, 1, .02, k_).rect(x + 8 + i * 14, y + 12, 3, 15, .45, k_) for i in range(4)]
        t.rect(x + 22, y + 14, 20, 9, .8, q).rect(x + 22, y + 22, 20, 1, .3, q).rect(x + 26, y + 17, 12, 3, .5, 0)
t.save()
# деревянный ящик 2×2 м (UV 0..1): рама, раскос, уголки, клеймо-крышка
t = T('crate1', ramp('#34161c', '#8a5428', '#cc9448', '#ffe0a0')); q, g = t.pal(STEEL), t.pal(RED)
for y in range(0, 128, 18): t.rect(0, y, 128, 18, .44 + t.R.random() * .12).rect(0, y, 128, 1, .7).rect(0, y + 16, 128, 2, .06); [t.rect(int(t.R.integers(16, 110)), y + int(t.R.integers(3, 14)), int(t.R.integers(12, 36)), 1, a=-.16) for _ in range(3)]
dg = np.abs((t.X - t.Y)) < 9; t.v[dg] = .56; t.v[(t.X - t.Y == 8)] = .1; t.v[(t.X - t.Y == -8)] = .8
for a in ((0, 0, 128, 16), (0, 112, 128, 16), (0, 0, 16, 128), (112, 0, 16, 128)): t.rect(*a, .58).bev(*a, .24, -.3)
t.disc(64, 64, 27, .5, g).disc(64, 64, 27, .9, g, t=2).disc(64, 64, 19, .72, 0); an = np.arctan2(t.Y - 64, t.X - 64); rr = np.hypot(t.X - 64, t.Y - 64); k = (rr > 26) & (rr < 31) & (np.sin(an * 21) > 0); t.put(k, .5, g); stamp(t, 'ГАЗ', 17, 44, 52, 40, 24, .5, g)
for x in (0, 104):
    for y in (0, 104): t.rect(x, y, 24, 24, .5, q).bev(x, y, 24, 24, .3, -.3); [t.bolt(x + a, y + b, .98, .1) for a in (4, 16) for b in (4, 16)]
t.save()
# электрошкаф 2,4 м: манометры, лампы, рубильник, жалюзи
t = T('cab1', ramp('#06201c', '#12503c', '#2c8c64', '#98dcb0')); q, k_, g, y_ = t.pal(CREAM), t.pal(GRAPH), t.pal(RED), t.pal(AMB)
for x in (0, 64):
    t.rect(x, 0, 64, 128, .5).grad(x, 0, 64, 128, .12).bev(x, 0, 64, 128, .3, -.34).rect(x + 4, 4, 56, 120, a=-.04).sink(x + 4, 4, 56, 120, .14, -.18)
    for c in (x + 20, x + 44): t.disc(c, 24, 10, .12, k_).disc(c, 24, 8, .78, q).disc(c, 24, 1, .1, k_); [t.rect(c - 6 + i * 4, 18, 1, 2, .1, k_) for i in range(4)]; [t.rect(c + i, 24 - i, 1, 1, .5, g) for i in range(6)]
    for i, p_ in enumerate((g, y_, 0)): t.disc(x + 18 + i * 14, 46, 4, .1, k_).disc(x + 18 + i * 14, 46, 3, .85, p_)
    t.rect(x + 12, 58, 40, 20, .2, k_).bev(x + 12, 58, 40, 20, .25, -.1); [t.rect(x + 17 + i * 9, 62, 4, 12, .75, q).rect(x + 17 + i * 9, 62, 4, 5, .55, g) for i in range(4)]
    for i in range(6): t.rect(x + 14, 90 + i * 5, 36, 2, .1).rect(x + 14, 92 + i * 5, 36, 1, .75)
    t.rect(x + 56, 56, 3, 18, .85, q); [t.bolt(x + a, b) for a in (7, 54) for b in (7, 118)]
t.save()
# нержавеющий бак, 4 м: обечайки, швы, красный пояс
t = T('tank1', ramp('#2c3448', '#6c7c90', '#b4c0c8', '#f4faf8')); g, q = t.pal(RED), t.pal(CREAM)
for x in range(0, 128, 32): t.rect(x, 0, 32, 128, .5).gradx(x, 0, 32, 128, lambda u: .2 * (1 - (2 * u - .8) ** 2) - .06).rect(x, 0, 1, 128, .2).rect(x + 1, 0, 1, 128, .85)
for y in (0, 64): t.rect(0, y, 128, 3, .3).rect(0, y, 128, 1, .9).rect(0, y + 3, 128, 2, a=-.14); [t.bolt(x, y + 6, .98, .25) for x in range(4, 128, 16)]
t.rect(0, 84, 128, 22, .5, g).rect(0, 84, 128, 1, .95, g).rect(0, 105, 128, 1, .1, g).rect(0, 88, 128, 2, .85, q).rect(0, 100, 128, 2, .85, q).rect(0, 106, 128, 2, a=-.2); t.save()
# ферма (нижние 24 ряда = 0,75 м): раскосы между поясами
t = T('lat', ramp('#0c0e16', '#242a38', '#465266', '#94a4b4'), v=.04); yy = 127 - t.Y; xx = t.X % 32; k = (yy > 3) & (yy < 22); t.put(k & (np.abs(xx - (yy - 3) * 16 / 19) < 2.2), .5).put(k & (np.abs(32 - xx - (yy - 3) * 16 / 19) < 2.2), .62).put(k & (np.abs(xx - (yy - 3) * 16 / 19 + 2) < .6), .85)
t.put((yy <= 4) | ((yy >= 20) & (yy <= 24)), .5).put(yy == 4, .9).put(yy == 24, .9).put(yy == 0, .15).put(yy == 20, .15).put(yy > 24, .42); [t.bolt(x, y, .95, .15) for x in range(0, 128, 16) for y in (105, 124)]; t.save()
# труба (серая, красится цветом материала): фланцы через 2 м, блик вдоль
t = T('pipe1', ramp('#4c4c60', '#8c8c98', '#c8c8cc', '#ffffff')); t.gradx(0, 0, 128, 128, lambda u: .42 * np.cos(u * 2 * np.pi) + 0); t.v = np.clip(t.v, .08, .95); t.rect(26, 0, 6, 128, a=.16)
for y in (0, 64): t.rect(0, y, 128, 9, a=.16).rect(0, y, 128, 1, a=.3).rect(0, y + 8, 128, 1, .02).rect(0, y + 9, 128, 2, a=-.22).rect(0, y + 4, 128, 1, a=-.2); [t.bolt(x, y + 2, 1, .1) for x in range(4, 128, 16)]
t.save()
# заводское окно 4×3 м: переплёт, закат, трубы завода
n_ = 128; t = T('winf', ramp('#1c2448', '#3c4c90', '#e0704c', '#ffd078', n=9)); t.v = np.clip(.08 + (t.Y / 127) ** 1.5 * .9, 0, 1); k_ = t.pal(GRAPH)
for x, w, h in ((8, 12, 62), (26, 9, 78), (44, 30, 34), (80, 12, 70), (100, 24, 42)): t.rect(x, 128 - h, w, h, .16, k_).rect(x, 128 - h, w, 1, .5, k_)
for x, y in ((12, 78), (50, 104), (58, 104), (66, 104), (84, 80), (106, 98), (114, 98), (106, 108)): t.rect(x, y, 3, 3, .95, 0)
for x in range(0, 129, 32): t.rect(x - 2, 0, 4, 128, .34, k_).rect(x - 2, 0, 1, 128, .7, k_)
for y in range(0, 129, 32): t.rect(0, y - 2, 128, 4, .34, k_).rect(0, y - 2, 128, 1, .7, k_)
for i in range(4):
    for j in range(4): t.put(t.m(i * 32 + 2, j * 32 + 2, 28, 28) & (np.abs((t.X - i * 32) + (t.Y - j * 32) - 22) < 3) & (t.r == 0), a=.12)
t.save()
t = T('sky1', ramp('#2c3c74', '#5068ac', '#8c9cd4', '#dce4fa')); t.v[:] = .5; k_ = t.pal(GRAPH)
for x in (0, 64):
    for y in range(0, 128, 32): t.rect(x, y, 64, 32, .5 + (t.R.random() - .5) * .3).put(t.m(x, y, 64, 32) & (np.abs((t.X - x) - (t.Y - y) - 14) < 5), a=.25).rect(x, y, 64, 3, .3, k_).rect(x, y, 64, 1, .65, k_)
    t.rect(x - 2, 0, 5, 128, .3, k_).rect(x - 2, 0, 1, 128, .65, k_)
t.save()
# лента конвейера: резина, планки, стрелки хода, жёлтая кромка
def belt(name, vert):
    t = T(name, ramp('#0a0a12', '#20222c', '#3c404c', '#747c88')); g = t.pal(GOLD); t.v[:] = .36
    for x in range(0, 128, 16): t.rect(x, 0, 5, 128, .56).rect(x, 0, 1, 128, .85).rect(x + 4, 0, 1, 128, .12).rect(x + 5, 0, 2, 128, .2)
    for c in (32, 96): k = (np.abs(t.Y - 64) < 22) & (((t.X - c) % 128 - np.abs(t.Y - 64)) % 128 < 9); t.put(k & (t.v > .3), .5, g)
    t.rect(0, 2, 128, 5, .5, g).rect(0, 121, 128, 5, .5, g).rect(0, 2, 128, 1, .9, g).rect(0, 121, 128, 1, .9, g)
    if vert: t.v, t.r = t.v.T.copy(), t.r.T.copy()
    return t.save()


belt('beltx', 0); belt('beltz', 1)
# шлюз 6×5 м (UV 0..1): две створки, полосы, надпись
t = T('doorp', ramp('#1c2030', '#48546c', '#8090a4', '#dce8ec'), 256); g, k_, q = t.pal(GOLD), t.pal(GRAPH), t.pal(RED)
for x in (0, 128):
    t.rect(x, 0, 128, 256, .5).grad(x, 0, 128, 256, .1).bev(x, 0, 128, 256, .25, -.3, 2)
    for y in (46, 122): t.rect(x + 16, y, 96, 62, a=-.08).sink(x + 16, y, 96, 62, .2, -.28, 2); [t.bolt(x + a, y + b) for a, b in ((20, 4), (104, 4), (20, 54), (104, 54))]
t.rect(126, 0, 4, 256, .05);
for y in (8, 214):
    k = t.m(0, y, 256, 34); t.put(k, .55, g); t.put(k & (((t.X + t.Y) % 48) < 24), .2, k_); t.rect(0, y, 256, 2, .9, g).rect(0, y + 32, 256, 2, .1, k_)
t.rect(62, 84, 132, 52, .5, q).bev(62, 84, 132, 52, .35, -.35, 2); stamp(t, 'ШЛЮЗ', 40, 62, 84, 132, 52, .98, t.pal(CREAM)); t.save()
# диск карусели (UV круга): секторы, рифление, жёлтая кромка
t = T('disc1', ramp('#14182a', '#343e50', '#606e80', '#b4c0c8'), 256); g, k_, q = t.pal(GOLD), t.pal(GRAPH), t.pal(RED); rr = np.hypot(t.X - 127.5, t.Y - 127.5); an = np.arctan2(t.Y - 127.5, t.X - 127.5); t.v = np.where(np.floor(an / np.pi * 8).astype(int) % 2, .52, .4); t.put((np.abs(np.sin(an * 8)) * rr < 1.6), .1)
for a, b, v in ((40, 43, .85), (43, 45, .1), (78, 80, .85), (80, 82, .1), (112, 114, .85)): t.put((rr >= a) & (rr < b), v)
for x in range(4, 256, 12):
    for y in range(4, 256, 12):
        d = np.hypot(x - 127, y - 127)
        if 48 < d < 108: (t.rect(x, y, 6, 2, a=.2) if (x // 12 + y // 12) % 2 else t.rect(x + 2, y - 2, 2, 6, a=.18))
k = (rr >= 115) & (rr < 124); t.put(k, .55, g); t.put(k & (np.sin(an * 24) > 0), .15, k_); t.put(rr >= 124, .2, k_); k = (rr > 84) & (rr < 108); t.save()
# наклейки на пол (с прозрачностью): номера цехов, рамка опасной зоны, слив, стрелка
def decal(name, pal, f, n=128): t = T(name, pal, n, .3); al = f(t).astype(float); return t.save(al=al * (np.random.default_rng(3).random((n, n)) > .05))


YP = ramp('#4c3014', '#8c6420', '#b08830', '#d0b060')
for i in '123': decal('d_' + i, YP, lambda t: (lambda rr: ((rr > 54) & (rr < 61)) | glyph('№' + i, 64, 128, 128))(np.hypot(t.X - 64, t.Y - 64)))
decal('d_haz', YP, lambda t: (np.maximum(np.abs(t.X - 63.5), np.abs(t.Y - 63.5)) > 53) & (((t.X + t.Y) % 16) < 9))
decal('d_arr', YP, lambda t: ((np.abs(t.X - 64) < 12) & (t.Y > 52) & (t.Y < 120)) | ((t.Y >= 8) & (t.Y <= 56) & (np.abs(t.X - 64) < (t.Y - 8) * .9)))
def drain(t): rr = np.hypot(t.X - 63.5, t.Y - 63.5); t.v = np.where(rr > 52, .6, np.where((t.X % 16) < 7, .55, .04)); t.put((rr > 58), .3).put((rr > 50) & (rr < 52), .9); return rr < 62


decal('d_drain', STEEL, drain)
WP = ramp('#8c8484', '#c8c0b4', '#ece4d4', '#fff8e8')
def heli(t): t.v[:] = .6; rr = np.hypot(t.X - 127.5, t.Y - 127.5); g = t.pal(YP); t.put((rr > 92) & (rr < 100), .45, g); return ((rr > 108) & (rr < 122)) | ((rr > 92) & (rr < 100)) | ((np.abs(np.abs(t.X - 127.5) - 38) < 13) & (np.abs(t.Y - 127.5) < 66)) | ((np.abs(t.X - 127.5) < 40) & (np.abs(t.Y - 127.5) < 13))
def rose(t):
    t.v[:] = .5; X, Y = t.X - 127.5, t.Y - 127.5; rr = np.hypot(X, Y); an = np.arctan2(Y, X); g, n_ = t.pal(GOLD), t.pal(ramp('#1c0c14', '#3c1c18', '#5c2c1c', '#8c5030')); al = ((rr > 104) & (rr < 122)); t.put(al, .5, n_); k = (rr > 104) & (rr < 107) | (rr > 119) & (rr < 122); t.put(k, .55, g)
    for i in range(16): a = i * np.pi / 8; L = (100, 40, 64, 40)[i % 4]; u, w = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a); W = (15, 7, 10, 7)[i % 4] * (1 - u / L); k = (u > 0) & (u < L) & (np.abs(w) < W); t.put(k & (w < 0), .62, g).put(k & (w >= 0), .45, n_); al |= k
    k = rr < 17; t.put(k, .5, g).put(rr < 12, .5, n_).put(rr < 5, .7, g); return al | k
decal('d_heli', WP, heli, 256); decal('d_rose', WP, rose, 256)
def porth(t): rr = np.hypot(t.X - 63.5, t.Y - 63.5); an = np.arctan2(t.Y - 63.5, t.X - 63.5); g, w_ = t.pal(GOLD), t.pal(ramp('#b85c10', '#f0a030', '#ffd880', '#fff8d8')); t.put(rr < 62, .5, g).put((rr < 62) & (t.X + t.Y < 110), .85, g).put((rr > 59), .1, g).put((rr > 42) & (rr < 46), .08, g).put(rr <= 42, .6, w_).put((rr <= 42) & (t.Y > 74 + t.X * .1), .34, w_).put((rr <= 42) & (np.abs(t.X + t.Y - 104) < 7), .95, w_); [t.disc(int(63.5 + np.cos(a) * 52), int(63.5 + np.sin(a) * 52), 4, .95, g).disc(int(64.5 + np.cos(a) * 52), int(64.5 + np.sin(a) * 52), 2, .2, g) for a in np.arange(8) * np.pi / 4]; return rr < 62
t = T('d_port', GOLD, 128, .5); al = porth(t).astype(float); t.save(al=al, dith=.2)

# ---------- цистерны (уровень 2)
def plates(n, pal):
    t = T(n, pal)
    for y, o in ((0, 0), (64, 32)):
        for x in (o, o + 64):
            t.rect(x, y, 64, 64, .48).grad(x, y, 64, 64, .16).bev(x, y, 64, 64, .3, -.34, 1).rect(x + 63, y, 1, 64, .03).rect(x, y + 63, 64, 1, .03)
            for k in range(3): t.rect(x + 8 + k * 4, y + 10 + k * 3, 3, 26 - k * 6, a=.12 - k * .03)
            for k in range(6): t.bolt(x + 5 + k * 10, y + 2, .98, .1).bolt(x + 5 + k * 10, y + 58, .9, .08)
    return t.strokes(t.v > .2, 12, (4, 9), (8, 20), .06)


plates('cop', COP).save()
t = T('tnk', COPD); q = t.pal(GOLD)
for x in range(0, 128, 32): t.rect(x, 0, 32, 128, .45).gradx(x, 0, 32, 128, lambda u: .28 * (1 - (2 * u - .7) ** 2) - .1).rect(x, 0, 1, 128, .04).rect(x + 1, 0, 1, 128, .8)
t.grad(0, 0, 128, 128, .1)
for y in (0,): t.rect(0, y, 128, 12, .55, q).grad(0, y, 128, 12, .25).rect(0, y, 128, 1, 1, q).rect(0, y + 11, 128, 1, .05, q).rect(0, y + 12, 128, 3, a=-.22); [t.bolt(x + 6, y + 4, 1, .08) for x in range(0, 128, 16)]
t.save()
t = T('tile', CREAM); q, g = t.pal(GREEN), t.pal(AMB)
for j in range(8):
    for i in range(8): x, y = i * 16, j * 16; t.rect(x, y, 16, 16, .58 + (t.R.random() - .5) * .1).rect(x, y, 16, 1, .22).rect(x, y, 1, 16, .22).rect(x + 2, y + 2, 5, 1, .95).rect(x + 1, y + 15, 15, 1, .42)
for x in range(0, 128, 16): t.rect(x, 96, 16, 16, .5, q).rect(x, 96, 16, 1, .1, q).rect(x, 96, 1, 16, .1, q).rect(x + 2, 98, 5, 1, .95, q).dia(x + 8, 104, 4, .55, g)
t.save()
t = slab('stp', ramp('#201c2c', '#4c4854', '#84807c', '#d0c8b0'), GOLD, 64, .06, .04, cor=False, ring=False); t.rect(0, 0, 128, 6, .55, 1).rect(0, 0, 128, 1, 1, 1).rect(0, 5, 128, 1, .1, 1); [t.rect(x, 2, 5, 2, .25, 1) for x in range(5, 128, 16)]; t.save(dith=.12)


def brick(n, pal, w=32, h=16, jit=.14, gap=.04):
    t = T(n, pal, v=gap)
    for j in range(128 // h):
        for i in range(128 // w): x, y = i * w + (j % 2) * w // 2, j * h; t.rect(x + 1, y + 1, w - 2, h - 2, .46 + (t.R.random() - .5) * 2 * jit).grad(x + 1, y + 1, w - 2, h - 2, .07).bev(x + 1, y + 1, w - 2, h - 2, .24, -.24)
    return t


brick('brk', BRICK).save()
slab('pitc', ramp('#1a0c14', '#4a2418', '#844c20', '#cc9040'), AMB, 64, .04, .06, cor=False).save()
t = T('crt', AMB, v=.5)
for k in range(46):
    cx, cy = t.R.integers(0, 128, 2); r = int(t.R.integers(8, 20)); dx, dy = t.d1(cx, cy); d = np.maximum(dx, (dx + dy) * .72); sx = (t.X - cx + 64) % 128 - 64; sy = (t.Y - cy + 64) % 128 - 64; b = .44 + t.R.random() * .16; k_ = d <= r; t.v[k_] = np.where(sy + sx * .5 < -r * .25, b + .28, np.where(sx - sy * .4 > r * .3, b - .26, b))[k_]; t.put(k_ & (d > r - 1), a=.14)
t.save()


# ---------- яхта (уровень 3)
def planks(n, pal, h=16, vert=False, gap=.04, jit=.13):
    t = T(n, pal, v=.4)
    for j in range(128 // h):
        y = j * h; b = .52 + (t.R.random() - .5) * 2 * jit; t.rect(0, y, 128, h, b).rect(0, y, 128, 1, b + .24).rect(0, y + h - 2, 128, 1, b - .18).rect(0, y + h - 1, 128, 1, gap)
        for _ in range(5): x, l = t.R.integers(0, 128), t.R.integers(14, 44); t.rect(x, y + t.R.integers(3, h - 4), l, 1, a=-.15).rect(x + 4, y + t.R.integers(3, h - 4), l // 2, 1, a=.12)
        x = int(t.R.integers(0, 128)); t.rect(x, y, 1, h, gap).rect(x + 1, y, 1, h - 2, a=.2); [t.rect(x + a, y + h // 2 - 1, 2, 2, .06) for a in (4, 124)]
    if vert: t.v, t.r = t.v.T.copy(), t.r.T.copy()
    return t


planks('plank', ramp('#34203c', '#7c5040', '#bc8c58', '#f4d8a0')).save(); planks('slat', WOODD, vert=True).save()
# палуба: узкие рейки вдоль борта, чёрная конопатка, стыки вразбежку, пробки
t = T('teak', ramp('#2c1c24', '#80644c', '#bc9868', '#f0dcac'), 256)
for i in range(32):
    b = .52 + (t.R.random() - .5) * .22; x = i * 8; t.rect(x, 0, 8, 256, b).rect(x, 0, 1, 256, b + .16).rect(x + 6, 0, 1, 256, b - .12).rect(x + 7, 0, 1, 256, .03)
    for q_ in range(3): t.rect(x + 2, int(t.R.integers(0, 256)), 1, int(t.R.integers(20, 70)), a=-.11); t.rect(x + 4, int(t.R.integers(0, 256)), 1, int(t.R.integers(16, 50)), a=.09)
    y = int(t.R.integers(0, 8)) * 32 + 16; t.rect(x, y, 7, 1, .04).rect(x + 3, y + 3, 2, 2, .2).rect(x + 3, y - 4, 2, 2, .2)
t.save(dith=.2)
# паркет «ёлочкой», лак
t = T('parq', ramp('#2c1424', '#74482c', '#b07c44', '#f0cc90'))
for j in range(8):
    for i in range(8):
        x, y, k = i * 16, j * 16, (i - j) % 4; hz_ = k < 2; b = .34 + (((i - k) * 5 + j * 3) % 7 if hz_ else (i * 3 + (j - (3 - k)) * 5) % 7) * .05; t.rect(x, y, 16, 16, b)
        if hz_: t.rect(x, y, 16, 1, b + .2).rect(x, y + 15, 16, 1, .06).rect(x, y + 6 + (i % 3), 16, 1, a=-.08)
        else: t.rect(x, y, 1, 16, b + .2).rect(x + 15, y, 1, 16, .06).rect(x + 6 + (j % 3), y, 1, 16, a=-.08)
        if k == 1: t.rect(x + 15, y, 1, 16, .06)
        if k == 2: t.rect(x, y + 15, 16, 1, .06)
t.save(dith=.2)
# борт 16×6 м: белая эмаль, шов листов, латунный поясок, ватерлиния, иллюминаторы
t = T('hull1', ramp('#4c5084', '#8488ac', '#c4bcbc', '#f4ecdc'), 512, .7); g, n_, w_ = t.pal(GOLD), t.pal(ramp('#060c24', '#122048', '#243c78', '#5878b8')), t.pal(ramp('#f09030', '#ffc860', '#fff0b0', '#ffffff')); t.grad(0, 0, 512, 380, .08)
for x in range(0, 512, 128):
    t.rect(x, 0, 1, 380, .2).rect(x + 1, 0, 1, 380, .98)
    for y in range(10, 380, 22): t.rect(x - 4, y, 2, 2, .3).rect(x + 4, y, 2, 2, .3)
for y in (128, 256): t.rect(0, y, 512, 2, .3).rect(0, y + 2, 512, 2, .95)
t.rect(0, 14, 512, 14, .5, g).rect(0, 14, 512, 3, .98, g).rect(0, 26, 512, 2, .1, g).rect(0, 372, 512, 18, .55, g).rect(0, 372, 512, 4, .98, g).rect(0, 388, 512, 2, .1, g).rect(0, 390, 512, 122, .5, n_).rect(0, 390, 512, 6, .25, n_).grad(0, 390, 512, 122, .25); [t.rect(int(x), 420 + int(k) * 30, 40, 2, a=.12) for k in range(3) for x in range(0, 512, 96)]
for cx in (64, 192, 320, 448):
    ex = ((t.X - cx) / 15.) ** 2 + ((t.Y - 200) / 38.) ** 2; t.put(ex < 1.5, .15).put(ex < 1.42, .55, g).put((ex < 1.42) & (t.Y < 186), .9, g).put(ex < 1, .05, n_).put(ex < .9, .55, w_).put((ex < .9) & (t.Y - 200 > (t.X - cx) * 1.6 + 8), .28, w_).put((ex < .9) & (np.abs(t.X - cx + (t.Y - 200) * .4 + 6) < 2), .95, w_)
t.save(dith=.2)
# фальшборт 6×1 м (v 0..1): филёнки и шпигаты
t = T('bulw', ramp('#4c5084', '#8488ac', '#c0b8b8', '#f0e8d8'), 256, .68); g = t.pal(GOLD)
for x in range(0, 256, 43): t.rect(x, 0, 43, 256, .7).rect(x, 0, 2, 256, .3).rect(x + 2, 0, 1, 256, .98).rect(x + 7, 40, 30, 150, a=-.08).rect(x + 7, 40, 30, 5, .35).rect(x + 7, 185, 30, 5, .98).rect(x + 14, 222, 16, 20, .08).rect(x + 14, 222, 16, 4, .3)
t.rect(0, 0, 256, 18, .55, g).rect(0, 0, 256, 5, .95, g).rect(0, 14, 256, 4, .12, g).save(dith=.2)
# надстройка: белые листы 2×2 м, ряд заклёпок, тень со сдвигом в сирень
t = T('sup1', ramp('#4c4c84', '#8480ac', '#c0b4b4', '#f0e4d4'), 128, .62)
for x in (0, 64):
    for y in (0, 64): t.rect(x, y, 64, 64, .66 + (.05 if (x + y) % 128 else 0)).grad(x, y, 64, 64, .05).bev(x, y, 64, 64, .3, -.34); [t.rect(x + k, y + a, 1, 1, .28) for k in range(6, 64, 10) for a in (4, 59)]
t.save(dith=.2)
# красное дерево 2,4 м: филёнка с латунной жилкой, цоколь
t = T('mahog', ramp('#280a18', '#5c2420', '#945038', '#dc9c68')); g = t.pal(GOLD)
for _ in range(26): x, y = t.R.integers(0, 128, 2); t.rect(x, y, int(t.R.integers(14, 40)), 1, a=-.1 if _ % 2 else .08)
for x in (0, 64): t.bev(x, 0, 64, 128, .3, -.34).rect(x + 8, 8, 48, 72, .56).sink(x + 8, 8, 48, 72, .26, -.3, 2).rect(x + 14, 14, 36, 60, .6).bev(x + 14, 14, 36, 60, .24, -.28).rect(x + 18, 18, 28, 1, .8, g).rect(x + 18, 69, 28, 1, .5, g).rect(x + 18, 18, 1, 52, .75, g).rect(x + 45, 18, 1, 52, .5, g).rect(x + 8, 92, 48, 24, .44).sink(x + 8, 92, 48, 24, .24, -.3)
t.rect(0, 84, 128, 4, .6, g).rect(0, 84, 128, 1, 1, g).rect(0, 87, 128, 1, .1, g).rect(0, 120, 128, 8, .25).rect(0, 120, 128, 1, .75).save()
# потолок салона: кремовые кессоны с золотой тягой
t = T('salceil', ramp('#8c6c74', '#c8a890', '#f0dcb8', '#fffae8'), 128, .62); g = t.pal(GOLD)
for x in (0, 64):
    for y in (0, 64): t.rect(x, y, 64, 64, .66).bev(x, y, 64, 64, .25, -.28, 2).rect(x + 9, y + 9, 46, 46, .52).sink(x + 9, y + 9, 46, 46, .22, -.26, 2).rect(x + 12, y + 12, 40, 1, .7, g).rect(x + 12, y + 51, 40, 1, .45, g).rect(x + 12, y + 12, 1, 40, .65, g).rect(x + 51, y + 12, 1, 40, .45, g).disc(x + 32, y + 32, 6, .5, g).disc(x + 32, y + 32, 6, .95, g, t=1).disc(x + 32, y + 32, 2, .2, g)
t.save(dith=.2)
# ковёр 9×12 м: кайма, медальон-крышка
t = T('rug1', ramp('#2c0418', '#6c0c24', '#a81c30', '#e46454'), 256, .4); g, n_ = t.pal(GOLD), t.pal(ramp('#0c0c30', '#1c2460', '#3c50a0', '#8ca0e0'))
t.rect(0, 0, 256, 256, .42); t.rect(8, 8, 240, 240, .5, n_).rect(22, 22, 212, 212, .42, 0).rect(12, 12, 232, 2, .6, g).rect(12, 242, 232, 2, .5, g).rect(12, 12, 2, 232, .6, g).rect(242, 12, 2, 232, .5, g).rect(24, 24, 208, 2, .6, g).rect(24, 230, 208, 2, .5, g).rect(24, 24, 2, 208, .6, g).rect(230, 24, 2, 208, .5, g)
for k in range(17, 240, 14): [t.dia(a, b, 4, .6, g) for a, b in ((k, 17), (k, 238), (17, k), (238, k))]
rr = np.hypot(t.X - 127.5, t.Y - 127.5); an = np.arctan2(t.Y - 127.5, t.X - 127.5); t.put(rr < 78 + 6 * np.sign(np.sin(an * 21)), .5, n_).put((rr < 70), .55, g).put(rr < 66, .42, 0).put((rr < 60) & (np.abs(np.sin(an * 6)) * rr < 13), .55, g).put(rr < 26, .5, n_).put(rr < 22, .6, g).put(rr < 12, .42, 0)
for a in (50, 205):
    for b in (50, 205): t.dia(a, b, 18, .5, n_).dia(a, b, 13, .6, g).dia(a, b, 7, .42, 0)
t.save(dith=.2)
# тонированное стекло (UV 0..1): закат в отражении, переплёт
t = T('wint', ramp('#0c1030', '#283068', '#a84c74', '#ffa868', n=9)); k_ = t.pal(GRAPH); t.v = np.clip(.12 + (t.Y / 127) ** 1.3 * .8, 0, 1)
for a in (20, 34, 70): t.put(np.abs(t.X + t.Y * .6 - a * 2) < (5 if a != 34 else 2), a=.12)
for x in range(0, 128, 32): t.rect(x, 0, 2, 128, .3, k_).rect(x, 0, 1, 128, .7, k_)
t.rect(0, 0, 128, 5, .35, k_).rect(0, 123, 128, 5, .3, k_).save(dith=.4)
# стёганая кожа, полосатая ткань, синяя эмаль
t = T('leath', ramp('#4c1c1c', '#984c2c', '#d08c50', '#ffd8a0'))
for x in range(0, 128, 32):
    for y in range(0, 128, 32): o = (y // 32 % 2) * 16; dx, dy = t.d1(x + o + 16, y + 16); d = dx + dy; k = d <= 16; t.v[k] = (.62 - d * .016)[k]; t.put((d > 14) & (d <= 16), .16)
for x in range(0, 128, 16):
    for y in range(0, 128, 16):
        if (x + y) // 16 % 2 == 0: t.rect(x - 1, y - 1, 3, 3, .9).rect(x + 1, y + 1, 1, 1, .1)
t.save()
t = T('strip1', ramp('#8c8cb0', '#c8c8d8', '#f4ece0', '#ffffff'), 128, .72); n_ = t.pal(ramp('#0c1838', '#1c3468', '#345c9c', '#7ca0d4'))
for x in range(0, 128, 32): t.rect(x, 0, 16, 128, .5, n_).rect(x, 0, 1, 128, .3, n_).rect(x + 15, 0, 1, 128, .75, n_)
t.rect(0, 0, 128, 6, .4, n_).rect(0, 122, 128, 6, .4, n_); t.save(dith=.2)
t = T('navy1', ramp('#040818', '#101c40', '#243c74', '#5c7cb8'))
for x in (0, 64):
    for y in (0, 64): t.rect(x, y, 64, 64, .46).grad(x, y, 64, 64, .1).bev(x, y, 64, 64, .3, -.3); [t.bolt(x + a, y + b, .9, .1) for a in (4, 57) for b in (4, 57)]
t.save()
# кега (развёртка): нержавейка, рёбра, янтарная этикетка
t = T('keg1', ramp('#343c50', '#7c8898', '#c0c8cc', '#f8fafa'), 256, .55); a_, k_, g = t.pal(ramp('#5c2404', '#c07010', '#f4b028', '#fff0a0')), t.pal(GRAPH), t.pal(RED); t.v += .22 * np.cos(t.X / 256 * 4 * np.pi);
for y in (0, 60, 190, 244): t.rect(0, y, 256, 10, a=.16).rect(0, y, 256, 2, a=.2).rect(0, y + 9, 256, 2, a=-.3)
for x in (0, 128): t.rect(x, 78, 128, 104, .55, a_).rect(x, 78, 128, 4, .95, a_).rect(x, 178, 128, 4, .15, a_).rect(x, 84, 128, 2, .2, a_).rect(x, 174, 128, 2, .2, a_); stamp(t, 'ПИВО', 42, x + 4, 92, 120, 46, .12, k_); t.rect(x + 14, 142, 100, 22, .5, g); stamp(t, 'ГАЗ-АД', 18, x + 14, 142, 100, 22, .98, a_)
t.save(dith=.2)
# пиво в джакузи: янтарь, кружево пены у края
t = T('beert', ramp('#8c4404', '#d08810', '#f8c040', '#fff0a8'), 128, .46); w_ = t.pal(CREAM); rr = np.hypot(t.X - 63.5, t.Y - 63.5)
for _ in range(110): x, y = t.R.integers(0, 128, 2); q_ = int(t.R.integers(1, 4)); t.disc(x, y, q_, .72).disc(x, y, max(q_ - 1, 0), .5)
for _ in range(90): a = t.R.random() * 6.283; d = 44 + t.R.random() * 20; t.disc(int(64 + math_cos(a) * d), int(64 + math_sin(a) * d), int(t.R.integers(3, 9)), .85, w_)
for _ in range(60): a = t.R.random() * 6.283; d = 40 + t.R.random() * 22; t.disc(int(64 + math_cos(a) * d), int(64 + math_sin(a) * d), int(t.R.integers(1, 3)), .6, w_)
t.save()
# зонты (u по кругу)
for k, (a, b) in enumerate((('#b81c6c', '#ff6cb4'), ('#148c84', '#68e0cc'), ('#c88410', '#ffd060'), ('#b83c10', '#ff8c48'))):
    t = T('umb%d' % k, ramp('#b0a0a8', '#e0d4c8', '#fff8ec', '#ffffff'), 128, .7); q_ = t.pal(ramp('#2c0c20', a, b, '#fff4e0'))
    for x in range(0, 128, 32): t.rect(x, 0, 16, 128, .5, q_).rect(x, 0, 1, 128, .2, q_).rect(x + 16, 0, 1, 128, .3)
    t.rect(0, 118, 128, 10, .4, q_).rect(0, 118, 128, 1, .8, q_).save(dith=.2)

# ---------- остров (уровень 4)
def blobs(t, n, r, dv):
    for _ in range(n):
        cx, cy = t.R.integers(0, t.n, 2); dx, dy = t.d1(cx, cy); t.v[np.hypot(dx, dy) <= int(t.R.integers(*r))] += dv * (1 if t.R.random() < .5 else -1)
    return t


t = T('sand', SAND, 256, .55); wv = np.round(np.sin(t.X / 256 * 2 * np.pi * 3) * 5 + np.sin(t.X / 256 * 2 * np.pi * 7) * 2); p = ((t.Y + wv) % 32); t.v += np.where(p < 3, .18, np.where(p < 7, .06, np.where((p > 13) & (p < 18), -.12, 0)))
for _ in range(26): x, y = t.R.integers(0, 256, 2); t.rect(x, y, 4, 3, .95).rect(x, y + 3, 4, 1, .2)
t.strokes(t.v > -1, 70, (8, 26), (2, 4), .05).save()
t = T('grass', GRASS, 256, .42); blobs(t, 70, (10, 26), .06)
for _ in range(1500): x, y = t.R.integers(0, 256, 2); h = int(t.R.integers(5, 13)); b = t.R.random(); t.rect(x, y, 2, h, .3 + b * .5).rect(x, y, 2, 2, .5 + b * .5)
t.save(dith=.3)
t = T('jungle', GRASD, 256, .3)
for k in range(420):
    cx, cy = t.R.integers(0, 256, 2); a = t.R.random() * np.pi; L = t.R.integers(10, 24); W = L * .36; sx = (t.X - cx + 128) % 256 - 128; sy = (t.Y - cy + 128) % 256 - 128; u = sx * np.cos(a) + sy * np.sin(a); w = -sx * np.sin(a) + sy * np.cos(a); q = (np.abs(u) <= L) & (np.abs(w) <= W * (1 - (u / L) ** 2)); b = .28 + .5 * k / 420 + (t.R.random() - .5) * .14; t.v[q] = np.where(w < 0, b + .12, b - .08)[q]; t.put(q & (np.abs(w) < .7), a=.2)
t.save(dith=.3)


def cobble(n, pal, cnt, rmin, size=256, gap=.08, jit=.16):
    t = T(n, pal, size, gap); pts = t.R.integers(0, size, (cnt, 2)); D = np.stack([np.maximum(np.abs((t.X - x + size / 2) % size - size / 2), np.abs((t.Y - y + size / 2) % size - size / 2)) * .6 + np.hypot((t.X - x + size / 2) % size - size / 2, (t.Y - y + size / 2) % size - size / 2) * .5 for x, y in pts]); s = np.sort(D, 0); i = D.argmin(0); e = s[1] - s[0]; b = t.R.random(cnt)[i]; k = e > rmin; t.v[k] = (.48 + (b - .5) * 2 * jit)[k]; gx = np.roll(e, -1, 1) - np.roll(e, 1, 1); gy = np.roll(e, -1, 0) - np.roll(e, 1, 0); ed = k & (e < rmin + 4); t.v[ed] += np.clip((gx + gy) * .12, -.24, .3)[ed]; return t


ALL = np.ones((256, 256), bool); A1 = np.ones((128, 128), bool)
cobble('path', ramp('#3a2834', '#886048', '#cca068', '#f8e0a8'), 70, 4).strokes(ALL, 40, (5, 12), (2, 4), .05).save()
t = cobble('rock', ROCK, 34, 3, jit=.15, gap=.14); t.strokes(t.v > .2, 90, (10, 34), (3, 6), .07).save()
brick('stone', STONE, 64, 32, .1, .06).strokes(A1, 14, (8, 20), (2, 4), .05).save()
t = T('pooltile', AQUA, v=.6)
for i in range(8):
    for j in range(8): x, y = i * 16, j * 16; t.rect(x, y, 16, 16, .55 + (t.R.random() - .5) * .22).rect(x, y, 16, 1, .98).rect(x, y, 1, 16, .98).rect(x + 2, y + 2, 5, 1, .95)
t.save()
slab('pave', STONE, RED, 64, .1, .06, cor=False).save()
t = T('plaza', STONE, v=.55); q, g = t.pal(ramp('#0c3c5c', '#1c7c8c', '#58b4a4', '#d8f4e0')), t.pal(GOLD)
for i in range(2):
    for j in range(2):
        x, y = i * 64, j * 64; t.rect(x, y, 64, 64, .46 if (i + j) % 2 else .36).rect(x, y, 64, 2, .1).rect(x, y, 2, 64, .1).bev(x + 2, y + 2, 62, 62, .2, -.2)
        if (i + j) % 2: t.dia(x + 33, y + 33, 20, .5, q).dia(x + 33, y + 33, 20, .7, g, t=2).dia(x + 33, y + 33, 12, .75, q).dia(x + 33, y + 33, 5, .7, g)
t.save()
T('stucco', WHITE, v=.72).strokes(A1, 46, (14, 34), (3, 7), .07).save()
# солома: ряды снопов, тень под каждым рядом
t = T('thatch', ramp('#4c2c1c', '#98682c', '#d8a848', '#ffe498'), 128, .5)
for y in range(0, 128, 32):
    for x in range(0, 128, 3): h_ = int(t.R.integers(24, 36)); b = .42 + (t.R.random() - .5) * .34; t.rect(x, y, 3, h_, b).rect(x, y, 1, h_, b + .14).rect(x, y + h_ - 2, 3, 2, .12)
    t.grad(0, y, 128, 32, .16)
t.save(dith=.2)
# полосатый храм: синие и белые ряды плит, блик сверху и тень снизу каждого ряда
t = T('strp', ramp('#7c84b8', '#b8c0dc', '#f0ece4', '#ffffff'), 128, .72); n_ = t.pal(ramp('#0c1450', '#1c3494', '#3468d0', '#78b4ff'))
for y in range(0, 128, 32):
    for q_, yy, r_ in ((.66, y, 0), (.5, y + 16, n_)):
        for k, x in enumerate(range(0, 128, 32)): xx = x + (16 if (yy // 16) % 2 else 0); t.rect(xx, yy, 32, 16, q_ + (t.R.random() - .5) * .16, r_).rect(xx, yy, 32, 1, .95, r_).rect(xx, yy + 14, 32, 2, .16, r_).rect(xx, yy, 1, 16, .25, r_).rect(xx + 1, yy + 1, 1, 12, .85, r_)
t.save(dith=.2)
# живая изгородь: мелкий лист крупными мазками, редкие цветы
t = T('hedge', ramp('#0c2c30', '#1c6438', '#48a03c', '#c4ec70'), 128, .12); f_ = t.pal(ramp('#8c1c5c', '#e0408c', '#ff9cc0', '#fff0f4'))
for k in range(520):
    cx, cy = t.R.integers(0, 128, 2); r_ = int(t.R.integers(3, 7)); dx, dy = t.d1(cx, cy); b = .16 + .5 * k / 520 + (t.R.random() - .5) * .16; t.put(dx + dy <= r_, b).put((dx + dy <= r_) & (((t.Y - cy + 64) % 128) < 64 - r_ * .3), b + .18)
for k in range(9): cx, cy = t.R.integers(0, 128, 2); t.dia(cx, cy, 4, .6, f_).dia(cx, cy, 2, .95, f_)
t.save(dith=.2)
planks('dwood', ramp('#1c1424', '#4c2c2c', '#84543c', '#c89464'), 32).save()
# дневное тонированное стекло: небо, облака, пальма в отражении (UV 0..1)
t = T('winb', ramp('#0c2448', '#1c5490', '#4ca4d4', '#b4ecf4', n=9)); k_, w_, p_ = t.pal(GRAPH), t.pal(WHITE), t.pal(ramp('#081c38', '#10385c', '#1c5c74')); t.v = np.clip(.9 - (t.Y / 127) ** 1.1 * .78, 0, 1)
for cx, cy, r_ in ((30, 34, 12), (44, 38, 9), (90, 24, 10), (104, 28, 7)): t.put((np.hypot((t.X - cx) / 1.6, t.Y - cy) < r_ * .6), .7, w_)
t.put((np.abs(t.X - 78 - (t.Y - 60) * .12) < 3) & (t.Y > 60), .4, p_); [t.put((np.abs((t.Y - 60) - (t.X - 80) * a) < 4 - np.abs(t.X - 80) * .12) & ((t.X - 80) * q > 0) & (np.abs(t.X - 80) < 24), .6, p_) for a, q in ((.5, 1), (-.25, 1), (.25, -1), (-.5, -1))]
for a in (20, 34, 92): t.put(np.abs(t.X + t.Y * .6 - a * 2) < (5 if a != 34 else 2), a=.14)
for x in range(0, 128, 32): t.rect(x, 0, 2, 128, .3, k_).rect(x, 0, 1, 128, .7, k_)
t.rect(0, 0, 128, 5, .35, k_).rect(0, 123, 128, 5, .3, k_).save(dith=.4)
# картина в доме: золотая рама, банка-луна над морем
t = T('art', ramp('#1c1450', '#5c2c84', '#d0508c', '#ffb47c', n=9), 128, .5); g, n_, w_ = t.pal(GOLD), t.pal(ramp('#0c1450', '#1c3494', '#3468d0', '#a0d0ff')), t.pal(CREAM); t.v = np.clip(.1 + t.Y / 127 * 1.1, 0, 1)
t.rect(0, 82, 128, 46, .4, n_); [t.rect(int(t.R.integers(8, 110)), y, int(t.R.integers(8, 26)), 2, .8, n_) for y in range(86, 118, 4)]
t.disc(64, 56, 30, .8, w_).disc(64, 56, 30, .5, w_) if 0 else t.put(np.hypot(t.X - 64, t.Y - 56) < 30, .7, w_).put((np.hypot(t.X - 64, t.Y - 56) < 30) & (t.X - 64 > 8), .5, w_); t.rect(53, 34, 22, 44, .5, n_).rect(53, 34, 5, 44, .75, n_).rect(55, 30, 18, 4, .7, 1).rect(55, 78, 18, 4, .4, 1).rect(53, 50, 22, 10, .9, w_)
for q in ((0, 0, 128, 9), (0, 119, 128, 9), (0, 0, 9, 128), (119, 0, 9, 128)): t.rect(*q, .55, g)
t.bev(0, 0, 128, 128, .4, -.4, 2).sink(8, 8, 112, 112, .35, -.4, 2); t.save(dith=.3)


# ---------- биржа (уровень 5)
def marble(n, pal, vein, acc, cell=64, cnt=7, ring=0, chk=None, gr=.08, base=.34):
    t = T(n, pal, v=base); q, g = t.pal(vein), t.pal(acc); c = t.pal(chk) if chk is not None else 0
    t.strokes(A1, 2, (30, 60), (24, 50), .02)
    if chk is not None: t.r[((t.X // cell) + (t.Y // cell)) % 2 == 1] = c
    for _ in range(cnt):
        x, y = t.R.integers(0, 128, 2); dx = 1 if t.R.random() < .5 else -1
        for k in range(int(t.R.integers(24, 60))):
            if t.r[y % 128, x % 128] != c or not c: t.rect(x % 128, y % 128, 2, 1, .42, q)
            x += dx; y += int(t.R.random() < .7); dx = -dx if t.R.random() < .06 else dx
    for i in range(128 // cell):
        for j in range(128 // cell):
            x, y = i * cell, j * cell; t.grad(x, y, cell, cell, gr).rect(x, y, cell, 1, .02, 0).rect(x, y, 1, cell, .02, 0).bev(x + 1, y + 1, cell - 1, cell - 1, .24, -.22)
            if ring: t.rect(x + 5, y + 5, cell - 9, 2, .65, g).rect(x + 5, y + cell - 6, cell - 9, 2, .4, g).rect(x + 5, y + 5, 2, cell - 9, .6, g).rect(x + cell - 6, y + 5, 2, cell - 9, .4, g); [t.dia(x + a, y + b, 5, .7, g).dia(x + a, y + b, 5, .98, g, t=1) for a, b in ((6, 6), (cell - 5, 6), (6, cell - 5), (cell - 5, cell - 5))]
    return t


VEIN = ramp('#2c2c3c', '#5c5a64', '#a89870')
def veins(t, n, pal, v=.62, L=(40, 90), w=2):
    """жилы: ломаная со сменой направления, светлая сердцевина и тень снизу"""
    for _ in range(n):
        x, y = [float(q) for q in t.R.integers(0, t.n, 2)]; a = t.R.random() * 6.28
        for k in range(int(t.R.integers(*L))):
            a += (t.R.random() - .5) * .5 + (1.1 if t.R.random() < .04 else 0); x += math_cos(a); y += math_sin(a) * .9; ww = w if k % 23 < 16 else 1; t.rect(int(x), int(y), ww, ww, v, pal); t.rect(int(x), int(y) + ww, ww, 1, a=-.06)
    return t


# чёрный мрамор: четыре плиты 4 × 4 м, у каждой свои жилы (плитка 8 × 8 м)
t = T('exmar', MARB, 256, .44); g, e_ = t.pal(GOLD), t.pal(VEIN); AA = np.ones((256, 256), bool); t.strokes(AA, 36, (20, 60), (3, 9), .05); veins(t, 13, e_, .5, (30, 90), 1); veins(t, 5, g, .42, (30, 80), 1)
for i in range(2):
    for j in range(2): x, y = i * 128, j * 128; t.rect(x, y, 128, 128, a=(t.R.random() - .5) * .08).grad(x, y, 128, 128, .04).rect(x, y, 128, 2, .02, 0).rect(x, y, 2, 128, .02, 0).rect(x, y + 2, 128, 1, .85, 0).rect(x + 2, y, 1, 128, .7, 0).rect(x, y + 127, 128, 1, .12, 0)
t.save(dith=.18)
# пол биржи: чёрные и тёплые светлые плиты, латунные вставки в углах
t = T('exflo', MARB, 128, .3); c_, g, e_ = t.pal(ramp('#3c2c3c', '#806c6c', '#b8a08c', '#f0dcbc')), t.pal(GOLD), t.pal(VEIN)
for i in range(2):
    for j in range(2): x, y = i * 64, j * 64; q = (i + j) % 2; t.rect(x, y, 64, 64, .42 if q else .40, c_ if q else 0).grad(x, y, 64, 64, .05)
t.strokes(A1, 14, (16, 40), (2, 5), .05); veins(t, 4, e_, .55, (24, 60), 1)
for i in range(2):
    for j in range(2): x, y = i * 64, j * 64; t.rect(x, y, 64, 1, .02, 0).rect(x, y, 1, 64, .02, 0).bev(x + 1, y + 1, 63, 63, .24, -.22); t.dia(x, y, 9, .06, 0).dia(x, y, 8, .55, g).dia(x, y, 8, .95, g, t=1).dia(x, y, 3, .15, g)
t.save(dith=.16)
t = marble('extop', MARB, VEIN, GOLD, 128, 0, ring=1, gr=.05, base=.40); t.strokes(A1, 8, (20, 50), (3, 7), .05); veins(t, 2, t.pal(GOLD), .45, (30, 60), 1); t.dia(64, 64, 24, .50, t.pal(GOLD), t=2).dia(64, 64, 14, .40, t.pal(GOLD), t=1); t.save(dith=.16)

# панель зала: орех с золотыми тягами, чёрные филёнки (плитка 8 × 8 м, 256 px)
t = T('expan', ramp('#24101c', '#5c3020', '#945c34', '#d8a468'), 256, .4); g, k_ = t.pal(GOLD), t.pal(GRAPH)
for x in range(0, 256, 64):
    for _ in range(20): t.rect(x + int(t.R.integers(2, 60)), int(t.R.integers(0, 256)), 1, int(t.R.integers(16, 60)), a=(-.10 if t.R.random() < .6 else .10))
    t.rect(x, 0, 64, 256, a=(.05 if (x // 64) % 2 else -.02)).rect(x, 0, 3, 256, .55, g).rect(x, 0, 1, 256, .98, g).rect(x + 2, 0, 1, 256, .12, g).rect(x + 3, 0, 1, 256, .04, 0)
    for y0, h_ in ((8, 150), (172, 76)): t.rect(x + 9, y0, 50, h_, .30, k_).sink(x + 9, y0, 50, h_, .3, -.3, 2).rect(x + 14, y0 + 5, 40, h_ - 10, .44, 0).bev(x + 14, y0 + 5, 40, h_ - 10, .24, -.26); [t.rect(x + 14 + q, y0 + 5, 1, h_ - 10, .75, g) for q in (8, 31)]
    t.dia(x + 34, 82, 14, .5, g).dia(x + 34, 82, 14, .95, g, t=1).dia(x + 34, 82, 9, .3, k_).dia(x + 34, 82, 4, .9, g)
for y in (0, 160): t.rect(0, y, 256, 8, .55, g).rect(0, y, 256, 2, .98, g).rect(0, y + 6, 256, 2, .10, g); [t.rect(x, y + 3, 4, 2, .2, g) for x in range(6, 256, 16)]
t.save(dith=.2)
# ковёр: малиновый ворс, золотые веера
t = T('excarp', ramp('#2c0418', '#70102c', '#b02038', '#f07060'), 128, .42); g, k_ = t.pal(GOLD), t.pal(ramp('#0c2c24', '#14543c', '#248c58', '#68d498'))
for j in range(3):
    for i in range(2):
        cx, cy = i * 64 + (32 if j % 2 else 0), j * 43 + 42; r_ = np.hypot((t.X - cx + 64) % 128 - 64, (t.Y - cy + 64) % 128 - 64); up = ((t.Y - cy + 64) % 128) <= 64; an = np.arctan2(-((t.Y - cy + 64) % 128 - 64), (t.X - cx + 64) % 128 - 64)
        t.put(up & (r_ < 31), .40, 0).put(up & (r_ < 31) & (np.floor(an / np.pi * 8) % 2 == 0) & (r_ > 10), .56, 0).put(up & (np.abs(r_ - 30) < 1.2), .6, g).put(up & (np.abs(r_ - 24) < .8), .4, g).put(up & (r_ < 10), .5, k_).put(up & (np.abs(r_ - 9.5) < 1), .7, g)
t.save(dith=.25)
# малахит: слоистые кольца, тонкий золотой шов
t = T('exmal', ramp('#04281c', '#0c5c3c', '#1c9460', '#7ce0a8'), 128, .4); g = t.pal(GOLD)
for _ in range(16):
    cx, cy = t.R.integers(0, 128, 2); dx, dy = t.d1(cx, cy); d_ = np.hypot(dx * (.7 + t.R.random() * .6), dy) + np.sin(t.X / 128 * 2 * np.pi * 2) * 2; R_ = int(t.R.integers(16, 40)); k = d_ < R_; t.v[k] = (.26 + .34 * ((d_ / 5) % 1 > .45) + .10 * np.sin(d_ * .5))[k]
for q in (0, 64): t.rect(q, 0, 1, 128, .1, g).rect(q + 1, 0, 1, 128, .7, g).rect(0, q, 128, 1, .1, g).rect(0, q + 1, 128, 1, .7, g)
t.save(dith=.2)
# сейфовые ячейки: сталь, латунные номерки и ручки
t = T('exsafe', ramp('#1c2030', '#485468', '#8c98a4', '#dce4e4'), 128, .4); g = t.pal(GOLD)
for j in range(4):
    for i in range(4):
        x, y = i * 32, j * 32; t.rect(x, y, 32, 32, .06).rect(x + 1, y + 1, 30, 30, .42 + (t.R.random() - .5) * .16).grad(x + 1, y + 1, 30, 30, .08).bev(x + 1, y + 1, 30, 30, .30, -.30).rect(x + 5, y + 5, 22, 22, a=-.05).sink(x + 5, y + 5, 22, 22, .12, -.14).rect(x + 8, y + 8, 12, 6, .6, g).rect(x + 8, y + 8, 12, 1, .98, g).rect(x + 8, y + 13, 12, 1, .15, g).rect(x + 10, y + 10, 8, 2, .1, 0).disc(x + 22, y + 20, 3, .5, g).disc(x + 21, y + 19, 1, .98, g)
t.save(dith=.2)
# бок столба: шкала падения, 16 м → 512 px (развёртка: 16 м на плитку по обеим осям), деление — один уровень 1,8 м
t = T('exside', MARB, 512, .30); g, r_ = t.pal(GOLD), t.pal(RED); st = 512 / 16 * 1.8
for _ in range(26):
    x, y = t.R.integers(0, 512, 2)
    for _k in range(60): t.rect(int(x), int(y), 2, 1, .52); x += int(t.R.integers(-2, 3)); y += 1
for x in range(0, 512, 128):
    t.rect(x, 0, 4, 512, .04).rect(x + 124, 0, 4, 512, .04).rect(x + 4, 0, 1, 512, .6)
    for k in range(1, 9): y = round(k * st); t.rect(x + 6, y - 2, 116, 4, .5, g).rect(x + 6, y - 2, 116, 1, .95, g).rect(x + 6, y + 1, 116, 1, .12, g).rect(x + 8, y + 8, 14, 2, .4, r_).rect(x + 106, y + 8, 14, 2, .4, r_); stamp(t, '−%d%%' % (k * 10), 30, x + 24, y + 12, 80, 34, .42, g)
t.save(dith=.2)
# решётка бездны: красная сетка на чёрном
t = T('exgrid', ramp('#0c0004', '#3c0414', '#a0102c', '#ff405c'), 128, .06); [t.rect(q, 0, 4, 128, .62).rect(q + 1, 0, 1, 128, .98).rect(0, q, 128, 4, .62).rect(0, q + 1, 128, 1, .98) for q in (0,)]; [t.rect(q, 0, 1, 128, .30).rect(0, q, 128, 1, .30) for q in (32, 64, 96)]; t.put((t.X + t.Y) % 8 == 0, a=.03).save(dith=.2)
# витраж храма (UV 0..1): растущий график, солнце, бутылка
t = T('exwin', ramp('#0c0c3c', '#2c3c94', '#4c90dc', '#b8ecff', n=9), 256, .4); g, y_, r_, k_, gr_ = t.pal(GRAPH), t.pal(ramp('#a04c08', '#f09c14', '#ffd44c', '#fff8c0')), t.pal(ramp('#4c0818', '#b01c34', '#f04c58', '#ffa8a0')), t.pal(GRAPH), t.pal(ramp('#04341c', '#0c8444', '#2cdc7c', '#b0ffd0')); t.v = np.clip(.9 - t.Y / 255 * .7, 0, 1); rr = np.hypot(t.X - 128, (t.Y - 90) * 1.0); an = np.arctan2(t.Y - 90, t.X - 128); t.put((rr < 240) & (np.floor(an / np.pi * 12) % 2 == 0), a=.14).put(rr < 46, .72, y_).put(rr < 36, .9, y_)
for i in range(8): h_ = 24 + i * 17 + (i * 37 % 23); t.rect(i * 32 + 4, 256 - h_, 24, h_, .5 + (i % 2) * .16, gr_ if i % 3 else r_)
t.rect(112, 84, 32, 110, .55, r_).rect(112, 84, 8, 110, .8, r_).rect(120, 56, 16, 30, .6, r_).rect(118, 48, 20, 9, .7, y_).rect(112, 120, 32, 34, .85, y_).dia(128, 137, 11, .3, r_)
for x in range(0, 256, 32): t.rect(x, 0, 3, 256, .10, k_)
for y in range(0, 256, 36): t.rect(0, y, 256, 3, .10, k_)
t.put((np.abs(rr - 46) < 1.6) | (np.abs(rr - 92) < 1.4), .10, k_).rect(0, 0, 256, 6, .2, k_).rect(0, 250, 256, 6, .2, k_).rect(0, 0, 6, 256, .2, k_).rect(250, 0, 6, 256, .2, k_).save(dith=.35)

# ---------- завод заново (уровень 1, 12.12.2026): двор, склад, лаборатория, приёмная
# асфальт двора: тёмный сине-серый, крупные пятна щебня, редкие трещины, заплатка
t = T('asph', ramp('#141826', '#262c3c', '#3c4456', '#6c7488'), 128, .36)
for _ in range(70): x, y = t.R.integers(0, 128, 2); t.rect(int(x), int(y), int(t.R.integers(1, 3)), 1, .62 + t.R.random() * .2)
for _ in range(5):
    x, y = t.R.integers(0, 128, 2)
    for _k in range(int(t.R.integers(14, 34))): t.rect(int(x), int(y), 1, 1, .12); x += int(t.R.integers(0, 2)); y += int(t.R.integers(-1, 2))
t.rect(70, 18, 36, 28, .30).bev(70, 18, 36, 28, .08, -.1).strokes(t.v > .2, 10, (8, 24), (2, 4), .04).save(dith=.25)
# наливной пол склада: зелёная эпоксидка, швы плит, жёлтые полосы проходов не тянем (их дают кромки)
slab('epox', ramp('#062418', '#145034', '#2c8454', '#8cd49c'), STEEL, 64, .12, .025, cor=False, ring=False).save(dith=.2)
slab('epoxB', ramp('#0c1430', '#1c3460', '#3c6094', '#a8c8e8'), STEEL, 64, .12, .025, cor=False, ring=False).save(dith=.2)
# кафель лаборатории: белая плитка 0,5 м, серые швы, редкие плитки цвета мяты
t = T('labt', WHITE, 128, .1); q = t.pal(ramp('#1c6c5c', '#3cb49c', '#8ce8d0', '#e8fff8'))
for j in range(8):
    for i in range(8):
        x, y = i * 16, j * 16; t.rect(x + 1, y + 1, 15, 15, .55 + (t.R.random() - .5) * .06, q if (i * 5 + j * 3) % 11 == 0 else 0).bev(x + 1, y + 1, 15, 15, .2, -.16)
t.save(dith=.15)
# ковёр приёмной: бордо, золотая рамка, ромбы
t = T('carp1', ramp('#200410', '#4c0c20', '#801830', '#d05060'), 128, .42); g = t.pal(GOLD)
for c in ((32, 32), (96, 96), (96, 32), (32, 96)): t.dia(c[0], c[1], 22, .55, 0).dia(c[0], c[1], 22, .62, g, t=2).dia(c[0], c[1], 8, .7, g).dia(c[0], c[1], 4, .3, 0)
t.rect(0, 0, 128, 3, .55, g).rect(0, 0, 3, 128, .55, g).save(dith=.2)
# деревянные панели: вертикальные доски, тёмный плинтус под ними — отдельный материал oakD
planks('oakp', ramp('#3c1418', '#7c3c20', '#b87038', '#f0c078'), 32, vert=True, gap=.05, jit=.08).save(dith=.2)
# профлист: вертикальные гофры через 8 px, светлые грани, тёмные впадины (красится цветом материала)
t = T('corr', ramp('#30343c', '#6c7280', '#a8b0bc', '#eef2f4'), 128, .5)
for x in range(0, 128, 8): t.rect(x, 0, 2, 128, .82).rect(x + 2, 0, 2, 128, .6).rect(x + 4, 0, 2, 128, .38).rect(x + 6, 0, 2, 128, .22)
t.rect(0, 0, 128, 2, .9).rect(0, 2, 128, 1, .1); [t.bolt(x, 6) for x in range(2, 128, 16)]; t.strokes(t.r == 0, 10, (4, 12), (20, 60), .06).save(dith=.15)


# ---------- сборка
tot = sum(len(b) for b, _ in OUT.values()); js = '/* текстуры окружения: генерирует dev/tools/tex_juicy.py, руками не править */\nwindow.__UGT=' + json.dumps({k: 'data:image/png;base64,' + base64.b64encode(b).decode() for k, (b, _) in OUT.items()}, separators=(',', ':')) + ';\n'
open(os.path.join(MODELS, 'textures.js'), 'w', newline='\n').write(js); print(len(OUT), 'текстур', tot // 1024, 'КБ')
for k, (b, im) in OUT.items(): print('%s %.2f' % (k, np.asarray(im, float).mean() / 255), end='  ')
if len(sys.argv) > 1:
    os.makedirs(sys.argv[1], exist_ok=True); ks = list(OUT); cc = 8; im = Image.new('RGB', (cc * 260, (len(ks) + cc - 1) // cc * 260))
    for i, k in enumerate(ks): t = OUT[k][1]; im.paste(t if t.width > 128 else t.resize((256, 256), Image.Resampling.NEAREST), (i % cc * 260, i // cc * 260)); t.save(os.path.join(sys.argv[1], k + '.png'))
    im.save(os.path.join(sys.argv[1], 'sheet.png'))
