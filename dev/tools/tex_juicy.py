# Текстуры окружения: чистый рисунок, крупные формы, насыщенные палитры со сдвигом оттенка. 128 px на 4 м (32 px/м), точечная фильтрация.
#   python dev/tools/tex_juicy.py [папка для png и листа] → models/textures.js (window.__UGT)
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
TEAL, TEALD = ramp('#0a1e3c', '#0f5a72', '#1f9a98', '#8ee8cc'), ramp('#081630', '#10385a', '#1c6a82', '#54b4b0')
RED, GOLD, CREAM = ramp('#3c0424', '#a80c2c', '#f02c38', '#ff9a78'), ramp('#4a1c08', '#b06410', '#f0aa20', '#fff0a0'), ramp('#64385c', '#c48850', '#ecb868', '#fff0c0')
SLATE, VIOL, VIOD = ramp('#12103c', '#24407c', '#4c80a8', '#b4e0d8'), ramp('#140a34', '#3a2468', '#6a4a9c', '#b89ae0'), ramp('#0c0624', '#24164a', '#443070', '#7c62ac')
COP, COPD, STEEL = ramp('#300a24', '#8c2c1c', '#e07028', '#ffd080'), ramp('#1e0820', '#5c1c20', '#a84a1c', '#f0a048'), ramp('#1a1a34', '#4a5478', '#8c9cb0', '#e8f4f4')
WOOD, WOODD, AMB = ramp('#3a0f1c', '#9c4818', '#e08a30', '#ffd888'), ramp('#260a18', '#642414', '#a85420', '#e89c50'), ramp('#7a2000', '#d86800', '#ffa81c', '#fff0a0')
SAND, GRASS, GRASD = ramp('#b87840', '#eabb68', '#ffe09a', '#fff6d4'), ramp('#06383a', '#0f7a3c', '#4cb82c', '#c8f050'), ramp('#042a38', '#0a5840', '#1f8a3c', '#78cc3c')
ROCK, STONE, WHITE = ramp('#2c1450', '#6c4078', '#b87878', '#ffd09c'), ramp('#5c3470', '#c47860', '#f4bc78', '#fff2c4'), ramp('#7890b8', '#c8d4dc', '#f6f0e0', '#ffffff')
AQUA, OXB, BLK, CRIM = ramp('#0c4c8c', '#1c9cc4', '#68dcdc', '#e4fff4'), ramp('#1c041c', '#4c0c28', '#8c1c34', '#e0605c'), ramp('#080616', '#16122c', '#2c2648', '#6c64a0'), ramp('#24041c', '#70081c', '#d01c2c', '#ff7c60')


# ---------- завод (уровень 1, арена)
def panels(n, pal, low):
    """стеновая панель 4×4 м: две филёнки с рёбрами и цоколь другого цвета"""
    t = T(n, pal); q = t.pal(low)
    for x in (0, 64):
        t.rect(x, 0, 64, 100, .52).grad(x, 0, 64, 100, .13).bev(x + 1, 1, 62, 98, .28, -.3).rect(x, 0, 1, 100, .05)
        t.rect(x + 8, 9, 48, 82, a=-.1).sink(x + 8, 9, 48, 82)
        for k in range(5): t.rect(x + 13 + k * 8, 15, 4, 70, a=.2).rect(x + 13 + k * 8, 15, 1, 70, a=.16).rect(x + 17 + k * 8, 15, 1, 70, a=-.2)
        for px, py in ((3, 3), (58, 3), (3, 93), (58, 93)): t.bolt(x + px, py)
    t.rect(0, 100, 128, 28, .42, q).grad(0, 101, 128, 26, .16).rect(0, 100, 128, 2, .05).rect(0, 102, 128, 2, .85, q).rect(0, 127, 128, 1, .03, q)
    for x in range(0, 128, 32): t.rect(x, 102, 1, 25, .08).rect(x + 1, 103, 1, 24, .75); t.dia(x + 16, 115, 6, .12, q).dia(x + 16, 115, 4, .9, q)
    t.strokes(t.m(0, 0, 128, 100), 10, (10, 26), (2, 4), .05); return t


panels('ribs', ramp('#4c1444', '#a84438', '#f08c40', '#ffe0a0'), TEAL).save()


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


