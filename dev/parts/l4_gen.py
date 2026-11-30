# Карта уровня 4 «Остров Пепсштейна»: данные → проверки → dev/parts/l4_map.json (его читает l4.js через patch_l4.py).
#   python dev/parts/l4_gen.py [--plan папка]
# Игрок идёт от причала (z 100) к храму (z −138). Рельеф — та же формула, что isleHeight в isle_terrain.js (сетка 1,25 м).
# Арена храма (z −139…−104, y 9) завязана на босса: pep.js держит координаты фонтана, чаш и колонн (PEP_OBS) — здесь их не двигать.
# Ритм: причал (учёба) → пляж (бой, 2 яруса, канатка) → ущелье (покой) → джунгли (бой на мостах) → лестница (покой) → вилла (бой, крыши) → лестница (покой) → храм (босс).
import os, sys, json, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lvl_check
from lvl_check import Check
PI = math.pi; S = dict(boxes=[], deco=[], props=[], signs=[], lights=[], pads=[], secrets=[], planes=[], zips=[], coco=[], veg=[], ponds=[], flames=[])
r3 = lambda v: round(float(v), 3); rn = random.Random(44)
def B(x0, x1, y0, y1, z0, z1, m='', s=4): S['boxes'].append([r3((x0 + x1) / 2), r3(y0), r3((z0 + z1) / 2), r3(x1 - x0), r3(y1 - y0), r3(z1 - z0), m, s])
def D(x0, x1, y0, y1, z0, z1, m, s=4): S['deco'].append([r3((x0 + x1) / 2), r3(y0), r3((z0 + z1) / 2), r3(x1 - x0), r3(y1 - y0), r3(z1 - z0), m, s])
def P(n, x, y, z, ry=0, s=1): S['props'].append([n, r3(x), r3(y), r3(z), r3(ry), s])
def L(x, y, z, c, i, d): S['lights'].append([r3(x), r3(y), r3(z), c, i, d])
def sign(t, x, y, z, ry, w, h, fg='#f6f4ee', bg='#1f3f8a'): S['signs'].append([t, x, y, z, r3(ry), w, h, fg, bg])
def pad(x, y, z, vx, vy, vz, k='pad'): S['pads'].append([r3(x), r3(y), r3(z), vx, vy, vz, k])
def plane(t, x, y, z, w, h, ry, u=1, v=1): S['planes'].append([t, r3(x), r3(y), r3(z), r3(w), r3(h), r3(ry), r3(u), r3(v)])
def zipl(a, b): S['zips'].append([[r3(v) for v in a], [r3(v) for v in b]])
def coco(x, y, z): S['coco'].append([r3(x), r3(y), r3(z)])
WARM, AMB, CY = 0xffd09a, 0xffa83c, 0x5fe0c8
X = lambda s, a, b: (a, b) if s > 0 else (-b, -a)

# ================= РЕЛЬЕФ: точная копия isle_terrain.js =================
TG = dict(x0=-104, z0=-214, c=1.25, nx=167, nz=289); SEA = -1.1
ihash = lambda x, z: (lambda s: s - np.floor(s))(np.sin(x * 127.1 + z * 311.7) * 43758.5453)


def inoise(x, z):
    ix, iz = np.floor(x), np.floor(z); fx, fz = x - ix, z - iz; ux, uz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz); a, b, c, d = ihash(ix, iz), ihash(ix + 1, iz), ihash(ix, iz + 1), ihash(ix + 1, iz + 1); return a + (b - a) * ux + (c - a) * uz + (a - b - c + d) * ux * uz


def ifbm(x, z, o=4):
    s, a, f, n = 0, .5, 1, 0
    for _ in range(o): s = s + inoise(x * f, z * f) * a; n += a; f *= 2.03; a *= .5; x = x + 17.3; z = z + 9.1
    return s / n


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lerp = lambda a, b, t: a + (b - a) * t
rmask = lambda x, z, x0, x1, z0, z1, s: ss(x0 - s, x0, x) * ss(x1 + s, x1, x) * ss(z0 - s, z0, z) * ss(z1 + s, z1, z)
COAST = [[0, 41], [14, 40], [28, 35], [40, 27], [50, 12], [55, -12], [57, -45], [59, -80], [56, -115], [50, -148], [38, -174], [18, -190], [0, -195], [-18, -190], [-38, -174], [-50, -148], [-56, -115], [-59, -80], [-57, -45], [-55, -12], [-50, 12], [-40, 27], [-28, 35], [-14, 40]]
CREEK = [[-17.5, -21], [-12, -23.5], [-6, -25], [0, -27.5], [6, -26.5], [11, -28.5], [17.5, -31]]


def poly_d(x, z, C, closed):
    md = np.full(x.shape, 1e9); ins = np.zeros(x.shape, bool); E = list(zip(C, C[1:])) + ([(C[-1], C[0])] if closed else [])
    for (xj, zj), (xi, zi) in E:
        dx, dz = xj - xi, zj - zi; t = np.clip(((x - xi) * dx + (z - zi) * dz) / (dx * dx + dz * dz), 0, 1); md = np.minimum(md, np.hypot(xi + dx * t - x, zi + dz * t - z))
        if closed and zi != zj: ins ^= ((zi > z) != (zj > z)) & (x < (xj - xi) * (z - zi) / (zj - zi) + xi)
    return md, ins


jPath = lambda z: np.sin((z + 8) * .11) * 5.5 * ss(-8, -16, z) * ss(-46, -38, z)
creekD = lambda x, z: poly_d(x, z, CREEK, False)[0]


def height(x, z):
    md, ins = poly_d(x, z, COAST, True); d = np.where(ins, md, -md); bay = ss(10, 22, np.abs(x)) + ss(26, 18, z); d = d + (ifbm(x * .045, z * .045, 3) - .5) * 9 * np.minimum(1, bay)
    h = np.where(d < 0, -1.6 - 6.8 * (1 - np.exp(np.minimum(d, 0) / 14)), np.where(d < 16, -1.6 + .115 * d, .24 + .05 * (d - 16))); h = h + (ifbm(x * .12, z * .12, 3) - .5) * .35 * ss(4, 14, d)
    bm = rmask(x, z, -33, 33, -3, 29, 7); h = lerp(h, np.maximum(h, 1.25 - np.maximum(0, z) * .062), bm); inl = ss(6, 16, d)
    ridge = ss(3, -1, z) * ss(-11, -6.5, z) * (7.5 + ifbm(x * .09, z * .09) * 5) * inl; side = ss(15.5, 19, np.abs(x)) * ss(1, -4, z) * ss(-52, -47, z) * (11 + ifbm(x * .05 + 3, z * .05) * 12) * inl
    head = ss(31, 40, np.abs(x)) * ss(-4, 2, z) * ss(30, 18, z) * (3 + ifbm(x * .08, z * .08) * 7) * ss(2, 10, d); back = ss(-157, -166, z) * (10 + ifbm(x * .04, z * .04 + 5) * 14) * ss(0, 22, d)
    F = lambda v: np.where(v > .02, v, -99); h = np.maximum.reduce([h, F(ridge), F(side), F(head), F(back)])
    gate = rmask(x, z, -3.4, 3.4, -9.5, 1.5, 1.2); h = lerp(h, 1.25 + np.where(z > 0, -.1 * z, 0), gate * inl); jun = rmask(x, z, -15, 15, -46.5, -7.5, 2.2); jf = 1 + (ifbm(x * .15, z * .15) - .5) * .9; cd = creekD(x, z); jf = jf - .9 * ss(2.6, .6, cd)
    jf = lerp(jf, 1.05, ss(2.6, .8, np.abs(x - jPath(z))) * .7 * (cd > 2.8)); h = lerp(h, jf, jun)
    h = lerp(h, .55, rmask(x, z, -21.5, -14.5, -23.2, -18.8, .9))      # ниша за водопадом
    h = lerp(h, 4, rmask(x, z, -34, 34, -102, -50.5, 1.1)); h = lerp(h, 9, rmask(x, z, -28, 28, -157, -103, 1.1))
    k = ss(34, 46, np.abs(x)); h = np.where((rmask(x, z, -34, 34, -102, -50.5, 1.1) < 1) & (z < -48) & (z > -104) & (np.abs(x) > 34), np.minimum(h, lerp(4, h, k)), h); return h


