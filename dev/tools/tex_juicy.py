# Текстуры окружения: чистый рисунок, крупные формы, насыщенные палитры со сдвигом оттенка. 128 px на 4 м (32 px/м), точечная фильтрация.
#   python dev/tools/tex_juicy.py [папка для png и листа] → models/textures.js (window.__UGT)
# Материал честный: бетон — бетон, сталь — сталь, медь — медь; сочность даёт свет (vibe.json). Узор — только там, где он бывает в жизни (плитка, инкрустация).
# Правила: 5–7 цветов на палитру, тень уходит в соседний оттенок, блик и тень — полоски в 1–2 пикселя, шума нет, только редкие крупные мазки.
import base64, io, json, os, sys, zlib
import numpy as np
from PIL import Image
MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'models')
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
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
    def save(s, dith=.28, sat=1.06):
        n = s.n; b = np.tile(BAYER, (n // 4, n // 4)); c = np.zeros((n, n, 3))
        for i, p in enumerate(s.p): k = np.clip(np.round(s.v * (len(p) - 1) + b * dith), 0, len(p) - 1).astype(int); q = s.r == i; c[q] = p[k[q]]
        g = c.mean(2, keepdims=True); c = np.clip(g + (c - g) * sat, 0, 255).astype(np.uint8); im = Image.fromarray(c); f = io.BytesIO(); im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f, 'PNG', optimize=True); OUT[s.name] = (f.getvalue(), im); return s


# ---------- палитры: тень → основа → блик; тень всегда со сдвигом к соседнему оттенку
CONC, SHEET = ramp('#2c2a40', '#5c5c6c', '#94908c', '#dcd0b4'), ramp('#503c50', '#a4805c', '#dcb880', '#fff0c8')
RED, GOLD, CREAM = ramp('#3c0424', '#9c0c28', '#dc2430', '#ff9478'), ramp('#402010', '#9c6414', '#e4a828', '#fff0a0'), ramp('#5c4450', '#b89470', '#f0d8a4', '#fff8e0')
STEEL, IRON, GRAPH = ramp('#1c2034', '#48546c', '#8494a4', '#dce4e4'), ramp('#0c1018', '#1c2a30', '#36504c', '#7c9888'), ramp('#080810', '#1a1c28', '#343848', '#6c7484')
COP, COPD, BRICK = ramp('#300a1c', '#8c341c', '#d8743c', '#ffd088'), ramp('#1c0a18', '#582418', '#a0542c', '#eca85c'), ramp('#1c0c18', '#4c201c', '#904828', '#d89058')
WOOD, WOODD, AMB = ramp('#3a1420', '#904c20', '#d48c3c', '#ffdc94'), ramp('#260e18', '#5c2c18', '#9c5828', '#e0a05c'), ramp('#7a2000', '#d86800', '#ffa81c', '#fff0a0')
SAND, GRASS, GRASD = ramp('#b88850', '#e4c07c', '#ffe4ac', '#fff8dc'), ramp('#0c3430', '#247034', '#5ca830', '#c8e058'), ramp('#082a30', '#14543c', '#348040', '#88c04c')
ROCK, STONE, WHITE = ramp('#2c2438', '#645868', '#a09080', '#f0dcb4'), ramp('#54404c', '#a88060', '#e0bc88', '#fff0cc'), ramp('#7890b8', '#c8d4dc', '#f6f0e0', '#ffffff')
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


planks('teak', WOOD).save(); planks('plank', ramp('#34203c', '#7c5040', '#bc8c58', '#f4d8a0')).save(); planks('slat', WOODD, vert=True).save()
t = T('parq', WOOD)
for i in range(8):
    for j in range(8):
        x, y = i * 16, j * 16; b = .4 + .22 * ((i + j) % 2) + (t.R.random() - .5) * .1
        if (i + j) % 2: t.rect(x, y, 16, 16, b); [t.rect(x, y + k, 16, 1, a=-.12) for k in (3, 7, 11, 15)]
        else: t.rect(x, y, 16, 16, b); [t.rect(x + k, y, 1, 16, a=-.12) for k in (3, 7, 11, 15)]
        t.bev(x, y, 16, 16, .16, -.2)
t.save()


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
t = cobble('rock', ROCK, 34, 3, jit=.2, gap=.14); t.strokes(t.v > .2, 90, (10, 34), (3, 6), .07).save()
brick('stone', STONE, 64, 32, .1, .06).strokes(A1, 14, (8, 20), (2, 4), .05).save()
t = T('pooltile', AQUA, v=.6)
for i in range(8):
    for j in range(8): x, y = i * 16, j * 16; t.rect(x, y, 16, 16, .55 + (t.R.random() - .5) * .22).rect(x, y, 16, 1, .98).rect(x, y, 1, 16, .98).rect(x + 2, y + 2, 5, 1, .95)
t.save()
slab('pave', STONE, RED, 64, .1, .06, cor=False).save()
t = T('plaza', STONE, v=.55); q, g = t.pal(ramp('#0c3c5c', '#1c7c8c', '#58b4a4', '#d8f4e0')), t.pal(GOLD)
for i in range(2):
    for j in range(2):
        x, y = i * 64, j * 64; t.rect(x, y, 64, 64, .6 if (i + j) % 2 else .48).rect(x, y, 64, 2, .1).rect(x, y, 2, 64, .1).bev(x + 2, y + 2, 62, 62, .2, -.2)
        if (i + j) % 2: t.dia(x + 33, y + 33, 20, .5, q).dia(x + 33, y + 33, 20, .7, g, t=2).dia(x + 33, y + 33, 12, .75, q).dia(x + 33, y + 33, 5, .7, g)
t.save()
T('stucco', WHITE, v=.72).strokes(A1, 46, (14, 34), (3, 7), .07).save()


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
t = marble('exmar', MARB, VEIN, GOLD, 128, 2, gr=.02, base=.5); t.rect(0, 0, 128, 1, .03, 0).sink(8, 8, 113, 113, .14, -.16, 1); t.save(dith=.16)
t = marble('exflo', MARB, VEIN, GOLD, 64, 4, chk=GRAPH, gr=.03); [t.dia(x + 32, y + 32, 12, .5, 2).dia(x + 32, y + 32, 12, .95, 2, t=1).dia(x + 32, y + 32, 8, .2, 0) for x, y in ((0, 0), (64, 64))]; t.save(dith=.16)
marble('extop', MARB, VEIN, GOLD, 128, 3, ring=1, gr=.03).save()

# ---------- сборка
tot = sum(len(b) for b, _ in OUT.values()); js = '/* текстуры окружения: генерирует dev/tools/tex_juicy.py, руками не править */\nwindow.__UGT=' + json.dumps({k: 'data:image/png;base64,' + base64.b64encode(b).decode() for k, (b, _) in OUT.items()}, separators=(',', ':')) + ';\n'
open(os.path.join(MODELS, 'textures.js'), 'w', newline='\n').write(js); print(len(OUT), 'текстур', tot // 1024, 'КБ')
for k, (b, im) in OUT.items(): print('%s %.2f' % (k, np.asarray(im, float).mean() / 255), end='  ')
if len(sys.argv) > 1:
    os.makedirs(sys.argv[1], exist_ok=True); ks = list(OUT); cc = 8; im = Image.new('RGB', (cc * 260, (len(ks) + cc - 1) // cc * 260))
    for i, k in enumerate(ks): t = OUT[k][1]; im.paste(t if t.width > 128 else t.resize((256, 256), Image.Resampling.NEAREST), (i % cc * 260, i // cc * 260)); t.save(os.path.join(sys.argv[1], k + '.png'))
    im.save(os.path.join(sys.argv[1], 'sheet.png'))