slab('conc', SLATE, RED).save()
t = slab('stl', ramp('#140c38', '#3c3478', '#7868b8', '#d8c4f4'), GOLD, 64, .05, .05, cor=False, ring=False)
for x in range(8, 128, 16):
    for y in range(8, 128, 16):
        if (x // 16 + y // 16) % 2: t.rect(x - 4, y - 1, 8, 2, a=.15).rect(x - 4, y + 1, 8, 1, a=-.13)
        else: t.rect(x - 1, y - 4, 2, 8, a=.13).rect(x + 1, y - 4, 1, 8, a=-.12)
for x in (0, 64):
    for y in (0, 64): [t.bolt(x + a, y + b) for a, b in ((3, 3), (59, 3), (3, 59), (59, 59))]
t.save()
t = T('plat', SLATE); q = t.pal(GOLD)
for x in (0, 64):
    for y in (0, 64): t.rect(x, y, 64, 64, .5).bev(x, y, 64, 64, .3, -.34).rect(x + 5, y + 5, 54, 54, a=-.12).sink(x + 5, y + 5, 54, 54).dia(x + 32, y + 32, 20, a=.12).dia(x + 32, y + 32, 20, .75, t=2).dia(x + 32, y + 32, 10, .6, q).dia(x + 32, y + 32, 10, .95, q, t=1)
t.strokes(t.r == 0, 14, (6, 18), (2, 4), .05).save()


def coffer(n, pal, acc):
    t = T(n, pal, v=.2); q = t.pal(acc); t.rect(0, 0, 128, 128, .5).bev(0, 0, 128, 128, .22, -.25, 2).rect(12, 12, 104, 104, .34).sink(12, 12, 104, 104, .2, -.26, 3).rect(28, 28, 72, 72, .2).sink(28, 28, 72, 72, .14, -.2, 2).dia(64, 64, 26, .12).dia(64, 64, 22, .42, q).dia(64, 64, 22, .85, q, t=2).dia(64, 64, 8, .1); [t.rect(a, b, 6, 6, .35, q).rect(a, b, 5, 2, .9, q) for a, b in ((3, 3), (119, 3), (3, 119), (119, 119))]; t.strokes(t.r == 0, 12, (10, 30), (3, 6), .04)
    return t


coffer('ceil', TEALD, GOLD).save(); coffer('cei', VIOD, COP).save(); coffer('exceil', BLK, GOLD).save()
t = T('grt', SLATE, v=.04); q = t.pal(GOLD)
for k in range(0, 128, 16): t.rect(0, k, 128, 5, .5).rect(0, k, 128, 1, .9).rect(0, k + 4, 128, 1, .25)
for k in range(0, 128, 16): t.rect(k, 0, 4, 128, .6).rect(k, 0, 1, 128, .95).rect(k + 3, 0, 1, 128, .3)
for k in (0, 64): t.rect(0, k, 128, 8, .5, q).rect(0, k, 128, 1, .95, q).rect(0, k + 7, 128, 1, .1, q)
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
t = T('tile', CREAM); q, g = t.pal(VIOL), t.pal(GOLD)
for i in range(2):
    for j in range(2):
        x, y = i * 64, j * 64; t.rect(x, y, 64, 64, .6 + (.07 if (i + j) % 2 else -.04)).grad(x, y, 64, 64, .08).rect(x, y, 64, 2, .1, q).rect(x, y, 2, 64, .1, q).bev(x + 2, y + 2, 62, 62, .22, -.24).rect(x + 7, y + 7, 52, 52, a=-.04).sink(x + 7, y + 7, 52, 52, .12, -.14)
        if (i + j) % 2: t.dia(x + 33, y + 33, 18, .5, q).dia(x + 33, y + 33, 18, .9, g, t=2).dia(x + 33, y + 33, 8, .65, g).dia(x + 33, y + 33, 8, .98, g, t=1)
t.strokes(t.r == 0, 12, (8, 24), (3, 6), .05).save()
t = slab('stp', VIOL, GOLD, 64, .05, .04, cor=False); t.rect(0, 0, 128, 7, .6, 1).rect(0, 0, 128, 1, 1, 1).rect(0, 6, 128, 1, .1, 1); [t.rect(x, 2, 6, 3, .2, 1) for x in range(5, 128, 16)]; t.save()


def brick(n, pal, w=32, h=16, jit=.14, gap=.04):
    t = T(n, pal, v=gap)
    for j in range(128 // h):
        for i in range(128 // w): x, y = i * w + (j % 2) * w // 2, j * h; t.rect(x + 1, y + 1, w - 2, h - 2, .46 + (t.R.random() - .5) * 2 * jit).grad(x + 1, y + 1, w - 2, h - 2, .07).bev(x + 1, y + 1, w - 2, h - 2, .24, -.24)
    return t


brick('brk', VIOD).save()
slab('pitc', ramp('#140618', '#3a1030', '#70283c', '#c86848'), AMB, 64, .04, .06, cor=False).save()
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


planks('teak', WOOD).save(); planks('plank', ramp('#34143c', '#8c4434', '#d08848', '#ffdc98')).save(); planks('slat', WOODD, vert=True).save()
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
cobble('path', ramp('#3a1c34', '#94583c', '#d89c58', '#ffe4a0'), 70, 4).strokes(ALL, 40, (5, 12), (2, 4), .05).save()
t = cobble('rock', ROCK, 34, 3, jit=.2, gap=.14); t.strokes(t.v > .2, 90, (10, 34), (3, 6), .07).save()
brick('stone', STONE, 64, 32, .1, .06).strokes(A1, 14, (8, 20), (2, 4), .05).save()
t = T('pooltile', AQUA, v=.6)
for i in range(8):
    for j in range(8): x, y = i * 16, j * 16; t.rect(x, y, 16, 16, .55 + (t.R.random() - .5) * .22).rect(x, y, 16, 1, .98).rect(x, y, 1, 16, .98).rect(x + 2, y + 2, 5, 1, .95)
t.save()
slab('pave', STONE, RED, 64, .1, .06, cor=False).save()
t = T('plaza', STONE, v=.55); q, g = t.pal(ramp('#0c3c5c', '#148c94', '#48ccb0', '#d8ffe0')), t.pal(GOLD)
for i in range(2):
    for j in range(2):
        x, y = i * 64, j * 64; t.rect(x, y, 64, 64, .6 if (i + j) % 2 else .48).rect(x, y, 64, 2, .1).rect(x, y, 2, 64, .1).bev(x + 2, y + 2, 62, 62, .2, -.2)
        if (i + j) % 2: t.dia(x + 33, y + 33, 24, .5, q).dia(x + 33, y + 33, 24, .9, g, t=3).dia(x + 33, y + 33, 12, .75, q).dia(x + 33, y + 33, 5, .7, g)
t.save()
T('stucco', WHITE, v=.72).strokes(A1, 46, (14, 34), (3, 7), .07).save()


# ---------- биржа (уровень 5)
def marble(n, pal, vein, acc, cell=64, cnt=7, ring=0, chk=None):
    t = T(n, pal, v=.42); q, g = t.pal(vein), t.pal(acc); c = t.pal(chk) if chk is not None else 0
    t.strokes(A1, 6, (30, 60), (24, 50), .025)
    if chk is not None: t.r[((t.X // cell) + (t.Y // cell)) % 2 == 1] = c
    for _ in range(cnt):
        x, y = t.R.integers(0, 128, 2); dx = 1 if t.R.random() < .5 else -1
        for k in range(int(t.R.integers(24, 60))):
            if t.r[y % 128, x % 128] != c or not c: t.rect(x % 128, y % 128, 2, 1, .62, q)
            x += dx; y += int(t.R.random() < .7); dx = -dx if t.R.random() < .06 else dx
    for i in range(128 // cell):
        for j in range(128 // cell):
            x, y = i * cell, j * cell; t.grad(x, y, cell, cell, .08).rect(x, y, cell, 1, .02, 0).rect(x, y, 1, cell, .02, 0).bev(x + 1, y + 1, cell - 1, cell - 1, .24, -.22)
            if ring: t.rect(x + 5, y + 5, cell - 9, 2, .65, g).rect(x + 5, y + cell - 6, cell - 9, 2, .4, g).rect(x + 5, y + 5, 2, cell - 9, .6, g).rect(x + cell - 6, y + 5, 2, cell - 9, .4, g); [t.dia(x + a, y + b, 5, .7, g).dia(x + a, y + b, 5, .98, g, t=1) for a, b in ((6, 6), (cell - 5, 6), (6, cell - 5), (cell - 5, cell - 5))]
    return t


OXV = ramp('#340824', '#78142c', '#b83c40')
t = marble('exmar', OXB, OXV, GOLD, 128, 5); t.sink(9, 9, 111, 111, .12, -.16, 2); [t.dia(x, y, 9, .05, 0).dia(x, y, 7, .6, 2).dia(x, y, 7, .98, 2, t=1).dia(x, y, 2, .1, 0) for x, y in ((0, 0),)]; t.save()
t = marble('exflo', BLK, ramp('#2c2648', '#3c3470', '#6c60b0'), GOLD, 64, 5, chk=VIOL); [t.dia(x + 32, y + 32, 14, .5, 2).dia(x + 32, y + 32, 14, .98, 2, t=2).dia(x + 32, y + 32, 7, .2, 0) for x, y in ((0, 0), (64, 64))]; t.save()
marble('extop', VIOD, ramp('#24164a', '#443070', '#8c70c8'), GOLD, 128, 4, ring=1).save()

# ---------- сборка
tot = sum(len(b) for b, _ in OUT.values()); js = '/* текстуры окружения: генерирует dev/tools/tex_juicy.py, руками не править */\nwindow.__UGT=' + json.dumps({k: 'data:image/png;base64,' + base64.b64encode(b).decode() for k, (b, _) in OUT.items()}, separators=(',', ':')) + ';\n'
open(os.path.join(MODELS, 'textures.js'), 'w', newline='\n').write(js); print(len(OUT), 'текстур', tot // 1024, 'КБ')
for k, (b, im) in OUT.items(): print('%s %.2f' % (k, np.asarray(im, float).mean() / 255), end='  ')
if len(sys.argv) > 1:
    os.makedirs(sys.argv[1], exist_ok=True); ks = list(OUT); cc = 8; im = Image.new('RGB', (cc * 260, (len(ks) + cc - 1) // cc * 260))
    for i, k in enumerate(ks): t = OUT[k][1]; im.paste(t if t.width > 128 else t.resize((256, 256), Image.Resampling.NEAREST), (i % cc * 260, i // cc * 260)); t.save(os.path.join(sys.argv[1], k + '.png'))
    im.save(os.path.join(sys.argv[1], 'sheet.png'))