GX, GZ = np.meshgrid(TG['x0'] + np.arange(TG['nx']) * TG['c'], TG['z0'] + np.arange(TG['nz']) * TG['c']); HG = height(GX, GZ)


def tY(x, z):
    fx, fz = (x - TG['x0']) / TG['c'], (z - TG['z0']) / TG['c']; i, j = int(fx), int(fz); u, v = fx - i, fz - j; return float((HG[j, i] * (1 - u) + HG[j, i + 1] * u) * (1 - v) + (HG[j + 1, i] * (1 - u) + HG[j + 1, i + 1] * u) * v)


def rail(ax, at, a0, a1, y, k='rrail'):
    n = max(1, round(abs(a1 - a0) / 2)); st = (a1 - a0) / n
    for i in range(n): u = a0 + st * (i + .5); P(k, *((u, y, at, 0) if ax == 'x' else (at, y, u, PI / 2)), s=[r3(abs(st) / 2), 1, 1])
def steps(x0, x1, z0, z1, y0, y1, n, d, m='plank', full=0):
    for k in range(1, n + 1):
        a, b = (k - 1) / n, k / n; h = y0 + (y1 - y0) * k / n; yb = y0 - .6 if full else max(y0 - .6, h - .55)
        if d == 'x+': B(x0 + (x1 - x0) * a, x0 + (x1 - x0) * b, yb, h, z0, z1, m, 2)
        if d == 'x-': B(x1 - (x1 - x0) * b, x1 - (x1 - x0) * a, yb, h, z0, z1, m, 2)
        if d == 'z-': B(x0, x1, yb, h, z1 - (z1 - z0) * b, z1 - (z1 - z0) * a, m, 2)
        if d == 'z+': B(x0, x1, yb, h, z0 + (z1 - z0) * a, z0 + (z1 - z0) * b, m, 2)
def post(x, z, y1, n='pile', r=.16): y0 = tY(x, z) - .4; P(n, x, y0, z, 0, [1, r3((y1 - y0) / 4), 1]); B(x - r, x + r, y0, y1, z - r, z + r)
def solidp(n, x, y, z, w, h, d, ry=0, s=1): B(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2); P(n, x, y, z, ry, s)
def palm(x, z, v=None, ry=None, s=1.0, nuts=0):
    v = rn.randrange(3) if v is None else v; y = tY(x, z) - .1; ry = rn.random() * 6.28 if ry is None else ry; P('palm%d' % v, x, y, z, ry, r3(s))
    if y > SEA and abs(x) < 36 and z > -158: B(x - .22, x + .22, y, y + 7, z - .22, z + .22)
    if nuts: lean = (1.0, 1.7, 2.4)[v] * s; h = (7.0, 8.8, 10.6)[v] * s; coco(x + math.sin(ry) * lean, y + h - .35, z + math.cos(ry) * lean)

# ================= 1. ПЛЯЖ: x ±33, z −1…38 =================
DK = 3.4; DZ0, DZ1 = 1.8, 7.4
for s in (-1, 1):
    B(*X(s, 10, 29.4), DK - .4, DK, DZ0, DZ1, 'plank', 2); D(*X(s, 9.9, 29.5), DK - .62, DK - .4, DZ1 - .25, DZ1 + .05, 'dwood', 2)
    for x in (10.4, 15, 19.6, 24.2, 29): post(s * x, DZ1 - .2, DK - .4)
    rail('x', DZ1 - .1, *sorted((s * 13.2, s * 21.4)), DK); rail('x', DZ1 - .1, *sorted((s * 25.4, s * 29.2)), DK); rail('z', s * 29.3, DZ0 + .1, DZ1 - .2, DK)
    steps(*X(s, 6.4, 10), 2.4, 5.4, tY(s * 7, 4), DK, 7, 'x+' if s > 0 else 'x-'); steps(*X(s, 21.6, 25.2), DZ1, DZ1 + 4.2, tY(s * 23, DZ1 + 4), DK, 8, 'z-')
    P('torch', s * 11, DK, DZ0 + .5); L(s * 11, DK + 2.2, DZ0 + .5, AMB, .4, 9); P('torch', s * 28.6, DK, DZ1 - .5); L(s * 28.6, DK + 2.2, DZ1 - .5, AMB, .4, 9)
# левое крыло: тики-бар под крышей (на крыше тайник); правое: вышка-маяк с канаткой через весь пляж
P('tikibar', -17.4, DK, 4.4); B(-21, -13.8, DK, DK + 1.15, 4.6, 5.6); B(-21.4, -13.4, DK, DK + 3.2, 1.9, 2.3)
for x, z in ((-21.2, 2.2), (-13.6, 2.2), (-21.2, 6.7), (-13.6, 6.7)): B(x - .16, x + .16, DK, DK + 3.4, z - .16, z + .16)
B(-22.2, -12.6, DK + 3.4, DK + 3.75, 1.6, 7.6); S['secrets'].append([-17.4, DK + 3.75, 4.6]); L(-17.4, DK + 2.8, 4.4, AMB, .55, 12); sign('TIKI · КОКОСЫ · ГАЗИРОВКА', -17.4, DK + 3.05, 7.42, 0, 5.4, .6, '#3a2010', '#f2c14b'); pad(-25.6, DK, 4.2, 5.6, 16.4, .2)
LT = 7.0; B(22.4, 29.2, LT - .35, LT, 1.8, 7.2, 'plank', 2); [B(x - .18, x + .18, DK, LT - .35, z - .18, z + .18) or P('pile', x, DK, z, 0, [1.1, r3((LT - .35 - DK) / 4), 1.1]) for x, z in ((22.7, 2.1), (28.9, 2.1), (22.7, 6.9), (28.9, 6.9))]
rail('x', 2.0, 22.6, 29, LT); rail('z', 29.0, 2, 7, LT); rail('x', 7.0, 25.8, 29, LT); P('hutroof', 25.8, LT, 4.5); [B(x - .12, x + .12, LT, LT + 2.8, z - .12, z + .12) for x, z in ((23.2, 2.4), (28.4, 2.4))]; B(22.6, 29, LT + 2.8, LT + 3.1, 1.8, 7.2); pad(19.2, DK, 3.4, 4.6, 16.2, .6); P('beacon', 28.2, LT, 6.2); L(25.8, LT + 2.2, 4.5, WARM, .5, 10)
# вышка спасателя, сан-дек, контейнер, лодка, валуны
def tower(x, z):
    y = tY(x, z) - .05; B(x - 1.3, x + 1.3, y, y + 2.7, z - 1.3, z + 1.3); P('tower', x, y, z, PI / 2); B(x - 1.2, x + 1.2, y + 2.7, y + 3.8, z - 1.25, z - 1.1); B(x - 1.2, x + 1.2, y + 2.7, y + 3.8, z + 1.1, z + 1.25); steps(x + 1.3, x + 5.1, z - .6, z + .6, tY(x + 4.8, z), y + 2.7, 7, 'x-'); return y + 2.7
TT = tower(-27.2, 25.5); zipl((23.2, LT + 2.5, 6.6), (-25.4, TT + 2.5, 25.5))
SDY = tY(-9.5, 20.5) + 1.25; B(-13.2, -5.8, SDY - 2.2, SDY, 18.2, 23, 'plank', 2); steps(-10.6, -7.6, 23, 25.4, tY(-9, 25), SDY, 4, 'z-'); P('parasol', -11.8, SDY, 19.6, 0); P('lounger', -8.4, SDY, 19.6, PI); P('lounger', -6.8, SDY, 19.6, PI); B(-9, -6.3, SDY, SDY + .5, 18.9, 20.4); post(-13, 18.4, SDY); post(-6, 18.4, SDY); post(-13, 22.8, SDY); post(-6, 22.8, SDY)
CYY = tY(12, 15) - .1; solidp('container', 12.4, CYY, 15.2, 6.2, 2.6, 2.5); solidp('crate', 8.4, tY(8.4, 16), 16.2, 1.3, 1.25, 1.3, .3); solidp('crate', 7.6, tY(7.6, 14.4), 14.4, 1.1, 1.05, 1.1, -.2, .85); solidp('crate', 13, CYY + 2.6, 15.2, 1.3, 1.25, 1.3, .2)
solidp('hulk', 9.2, tY(9.2, 28) - .15, 28.4, 5.4, 1.3, 2.4, 0); solidp('crate', 20.2, tY(20.2, 25) - .1, 25, 1.3, 1.25, 1.3, .5)
for x, z, w, h, d, k, ry in ((19.5, 18.6, 4.4, 2.5, 3.6, 'rock0', .4), (22.6, 20.4, 3, 1.5, 2.6, 'rock1', 1.2), (-18.6, 14.6, 4.2, 2.2, 3.4, 'rock2', 2.1), (-21.4, 16, 2.4, 1.2, 2.2, 'rock1', .3), (2.6, 10.2, 2.6, 1.2, 2.2, 'rock3', .8)): y = tY(x, z) - .5; B(x - w / 2, x + w / 2, y, y + h + .5, z - d / 2, z + d / 2); P(k, x, y, z, ry, [r3(w / 2), r3((h + .5) / 1.6), r3(d / 2)])
for x, z, v, ry in ((-15.2, 10.8, 0, .6), (16.6, 21.6, 1, 3.6), (-3.8, 16.2, 0, 1.4), (6.4, 21.6, 0, 4.4), (-23.4, 20.6, 1, .9), (26.6, 15.2, 1, 4.8), (-30.6, 12, 2, 1.2), (31, 10.4, 2, 5.0)): palm(x, z, v, ry, 1, 1)
for x, z, ry in ((-20.5, 29.8, .2), (21.8, 30.6, PI), (24.2, 31, PI + .1)): P('lounger', x, tY(x, z), z, ry); B(x - .5, x + .5, tY(x, z), tY(x, z) + .5, z - .9, z + .9)
P('parasol', 23, tY(23, 31.6), 31.6); P('parasol', -19, tY(-19, 30), 30); P('surf', 29, tY(29, 21), 21, -.6); B(27.8, 30.2, tY(29, 21), tY(29, 21) + 1.6, 20.6, 21.4); P('kayak', 29.6, tY(29.6, 27) + .05, 27, .4); P('kayak2', 31.2, tY(31, 25) + .05, 25.4, .6); P('cooler', 26.2, tY(26, 30), 30.2, -.4); P('castle', 3.8, tY(3.8, 31), 31.4); P('umbring', -6, tY(-6, 31) + .05, 31.6)
for x, z in ((-4.2, 24), (4.2, 24), (-3.6, 11.5), (3.6, 13.5), (-4.0, 4.2), (4.0, 4.2)): y = tY(x, z); P('torch', x, y, z); B(x - .12, x + .12, y, y + 1.9, z - .12, z + .12); L(x, y + 2.2, z, AMB, .35, 8)
z = 26.4
while z > 1.6: y = max(tY(-1.2, z), tY(1.2, z)); D(-1.2, 1.2, y - .05, y + .05, z - .36, z + .36, 'plank', 2); z -= .9
pad(-29.6, tY(-29.6, 16), 16, 3.2, 15.5, -5.4); pad(15.4, tY(15.4, 11), 11, 1.4, 15.0, -6.6)
for s in (-1, 1):      # края арены — гряда валунов
    for i in range(11): z = 1 + i * 2.6; x = s * (35 + math.sin(z * 1.7) * .8); y = tY(x, z); sc = 1.5 + abs(math.sin(z * 2.3)) * .7; P('rock%d' % (i % 4), x, y - 1, z, z * 1.3, [r3(sc * 1.15), r3(sc * 1.25), r3(sc)]); B(x - 1.3, x + 1.3, y - 1, y - 1 + sc * 1.1 + 1.6, z - 1.4, z + 1.4)

# ================= 2. УЩЕЛЬЕ И ДЖУНГЛИ: x ±15, z −9…−47 =================
P('jgate', 0, 1.25, -1); [B(*X(s, 3.0, 4.5), 1.0, 6.9, -1.75, -.25) for s in (-1, 1)]; B(-3, 3, 4.65, 5.9, -1.45, -.55); B(-4.5, 4.5, 5.9, 40, -1.45, -.55)
for s in (-1, 1): P('torch', s * 5.3, tY(s * 5.3, .9), 1.0); L(s * 5.3, 3.6, 1.0, AMB, .4, 9); P('lantern', s * 3.1, 1.25, -5.2, 0); L(s * 2.8, 3.2, -5.2, AMB, .4, 8)
TP = 6.0; TRE = []
def treehouse(cx, cz, trunk):
    B(cx - 2.6, cx + 2.6, TP - .35, TP, cz - 2.6, cz + 2.6, 'plank', 2); tx, tz = trunk; B(tx - .75, tx + .75, 0, 16, tz - .75, tz + .75); P('bigtree%d' % (len(TRE) % 2), tx, tY(tx, tz) - .2, tz, len(TRE) * 1.9, 1.15); TRE.append((cx, cz)); P('thouse', cx, TP, cz, 0)
    for a in (-1, 1):
        for b in (-1, 1): x, z = cx + a * 2.4, cz + b * 2.4; post(x, z, TP - .35, 'pile', .14)
    L(cx, TP + 1.8, cz, AMB, .5, 10)
treehouse(-10.2, -12, (-12.2, -13.6)); treehouse(10.2, -16.4, (12.2, -18)); treehouse(-10.2, -35, (-12.4, -36.2)); treehouse(10.2, -39, (12.4, -40.4))
def bridge(a, b, w=1.5):
    L_ = math.hypot(b[0] - a[0], b[1] - a[1]); n = round(L_ / .9)
    for i in range(n): t = (i + .5) / n; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; y = TP - .75 * math.sin(math.pi * t); B(x - L_ / n / 2 - .02, x + L_ / n / 2 + .02, y - .14, y, z - w / 2, z + w / 2, 'plank', 2); P('rbridge', x, y, z, 0, [r3(L_ / n / .9), 1, 1])
bridge((-7.6, -12.4), (7.6, -16)); bridge((-7.6, -35.4), (7.6, -38.6)); zipl((8.4, TP + 2.5, -18.6), (-8.4, TP + 1.9, -32.8))
steps(-13.2, -11.2, -20.6, -14.6, tY(-12.4, -20.4), TP, 14, 'z+'); steps(9.4, 11.4, -36.4, -31.0, tY(10.4, -31.4), TP, 14, 'z-')
pad(4.6, tY(4.6, -19.2), -19.2, 6.0, 17.6, 2.4); pad(-4.8, tY(-4.8, -32), -32, -5.8, 17.6, -2.8); pad(12.6, tY(12.6, -10.8), -10.8, -2.0, 17.4, -5.2)
solidp('idol', -8.2, tY(-8.2, -43.4) - .1, -43.6, 4.2, 6.2, 3.4, .35); L(-7.6, 3.4, -41.2, CY, .6, 11)
for x, z, k, h in ((-6.6, -10.2, 'col', 3.6), (6.4, -10.6, 'colb', 2.0), (13.4, -24, 'col', 3.6), (-13.8, -28.6, 'colb', 2.0), (5.6, -44.2, 'col', 3.6), (-2.4, -44.8, 'colb', 2.0)): y = tY(x, z) - .1; solidp(k, x, y, z, 1.0, h, 1.0, rn.random())
solidp('fallen', -1.6, tY(-1.6, -15) - .1, -18.6, 5.0, 1.15, 1.5, 0); solidp('fallen', 7.4, tY(7.4, -23) - .1, -22.4, 4.6, 1.1, 1.4, PI); solidp('altar', 3.4, tY(3.4, -41) - .45, -40.6, 2.4, .9, 1.8, .2)
bx, bz = float(jPath(np.float64(-27.5))), -27.3; P('jbridge', bx, .95, bz, 0); [B(bx - 1.3, bx + 1.3, 0, 1.2 + math.sin(i / 8 * PI) * .35, bz - 2.3 + i * .57 - .3, bz - 2.3 + i * .57 + .3) for i in range(9)]
P('fallrock', -17.2, .4, -21, 0); S['secrets'].append([-19.6, tY(-19.6, -21), -21]); L(-18.6, 2.4, -21, CY, .6, 8); L(-12.5, 2.6, -21.5, 0x9fe8ff, .35, 10)
for x, y, z in ((-5.6, 9.0, -13.4), (5.8, 8.6, -14.6), (-4.2, 8.8, -37.0), (4.6, 8.8, -37.6), (12.4, 7.4, -25.4), (-12.2, 7.6, -29.2)): coco(x, y, z); P('vine', x, y, z, rn.random() * 6)
# лианы-канаты от скалы к скале и сучья: на них висят гроздья
for x0, x1, y, z in ((-17, 17, 13.0, -13.4), (-17, 17, 12.7, -14.6), (-17, 17, 13.0, -37.0), (-17, 17, 12.95, -37.6)): D(x0, x1, y + .05, y + .19, z - .07, z + .07, 'dwood', 2)
for x0, x1, y, z in ((11.4, 18, 11.5, -25.4), (-18, -11.2, 11.7, -29.2)): D(x0, x1, y, y + .42, z - .21, z + .21, 'dwood', 2)
steps(-4, 4, -50.8, -46, 1.05, 4, 7, 'z-', 'stone', 1); [B(*X(s, 4.1, 5.1), 0, 4.8, -50.7, -44.8, 'stone', 2) or P('brazier', s * 4.6, 4.8, -45.4) or L(s * 4.6, 6.2, -45.4, AMB, .5, 10) for s in (-1, 1)]
for s in (-1, 1):      # невидимые стены: через скалы не перелезть и по мелководью не обойти
    B(*X(s, 15.8, 17.0), 0, 40, -47, -24 if s < 0 else -6); s < 0 and B(-17, -15.8, 0, 40, -18, -6)
    for z0, z1, x0, y1 in ((-7, -1, 4.5, 40), (-50.2, -47.8, 35, 40), (-104, -102, 28, 40)):
        B(*X(s, x0, 78), -9, y1, z0, z1)
    B(*X(s, 5.2, 35), -4, 4.1, -50.2, -47.8)
B(-22.6, -21.4, 0, 40, -24.6, -17.4); B(-21.6, -15.8, 0, 40, -25.2, -24.0); B(-21.6, -15.8, 0, 40, -18.0, -16.8)

# ================= 3. ВИЛЛА: x ±33, z −51…−102, y 4 =================
Y = 4; F2 = 8.6; TOP = 12.4
for s in (-1, 1): B(*X(s, 3.1, 34), Y, Y + 2.6, -51.2, -50.6, 'stucco', 2); D(*X(s, 3.0, 34), Y + 2.6, Y + 2.72, -51.3, -50.5, 'pave', 2); B(*X(s, 33.4, 33.8), Y, 40, -102, -50.6); B(*X(s, 3.1, 34), Y + 2.6, 40, -51.1, -50.7); B(*X(s, 7.1, 34), Y - .2, Y + 5.1, -103.2, -102, 'stone', 2); [P('gfence', s * 33.6, Y, -52.6 - i * 2.45, PI / 2) for i in range(20)]
D(-2, 2, Y - .06, Y + .05, -73, -51.5, 'pave', 2); D(-10.2, -2, Y - .06, Y + .05, -76, -72.4, 'pave', 2); D(-10, 14, Y - .06, Y + .05, -93, -89.8, 'pave', 2); D(-3, 3, Y - .06, Y + .05, -102, -93, 'pave', 2)
# дом: нижний этаж открыт, терраса на втором, крыша верхнего объёма
HX0, HX1, HZ0, HZ1 = -31, -13, -90, -66
B(HX0 + .5, HX1 - .5, Y, Y + .2, HZ0 + .5, HZ1 - .5, 'parq', 2.4); D(HX0 + .05, HX1 - .02, Y - .05, Y + .12, HZ0 + .05, HZ1 - .05, 'pave', 2)
def wz(x, z0, z1, y0, y1, m='stucco', t=.6): B(x - t / 2, x + t / 2, y0, y1, z0, z1, m, 2)
def wx(z, x0, x1, y0, y1, m='stucco', t=.6): B(x0, x1, y0, y1, z - t / 2, z + t / 2, m, 2)
for a, b in ((HZ0, -84.6), (-80.4, -75.6), (-71.4, HZ1)): wz(HX0 + .3, a, b, Y, F2 - .4)
for a, b in ((-84.6, -80.4), (-75.6, -71.4)): wz(HX0 + .3, a, b, Y, Y + 1.0); wz(HX0 + .3, a, b, Y + 3.2, F2 - .4); B(HX0 + .2, HX0 + .4, Y + 1, Y + 3.2, a, b); plane('GLASS', HX0 + .3, Y + 2.1, (a + b) / 2, 4.2, 2.2, PI / 2)
for z, o in ((HZ1 - .3, -22), (HZ0 + .3, -24)): wx(z, HX0, o - 2, Y, F2 - .4); wx(z, o + 2, HX1, Y, F2 - .4); wx(z, o - 2, o + 2, Y + 3.2, F2 - .4); P('doorfr', o, Y + .2, z, 0)
for z in (-89.4, -84, -80, -76, -72, -66.6): B(HX1 - .55, HX1 - .05, Y, F2 - .4, z - .25, z + .25, 'dwood', 2) if -89 < z < -67 else None
for a, b in ((-89.2, -84.2), (-79.8, -76.2), (-71.8, -66.8)): B(HX1 - .4, HX1 - .2, Y + .2, F2 - .4, a, b); plane('GLASS', HX1 - .3, (Y + .2 + F2 - .4) / 2, (a + b) / 2, b - a, F2 - .6 - Y, PI / 2); P('gframe', HX1 - .3, Y + .2, (a + b) / 2, PI / 2, [r3((b - a) / 5), 1, 1])
B(HX0 - .6, HX1 + 2.6, F2 - .4, F2, HZ0 - .8, HZ1 + .8, 'salceil', 2.4); D(HX0 - .62, HX1 + 2.62, F2 - .02, F2 + .04, HZ0 - .82, HZ1 + .82, 'plank', 2); D(HX0 - .7, HX1 + 2.7, F2 - .5, F2 - .1, HZ1 + .8, HZ1 + .95, 'dwood', 2); D(HX0 - .7, HX1 + 2.7, F2 - .5, F2 - .1, HZ0 - .95, HZ0 - .8, 'dwood', 2); D(HX1 + 2.6, HX1 + 2.75, F2 - .5, F2 - .1, HZ0 - .95, HZ1 + .95, 'dwood', 2)
B(-29.6, -19.6, F2, TOP - .3, -88, -73, 'slat', 2); B(-30.2, -18.6, TOP - .3, TOP, -88.8, -72.2, 'pave', 2); plane('winb', -19.56, F2 + 1.9, -80.5, 12, 2.4, PI / 2, 3, 1); plane('winb', -24.6, F2 + 1.9, -72.96, 7, 2.2, 0, 2, 1); plane('winb', -24.6, F2 + 1.9, -88.04, 7, 2.2, PI, 2, 1)
rail('z', HX1 + 2.4, HZ0 - .6, -75.2, F2, 'grail'); rail('x', HZ0 - .6, HX0 - .4, HX1 + 2.4, F2, 'grail'); rail('x', HZ1 + .6, HX0 - .4, HX1 - .4, F2, 'grail'); rail('z', HX0 - .4, HZ0 - .6, HZ1 + .6, F2, 'grail')
B(-13, -10.4, F2 - .4, F2, HZ0 - .8, -74.5, '') if 0 else None
steps(-12.8, -10.6, -74.6, -65.0, Y, F2 - .03, 11, 'z-', 'stucco', 1); pad(-16, F2, -70, -3.8, 15.4, -5.2); P('parasol', -16.5, F2, -86.5); [P('lounger', -15.4 + (i % 2) * 1.6, F2, -83 + i * .2, PI / 2) for i in range(2)]; B(-16.4, -12.8, F2, F2 + .5, -84, -82); P('planter', -12, F2, -90); P('planter', -30.6, F2, -67); B(-31.1, -30.1, F2, F2 + .8, -67.5, -66.5); S['secrets'].append([-28.4, TOP, -86.6])
for n, x, z, w, h, d, ry in (('sofa', -25.4, -79.4, 1.2, .9, 4.4, PI / 2), ('ktable', -22.2, -79.4, 1.6, .45, 2.4, 0), ('island', -23.4, -86.6, 4.2, 1.0, 1.6, 0), ('piano', -17.4, -70.4, 2.2, 1.1, 2.6, .5), ('planter', -29.8, -67.6, 1, .9, 1, 0), ('planter', -29.8, -88.4, 1, .9, 1, 0), ('statue', -17.4, -86.4, 1.0, 2.6, 1.0, 0)): solidp(n, x, Y + .2, z, w, h, d, ry)
P('rugv', -22.6, Y + .215, -79.4); P('safe', -30.2, Y + .2, -78, PI / 2); B(-30.6, -29.4, Y + .2, Y + 2.2, -79, -77); [P('plamp', -22, F2 - .4, z) or L(-22, F2 - 1.6, z, WARM, .45, 10) for z in (-86, -79.4, -71)]; plane('art', -30.36, Y + 2.2, -87.2, 3.2, 1.8, PI / 2); plane('art', -30.36, Y + 2.2, -69, 3.2, 1.8, PI / 2)
# бассейн с надувными батутами
PX0, PX1, PZ0, PZ1, PY = 1, 17, -84, -72, Y + 1
for a in ((PX0 - .4, PX1 + .4, PZ0 - .4, PZ0), (PX0 - .4, PX1 + .4, PZ1, PZ1 + .4), (PX0 - .4, PX0, PZ0, PZ1), (PX1, PX1 + .4, PZ0, PZ1)): B(a[0], a[1], Y, PY + .1, a[2], a[3], 'pooltile', 4)
B(PX0, PX1, Y, Y + .12, PZ0, PZ1, 'pooltile', 4); S['ponds'].append(['pool', PX0, PX1, PZ0, PZ1, PY - .14])
for a in ((PX0 - 2.6, PX1 + 3.2, PZ1 + .4, PZ1 + 4.6), (PX0 - 2.6, PX1 + 3.2, PZ0 - 3, PZ0 - .4), (PX1 + .4, PX1 + 3.2, PZ0 - .4, PZ1 + .4)): B(a[0], a[1], Y, PY, a[2], a[3], 'plank', 2)
B(6, 12, Y, Y + .5, PZ1 + 4.6, PZ1 + 5.1, 'plank', 2); B(PX1 + 3.2, PX1 + 4.2, Y, Y + .5, -80, -76, 'plank', 2); B(4, 14, Y, Y + .5, PZ0 - 3.5, PZ0 - 3, 'plank', 2)
pad(4.4, PY - .1, -78, -13.6, 18.6, -.4, 'duck'); pad(13.4, PY - .1, -76.6, 4.2, 18.8, 6.8, 'flam'); P('matt', 9.4, PY - .06, -80.8, .4)
for i in range(5): x = PX0 + 2 + i * 3; P('lounger', x, PY, PZ1 + 2.4, 0); B(x - .5, x + .5, PY, PY + .5, PZ1 + 1.4, PZ1 + 3.2)
for x in (4.4, 10.4): P('parasol', x, PY, PZ1 + 3.8)
P('slide', -.6, Y, -86.6, 0) if 0 else None
# бар у бассейна (крыша ходибельная), вертолётная площадка на помосте, канатка крыша → площадка
P('poolbar', 24, Y, -64); B(21, 27, Y, Y + 1.15, -64.7, -63.3); [B(x - .12, x + .12, Y, Y + 3.5, z - .12, z + .12) for x in (20.4, 27.6) for z in (-66.4, -61.4)]; B(19.8, 28.2, Y + 3.5, Y + 3.8, -67, -60.8, 'slat', 2); L(24, Y + 2.8, -64, WARM, .5, 11); pad(17.2, Y, -60.2, 6.0, 15.6, -3.4)
HY = 5.8; B(15.6, 28.6, Y, HY, -98.6, -86.6, 'conc2', 4); [steps(15.6 - 2.2, 15.6, -94, -91, Y, HY, 4, 'x+', 'pave', 1)]; P('heli', 22.4, HY, -92.8, .6); B(20.8, 24, HY, HY + 3.2, -95.4, -90.2); S['marks'] = [['d_heli', 22.1, -92.6, 10.5, HY]]; [P('flood', x, HY, z) for x, z in ((16.2, -87.2), (28, -87.2), (16.2, -98), (28, -98))]; L(22, HY + 4, -92, WARM, .4, 14); P('zipmast', 19.2, HY, -88.4); B(19.05, 19.35, HY, HY + 4, -88.55, -88.25)
zipl((-19.6, TOP + 2.4, -80), (18.8, HY + 2.6, -88.6)); P('zipmast', -19.4, TOP, -80.2); B(-19.55, -19.25, TOP, TOP + 4, -80.35, -80.05)
solidp('firepit', -6, Y, -93.6, 1.8, .55, 1.8); L(-6, Y + 1.2, -93.6, AMB, .6, 10); [solidp('lsofa', -6 + math.cos(a) * 2.8, Y, -93.6 + math.sin(a) * 2.8, 1.6, .6, 1.6, -a - PI / 2) for a in (.5, 2.6, 4.7)]
solidp('golf', -6.4, Y, -58, 1.8, 1.9, 2.6, .4); solidp('capstat', 8.6, Y, -58.4, 2.4, 3.6, 2.4); L(8.6, Y + 3, -56.6, WARM, .4, 9); P('flag', 30.6, Y, -55.4); solidp('grill', 29.8, Y, -64.6, 1.4, 1.1, .9, PI / 2); P('cabana', 28.4, Y, -78, -PI / 2); B(26.8, 30, Y, Y + .6, -79.4, -76.6); [B(x - .12, x + .12, Y, Y + 2.9, z - .12, z + .12) for x in (26.9, 29.9) for z in (-79.6, -76.4)]
for x0, x1, z0, z1 in ((-31, -29, -62, -54), (-12, -4, -97.4, -96.2), (10, 19, -55.4, -54.2), (30.4, 32, -90, -81), (-24, -14, -55.4, -54.2)): B(x0, x1, Y, Y + 1.35, z0, z1, 'hedge', 2)
for x, z in ((-2.6, -54), (2.6, -54), (-2.6, -64), (2.6, -64), (-10.4, -77), (20.6, -70.4), (-1.6, -90), (4, -95.6), (-4, -100)): P('bollamp', x, Y, z); L(x, Y + 1, z, WARM, .25, 6)
for x, z, v in ((-24, -58.6, 1), (16.4, -57, 0), (-31.6, -95.6, 2), (31, -70.6, 1), (-12, -60.6, 0), (30.8, -98.6, 1), (11, -99, 0), (-18, -97.4, 1)): palm(x, z, v, None, 1.05, 1)
steps(-6, 6, -103.2, -95.2, Y, 9, 10, 'z-', 'stone', 1); [B(*X(s, 6.1, 7.1), Y, 9.2, -103.2, -95.2, 'stone', 2) or P('brazier', s * 6.6, 9.2, -96) or L(s * 6.6, 10.6, -96, AMB, .5, 11) for s in (-1, 1)]

B(-3.2, 3.2, Y + 2.6, 40, -51.1, -50.7); B(-34, 34, 11.5, 40, -104.2, -102.2); [B(*X(s, 27.0, 28.2), 11.5, 40, -157.4, -103.4) for s in (-1, 1)]
# отделка дома: изразцовый цоколь, вторая гостиная, зона отдыха на крыше
for x0, x1, z0, z1 in ((HX0, -24.2, HZ1, HZ1 + .05), (-19.8, HX1 - .6, HZ1, HZ1 + .05), (HX0, -26.2, HZ0 - .05, HZ0), (-21.8, HX1 - .6, HZ0 - .05, HZ0), (HX0 - .05, HX0, HZ0, HZ1)): D(x0, x1, Y, Y + .62, z0, z1, 'pooltile', 4); D(x0, x1, Y + .62, Y + .70, z0 - .01, z1 + .01, 'dwood', 2)
for s in (-1, 1): D(*X(s, 3.1, 34), Y, Y + .5, -51.25, -51.2, 'pooltile', 4)
solidp('sofa', -16.2, Y + .2, -78.6, 1.2, .9, 4.4, -PI / 2); solidp('ktable', -18.6, Y + .2, -78.6, 1.6, .45, 2.4, 0); P('rugv', -18.2, Y + .215, -78.6); solidp('planter', -14.4, Y + .2, -88.8, 1, .9, 1); solidp('statue', -15.2, Y + .2, -67.6, 1.0, 2.6, 1.0)
P('parasol', -23, TOP, -75.4); P('lounger', -24.6, TOP, -75.6, PI / 2); P('lounger', -24.4, TOP, -77.2, PI / 2); solidp('planter', -29.4, TOP, -73, 1, .9, 1); solidp('planter', -19.4, TOP, -87.9, 1, .9, 1); P('cooler', -21.4, TOP, -75, .4)
# ================= 4. ХРАМ: x ±27, z −104…−157, y 9 (координаты арены босса не менять) =================
T = 9; D(-20, 20, T - .02, T + .03, -139, -109, 'plaza', 5)
for x0, z0, x1, z1 in ((-27.6, -157, -27.6, -104), (27.6, -157, 27.6, -104), (-27.6, -103.6, -6.5, -103.6), (6.5, -103.6, 27.6, -103.6), (-27.6, -157.4, 27.6, -157.4)):
    B(min(x0, x1) - .6, max(x0, x1) + .6, T, T + 2.5, min(z0, z1) - .6, max(z0, z1) + .6); V = x0 == x1; a0, a1 = (z0, z1) if V else (x0, x1); n = round((a1 - a0) / 2.4); st = (a1 - a0) / n
    for i in range(n): u = a0 + st * (i + .5); P('balus', *((x0, T, u, PI / 2) if V else (u, T, z0, 0)), s=[r3(st / 2.4), 1, 1])
    ox, oz = (math.copysign(.85, x0) if V else 0), (0 if V else (-.85 if z0 < -130 else .85)); B((x0 + x1) / 2 + ox - (.45 if V else (x1 - x0) / 2), (x0 + x1) / 2 + ox + (.45 if V else (x1 - x0) / 2), T, T + 2.3, (z0 + z1) / 2 + oz - ((z1 - z0) / 2 if V else .45), (z0 + z1) / 2 + oz + ((z1 - z0) / 2 if V else .45), 'hedge', 2)
TZ = -145; B(-8, 8, T, T + .5, TZ - 6.2, TZ + 6.2, 'stone', 2); B(-7.5, 7.5, T + .5, T + 7.7, TZ - 5.7, TZ + 5.7, 'strp', 5); [B(*X(s, 3.1, 7.5), T + .5, T + 7.7, TZ + 5.8, TZ + 6.4, 'strp', 5) for s in (-1, 1)]; B(-7.5, 7.5, T, T + .5, TZ + 6.4, TZ + 10, 'stone', 2); P('temple', 0, T, TZ); [B(x - .45, x + .45, T, T + 7, TZ + 7.75, TZ + 8.65) or P('tcol', x, T + .5, TZ + 8.2) for x in (-5.4, -1.8, 1.8, 5.4)]
P('fount', 0, T, -123); [B(math.cos(i / 16 * 2 * PI) * 4.02 - .5, math.cos(i / 16 * 2 * PI) * 4.02 + .5, T, T + .84, -123 + math.sin(i / 16 * 2 * PI) * 4.02 - .5, -123 + math.sin(i / 16 * 2 * PI) * 4.02 + .5) for i in range(16)]; B(-.65, .65, T, T + 2.06, -123.65, -122.35); B(-1.3, 1.3, T + 2.02, T + 2.46, -124.3, -121.7); S['ponds'].append(['disc', 0, -123, 3.72, T + .6, 0])
for x, z in ((-14, -114), (14, -114), (-14, -134), (14, -134)): B(x - 1, x + 1, T, T + .5, z - 1, z + 1, 'stone', 2); B(x - .7, x + .7, T, T + 4, z - .7, z + .7); P('bowl', x, T + .5, z); L(x, T + 4.5, z, AMB, .5, 11)
for x in (-22, -8, 8, 22): P('tcol', x, T, -108.5, 0, [1, .72, 1]); B(x - .45, x + .45, T, T + 5, -108.95, -108.05)
P('scope', -22, T, -152); [P('urn', s * 24.6, T, z) for s in (-1, 1) for z in (-112, -124, -136, -150)]
for x, z in ((-25, -118), (25, -118), (-19, -154), (19, -154), (-25, -142), (25, -142)): palm(x, z, None, None, 1.05)
sign('ХРАМ ПЕПСШТЕЙНА', 0, T + 7.25, TZ + 10.2, 0, 7, .7, '#f2c14b', '#1f3f8a')

# ================= РАСТИТЕЛЬНОСТЬ =================
NO = [[-3.6, 3.6, -12, 44], [-30, -5.5, .5, 12.5], [5.5, 30, .5, 12.5], [-6, 6, -52, -42], [-34, 34, -103, -50.4], [-28, 28, -158, -103], [-22.5, -11, -25, -13]] + [[a - 3.2, a + 3.2, b - 3.2, b + 3.2] for a, b in TRE]
NB = [(b[0] - b[3] / 2 - .4, b[0] + b[3] / 2 + .4, b[2] - b[5] / 2 - .4, b[2] + b[5] / 2 + .4) for b in S['boxes'] if b[1] < 3]
def freeat(x, z, pad_=0): return all(not (a - pad_ < x < b + pad_ and c - pad_ < z < d + pad_) for a, b, c, d in NO) and all(not (a < x < b and c < z < d) for a, b, c, d in NB)
def scat(x0, x1, z0, z1, gap, n, f, seed):
    r = random.Random(seed); out = []
    for _ in range(n * 14):
        if len(out) >= n: break
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        if f(x, z) and all((x - a) ** 2 + (z - b) ** 2 > gap * gap for a, b in out[-400:]): out.append((x, z))
    return out
def veg(n, x, z, s, ry=None, dy=0): S['veg'].append([n, r3(x), r3(tY(x, z) + dy), r3(z), r3(rn.random() * 6.28 if ry is None else ry), r3(s)])
slope = lambda x, z: math.hypot(tY(x + .8, z) - tY(x - .8, z), tY(x, z + .8) - tY(x, z - .8)) / 1.6
for x, z in scat(-33, 33, -1, 16, 4.6, 14, lambda x, z: (abs(x) > 30 or z < 1) and freeat(x, z, .5) and abs(x) > 5, 3): veg('palm%d' % rn.randrange(3), x, z, .95, -PI / 2 + math.atan2(-x * .02, 1))
for x, z in scat(-50, 50, -4, 30, 6, 28, lambda x, z: abs(x) > 36.5 and tY(x, z) > SEA + .6 and slope(x, z) < .8, 4): veg('palm%d' % rn.randrange(3), x, z, rn.uniform(.85, 1.15))
for x, z in scat(-58, 58, -190, 0, 5.4, 250, lambda x, z: freeat(x, z, 3) and tY(x, z) > SEA + 1 and slope(x, z) < 1.1 and not (abs(x) < 16 and -47 < z < -6), 5):
    k = rn.random(); veg('palm%d' % rn.randrange(3) if k < .4 else 'bigtree%d' % rn.randrange(2), x, z, rn.uniform(.75, 1.1), None, -.2)
for x, z in scat(-14.5, 14.5, -46, -8, 4.5, 14, lambda x, z: freeat(x, z, .4) and abs(x - float(jPath(np.float64(z)))) > 2.6 and float(creekD(np.array([x]), np.array([z]))[0]) > 2.3 and abs(x) > 5, 6): veg('banana', x, z, rn.uniform(.8, 1.1))
for n, gap, cnt, q, sd, s0, s1 in (('fern', 1.9, 110, 2.2, 7, .7, 1.1), ('monst', 2.8, 34, 2.4, 8, .7, 1.1), ('bush', 3.6, 22, 2.6, 10, .7, 1.0), ('flower', 3, 22, 2.0, 11, .8, 1.1)):
    for x, z in scat(-16, 16, -47, -7, gap, cnt, lambda x, z: freeat(x, z, 0) and abs(x - float(jPath(np.float64(z)))) > q and float(creekD(np.array([x]), np.array([z]))[0]) > 1.8 and (abs(x) > 8 or rn.random() < .4), sd): veg(n, x, z, rn.uniform(s0, s1))
for x, z in scat(-58, 58, -180, 0, 3.6, 260, lambda x, z: freeat(x, z, 2) and tY(x, z) > SEA + 1.2 and slope(x, z) < 1.3 and not (abs(x) < 15 and -46 < z < -8), 9): veg(rn.choice(['fern', 'bush', 'bush', 'flower']), x, z, rn.uniform(1, 1.8))
for x, z in scat(-34, 34, -1, 24, 1.5, 170, lambda x, z: freeat(x, z, 0) and (abs(x) > 17 or z < 2 or rn.random() < .15) and tY(x, z) > 0, 12): veg('dune', x, z, rn.uniform(.7, 1.3))
for x, z in scat(-33, 33, -101, -52, 1.25, 330, lambda x, z: all(not (b[0] - b[3] / 2 - .3 < x < b[0] + b[3] / 2 + .3 and b[2] - b[5] / 2 - .3 < z < b[2] + b[5] / 2 + .3) for b in S['boxes'] + S['deco'] if b[1] < 5 and b[1] + b[4] > 3.9 and b[3] < 60), 13): veg('grass', x, z, rn.uniform(.7, 1.15))
for x, z in scat(-26.5, 26.5, -156, -104.5, 1.5, 180, lambda x, z: (abs(x) > 20.5 or z < -139.5 or z > -108.6) and all(not (b[0] - b[3] / 2 - .2 < x < b[0] + b[3] / 2 + .2 and b[2] - b[5] / 2 - .2 < z < b[2] + b[5] / 2 + .2) for b in S['boxes'] if b[1] < 11 and b[1] + b[4] > 9.1), 14): veg('grass', x, z, rn.uniform(.7, 1.1))
for i in range(27): x = -32 + i * 2.46; abs(x) > 4.4 and veg('bougain', x, -52.0, rn.uniform(.9, 1.2))
for x, z in ((-30, -80), (30, -86), (-10, -56.4), (10, -96), (-26, -113), (26, -113), (-26, -150), (26, -150), (-10, -153), (10, -153), (-20, -153), (20, -153)): veg('flower', x, z, 1.4)
for x, z in scat(-56, 56, -8, 44, 3.4, 60, lambda x, z: (abs(x) > 37 or z > 33) and abs(x) > 6 and -3 < tY(x, z) < 2.5, 15): veg('rock%d' % rn.randrange(4), x, z, rn.uniform(.9, 2.4), None, -.4)
for x, z in scat(-58, 58, -195, -4, 6.5, 90, lambda x, z: slope(x, z) > .55 and freeat(x, z, 3), 18): veg('rock%d' % rn.randrange(4), x, z, rn.uniform(1.4, 3.2), None, -.6)
for x, z in scat(-16, 16, -46, -8, 4, 16, lambda x, z: freeat(x, z, .6) and abs(x - float(jPath(np.float64(z)))) > 2.6 and abs(x) > 4, 17): veg('rock%d' % rn.randrange(4), x, z, rn.uniform(.5, .9), None, -.2)
for k, (x, z) in enumerate(CREEK[:-1]):
    for q in (-1, 1): veg('reed', x + rn.uniform(-.5, .5), z + q * 2.5, rn.uniform(.8, 1.2))

for n, x, y, z, ry, s in list(S['props']):
    for dx, dy, r, h in dict(torch=[(0, 1.9, .15, .55)], jgate=[(3.75, 5.95, .46, .95), (-3.75, 5.95, .46, .95)], firepit=[(0, .45, .46, 1.0)], brazier=[(0, .98, .46, 1.1)], bowl=[(0, 3.42, .86, 1.55)]).get(n, ()): S['flames'].append([r3(x + dx), r3(y + dy), r3(z), r, h])
S['level'] = dict(start=[.4, .6, 93], open=[0], par=660, exitTrig=[-3, 3, -138.4, -135.6, 9], rooms=[
    dict(name='ПЛЯЖ', trig=[-28, 28, 3, 34], bounds=[-34, 34, -.6, 38], cp=[0, .25, 33.5], entry=0, exit=1, sp=[[-24, 2, 15], [24, 2, 12.5], [-14, 2, 27], [14, 2, 27], [0, 2, 20], [-6, 2, 8.6], [7, 2, 9], [-27, DK, 3], [14, DK, 5], [-12, DK, 4], [26, LT, 4], [20, 2, 22.5]], waves=[dict(vend=4, can=3), dict(vend=3, can=3, drone=3), dict(golem=1, vend=3, keto=2)]),
    dict(name='ДЖУНГЛИ', trig=[-14, 14, -44, -9], bounds=[-15.5, 15.5, -47.5, -6.5], cp=[0, 1.3, -4], entry=1, exit=2, sp=[[-8, 2, -20.4], [12, 2, -12.2], [-9, 2, -30.6], [9, 2, -34], [0, 2, -22.6], [-5.6, 2, -40], [6, 2, -30.4], [0, 2, -42.6], [-10.2, TP, -11], [10.2, TP, -15.4], [-10.2, TP, -34], [10.2, TP, -38]], waves=[dict(can=5, drone=2), dict(golem=1, keto=2, drone=3), dict(golem=2, vend=3, can=3)]),
    dict(name='ВИЛЛА', trig=[-30, 30, -98, -54], bounds=[-33, 33, -101, -51.4], cp=[0, 4, -53], entry=2, exit=3, sp=[[-28, 4.2, -57], [28, 4.2, -58], [0, 4.2, -66], [-26, 4.2, -96], [26, 4.2, -84], [8, 4.2, -95.6], [-6, 4.2, -78], [30, 4.2, -74], [-16, F2, -78], [-24, TOP, -80], [-22, 4.4, -75], [24, 7.8, -64]], waves=[dict(vend=5, drone=3, keto=2), dict(golem=2, can=4, drone=3), dict(golem=2, keto=3, vend=3, drone=2)]),
    dict(name='ХРАМ', trig=[-24, 24, -136, -110], bounds=[-26, 26, -139, -104.2], cp=[0, 9, -105.5], entry=3, exit=4, bossAt=[0, 9, -129], sp=[[-20, 9.5, -114], [20, 9.5, -114], [-20, 9.5, -132], [20, 9.5, -132], [-8, 9.5, -118], [8, 9.5, -128], [-8, 9.5, -130], [8, 9.5, -116]], waves=[dict(pep=1)])])
for R in S['level']['rooms']: R['sp'] = [[x, r3(tY(x, z) + .25) if y == 2 else y, z] for x, y, z in R['sp']]
DOORS = [[0, .2, 38, 6, 3.3], [0, 1.25, -1, 6, 3.4], [0, 4, -50.9, 6, 2.6], [0, 9, -103.4, 6, 3.2], [0, 9.5, -138.7, 6, 4.2]]

# ================= ПРОВЕРКИ =================
if __name__ == '__main__':
    lo, hi = (-38, -6, -158), (38, 18, 104)

    class TC(Check):
        def stands(s):      # рельеф — сплошной столб в каждой клетке
            G_ = lvl_check.G
            for i in range(s.N[0]):
                for k in range(s.N[2]): x, z = s.lo[0] + (i + .5) * G_, s.lo[2] + (k + .5) * G_; j = int(math.ceil((tY(x, z) - s.lo[1]) / G_ - .5 - 1e-6)); s.sol[i, :max(j, 1), k] = True
            super().stands()
    pier = [[0, -1, 63.5, 5.2, 1.2, 73, ''], [-2.5, .2, 68.5, .25, 1.1, 63, ''], [2.5, .2, 68.5, .25, 1.1, 63, '']]; fix = [[s * 3.6, .2, 38, 1.2, 4.6, .8, ''] for s in (-1, 1)]
    for x, y, z, w, h, pw, pd in ((0, 4, -50.9, 6, 2.6, .8, .9), (0, 9, -103.4, 6, 3.2, 3.65, 1.2), (0, 9.5, -138.7, 6, 4.2, .9, 1.2)): fix += [[q * (w / 2 + pw / 2), y, z, pw, h + .8, pd, ''] for q in (-1, 1)] + [[0, y + h, z, w + 2 * pw, 40 - y - h, pd, '']]      # столбы и перемычки ворот (isleGate)
    base = list(S['boxes']) + pier + fix; mk = lambda ex=(): TC(dict(S, boxes=base + list(ex)), lo, hi); C = mk(); st = S['level']['start']; V = C.reach([st]); VW = C.reach([st], True); C.rooms(st, V, VW)
    for R in S['level']['rooms']: C.near(V, R['cp']) or C.err.append('нет пути: ' + R['name'])
    bad = [p for p in C.traps(V, S['level']['rooms'][-1]['cp']) if tY(p[0], p[2]) > SEA - .2 and abs(p[0]) < 33 and p[2] > -139 and p[1] < 16]
    if len(bad) > 6: C.err.append('из %d клеток нет пути дальше, например %s' % (len(bad), bad[:: max(1, len(bad) // 6)][:7]))
    for dn, tgt in ((1, S['level']['rooms'][1]['cp']), (2, S['level']['rooms'][2]['cp']), (3, S['level']['rooms'][3]['cp'])):
        x, y, z, w, h = DOORS[dn]; C2 = mk([[x, y, z, w, h, 1.0, '']]); V2 = C2.reach([st], True)
        if C2.near(V2, [tgt[0], tgt[1], tgt[2] - (3 if dn == 1 else 0)], 1, 1): C.err.append('дверь %d можно обойти: %s' % (dn, C2.trace(tgt)))
    C.err += C.zfight()[:12]
    for a, b in S['zips']:
        L_ = math.dist(a, b); hit = None
        for i in range(int(L_ / .4)):
            t = (i + .5) / int(L_ / .4); p = [a[q] + (b[q] - a[q]) * t for q in range(3)]
            for dy in (-.1, -1.0, -1.9):
                c = C.cell((p[0], p[1] + dy, p[2]))
                if all(0 <= v < m for v, m in zip(c, C.N)) and C.sol[c] and .04 < t < .965: hit = [round(v, 1) for v in (p[0], p[1] + dy, p[2])]
        if hit: C.err.append('канатка %s задевает %s' % (a, hit))
        if b[1] > a[1]: C.err.append('канатка вверх %s' % a)
    for x, y, z in S['coco']:
        if y - tY(x, z) < 3: C.err.append('кокос низко %s' % [x, y, z])
    nb = len([b for b in S['boxes']]); print('коробок', nb, 'деко', len(S['deco']), 'предметов', len(S['props']), 'видов', len({p[0] for p in S['props']} | {p[0] for p in S['veg']}), 'растений', len(S['veg']), 'ламп', len(S['lights']), '| достижимо', len(V), '/ с отскоками', len(VW))
    for e in C.err: print('!!', e)
    S['tag'] = 1; json.dump(S, open(os.path.join(HERE, 'l4_map.json'), 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':')); print('l4_map.json', os.path.getsize(os.path.join(HERE, 'l4_map.json')) // 1024, 'КБ  ОШИБОК:', len(C.err)); print(sorted({p[0] for p in S['props']} | {p[0] for p in S['veg']}), sorted({b[6] for b in S['boxes'] + S['deco']}), sorted({p[0] for p in S['planes']}))
    if '--plan' in sys.argv:
        from PIL import Image, ImageDraw
        out = sys.argv[sys.argv.index('--plan') + 1]; os.makedirs(out, exist_ok=True); K = 9; X0, X1, Z0, Z1 = -60, 60, -175, 104; W, Hh = (X1 - X0) * K, (Z1 - Z0) * K; X_ = lambda x: (x - X0) * K; Z_ = lambda z: (Z1 - z) * K; im = Image.new('RGB', (W, Hh)); px = im.load()
        for j in range(0, Hh, 3):
            for i in range(0, W, 3):
                x, z = X0 + i / K, Z1 - j / K; h = tY(x, z); sh = .75 + max(-.3, min(.35, (tY(x - 1, z + 1) - h) * .25)); c = (28, 120, 190) if h < -3 else (60, 190, 200) if h < SEA else (226, 196, 128) if z > -2 and h < 2 else (84, 132, 62) if z < -48 else (72, 104, 52); c = (126, 116, 100) if h >= SEA and slope(x, z) > 1.0 else c
                for a in range(3):
                    for b in range(3):
                        if i + a < W and j + b < Hh: px[i + a, j + b] = tuple(int(max(0, min(255, v * sh))) for v in c)
        d = ImageDraw.Draw(im); COL = dict(plank=(196, 140, 84), dwood=(110, 70, 44), stucco=(232, 226, 214), pave=(196, 184, 164), stone=(168, 160, 148), pooltile=(90, 190, 200), hedge=(44, 110, 44), strp=(90, 130, 220), slat=(168, 120, 78), salceil=(232, 214, 180), parq=(170, 104, 60), plaza=(206, 190, 160), conc2=(140, 146, 154))
        for b in sorted(S['boxes'] + S['deco'], key=lambda b: b[1] + b[4]):
            if b[6] in ('', 'salceil'): continue
            c = COL.get(b[6], (200, 90, 200)); t = .62 + min(max(b[1] + b[4] - tY(b[0], b[2]), 0), 9) * .05; d.rectangle((X_(b[0] - b[3] / 2), Z_(b[2] + b[5] / 2), X_(b[0] + b[3] / 2), Z_(b[2] - b[5] / 2)), fill=tuple(int(min(255, v * t)) for v in c), outline=(40, 30, 30) if b[3] > 1 and b[5] > 1 else None)
        for p in S['veg'] + S['props']:
            c = dict(p=(40, 140, 40), b=(30, 100, 40), r=(120, 112, 104)).get(p[0][0]) if p[0][:4] in ('palm', 'bigt', 'rock') else None
            if c: q = 9 if p[0][0] != 'r' else 6; d.ellipse((X_(p[1]) - q, Z_(p[3]) - q, X_(p[1]) + q, Z_(p[3]) + q), outline=c, width=2)
        for a, b in S['zips']: d.line((X_(a[0]), Z_(a[2]), X_(b[0]), Z_(b[2])), fill=(255, 230, 60), width=4)
        for p in S['pads']: d.ellipse((X_(p[0]) - 9, Z_(p[2]) - 9, X_(p[0]) + 9, Z_(p[2]) + 9), outline=(60, 240, 255), width=4)
        for x, y, z in S['coco']: d.ellipse((X_(x) - 5, Z_(z) - 5, X_(x) + 5, Z_(z) + 5), fill=(90, 50, 20), outline=(255, 255, 255))
        for R in S['level']['rooms']:
            for p in R['sp']: d.ellipse((X_(p[0]) - 4, Z_(p[2]) - 4, X_(p[0]) + 4, Z_(p[2]) + 4), fill=(255, 60, 60) if p[1] - tY(p[0], p[2]) < 2.2 else (255, 130, 220))
        for p in S['secrets']: d.ellipse((X_(p[0]) - 8, Z_(p[2]) - 8, X_(p[0]) + 8, Z_(p[2]) + 8), fill=(255, 240, 60))
        for x, y, z, w, h in DOORS: d.line((X_(x - w / 2), Z_(z), X_(x + w / 2), Z_(z)), fill=(255, 40, 40), width=5)
        a = im.crop((0, 60 * K, W, (104 + 50) * K)); b = im.crop((0, (104 + 48) * K, W, Hh)); sh = Image.new('RGB', (W * 2 + 20, max(a.height, b.height))); sh.paste(a, (0, 0)); sh.paste(b, (W + 20, 0)); sh.save(os.path.join(out, 'l4_plan.png'))
