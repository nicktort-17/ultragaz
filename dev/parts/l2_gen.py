# Карта уровня 2 «Сиропные цистерны»: данные → проверки → dev/parts/l2_map.json (его читает l2.js через patch_l2.py).
#   python dev/parts/l2_gen.py [--plan папка]     — собрать, проверить, при желании нарисовать планы залов.
# Игрок идёт в сторону −z. Движение: бег 13 м/с, прыжок +2,24 м, отскок от стены +2 м, рывок 7 м, ступень до 0,55 м.
# Проверки: оболочка без дыр (заливка из старта не выходит наружу), все точки маршрута и тайники достижимы, враги появляются на полу,
# игрок нигде не застревает навсегда, нет совпадающих граней (мерцания).
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
S = dict(boxes=[], deco=[], props=[], signs=[], lights=[], hang=[], pads=[], vents=[], valves=[], doors=[], rafts=[], pools=[], secrets=[], falls=[], glow=[], islands=[], ropes=[])
def r3(v): return round(float(v), 3)
def B(x0, x1, y0, y1, z0, z1, m='', f=''): S['boxes'].append([r3((x0 + x1) / 2), r3(y0), r3((z0 + z1) / 2), r3(x1 - x0), r3(y1 - y0), r3(z1 - z0), m] + ([f] if f else []))
def D(x0, x1, y0, y1, z0, z1, m): S['deco'].append([r3((x0 + x1) / 2), r3(y0), r3((z0 + z1) / 2), r3(x1 - x0), r3(y1 - y0), r3(z1 - z0), m])
def P(n, x, y, z, ry=0, s=1): S['props'].append([n, r3(x), r3(y), r3(z), r3(ry), s])
def L(x, y, z, c, i, d): S['lights'].append([x, y, z, c, i, d])
AMB, CY, WARM, RED = 0xff9a2a, 0x30e8ff, 0xffd09a, 0xff5a20
PI = math.pi
# ---------- стены с проёмами: ops = [(c, w, y0, y1)]
def wall(ax, at, a0, a1, y0, y1, m, ops=(), sides=1):
    if isinstance(m, list):                 # пояса по высоте: [(до какой высоты, материал), …]
        lo = y0
        for top, mm in m:
            t = min(top, y1)
            if t > lo: wall(ax, at, a0, a1, lo, t, mm, [(c, w, max(lo, min(t, o0)), max(lo, min(t, o1))) for c, w, o0, o1 in ops])
            lo = max(lo, t)
        return
    cut = sorted(ops); c = a0
    def put(u0, u1, v0, v1):
        if u1 - u0 > .01 and v1 - v0 > .01: B(*((u0, u1, v0, v1, at, at + 1) if ax == 'x' else (at, at + 1, v0, v1, u0, u1)), m)
    for (q, w, o0, o1) in cut: put(c, q - w / 2, y0, y1); put(q - w / 2, q + w / 2, y0, o0); put(q - w / 2, q + w / 2, o1, y1); c = q + w / 2
    put(c, a1, y0, y1)
def room(x0, x1, z0, z1, H, wm, n=(), s=(), w=(), e=(), floor='stl', ceil='cei', y0=0):
    B(x0 - 1, x1 + 1, y0 - 1, y0, z0 - 1, z1 + 1, floor); B(x0 - 1, x1 + 1, H, H + 1, z0 - 1, z1 + 1, ceil, 'c')
    wall('x', z1, x0 - 1, x1 + 1, y0, H, wm, s); wall('x', z0 - 1, x0 - 1, x1 + 1, y0, H, wm, n); wall('z', x0 - 1, z0, z1, y0, H, wm, w); wall('z', x1, z0, z1, y0, H, wm, e)
def corr(x0, x1, z0, z1, y, H, wm='tile'):
    B(x0 - 1, x1 + 1, y - 1, y, z0, z1, 'stl'); B(x0 - 1, x1 + 1, y + H, y + H + 1, z0, z1, 'cei', 'c'); B(x0 - 1, x0, y, y + H, z0, z1, wm); B(x1, x1 + 1, y, y + H, z0, z1, wm)
def steps(x0, x1, z0, z1, y0, y1, n, d):   # d — куда подниматься: 'x+','x-','z+','z-'
    for k in range(1, n + 1):
        t0, t1 = (k - 1) / n, k / n; h = y0 + (y1 - y0) * k / n
        if d == 'x+': B(x0 + (x1 - x0) * t0, x0 + (x1 - x0) * t1, y0, h, z0, z1, 'stp')
        if d == 'x-': B(x1 - (x1 - x0) * t1, x1 - (x1 - x0) * t0, y0, h, z0, z1, 'stp')
        if d == 'z+': B(x0, x1, y0, h, z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1, 'stp')
        if d == 'z-': B(x0, x1, y0, h, z1 - (z1 - z0) * t1, z1 - (z1 - z0) * t0, 'stp')
def rail(ax, at, a0, a1, y):                # перила из двухметровых секций (без коллизии — движение не цепляется)
    n = max(1, round((a1 - a0) / 2)); st = (a1 - a0) / n
    for i in range(n): u = a0 + st * (i + .5); P('rail', *((u, y, at, 0) if ax == 'x' else (at, y, u, PI / 2)), s=[r3(st / 2), 1, 1])
def edge(x0, x1, z0, z1, y, t=.18):         # полоса-кромка по краю площадки
    x0, x1, z0, z1 = x0 - .012, x1 + .012, z0 - .012, z1 + .012
    for a in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)): D(a[0], a[1], y - .04, y + .025, a[2], a[3], 'hz')
def sign(t, x, y, z, ry, w, h, fg='#f6eee2', bg='#5c1a12'): S['signs'].append([t, x, y, z, r3(ry), w, h, fg, bg])
def pad(x, y, z, vx, vy, vz): S['pads'].append([x, y, z, vx, vy, vz])
def valve(x, y, z, ry): S['valves'].append([x, y, z, r3(ry)])
def door(x, y, z, w, h, o): S['doors'].append([x, y, z, w, h, int(o)]); P('gate', x, y, z, 0, [w / 6, h / 4.5, 1])
def gal(x0, x1, z0, z1, y): B(x0, x1, y - .4, y, z0, z1, 'grt'); edge(x0, x1, z0, z1, y)
def pipe(x, y, z0, z1, k=1, ax='z'):       # труба секциями ~4 м с фланцами
    n = max(1, round((z1 - z0) / 4)); st = (z1 - z0) / n
    for i in range(n): u = z0 + st * (i + .5); P('pipe', *((x, y, u, 0) if ax == 'z' else (u, y, x, PI / 2)), s=[k, k, r3(st / 4)])
def pil(ax, at, vals, y, H, ry, step=0):    # пилястры вдоль стены
    for u in vals: P('pilaster', *((u, y, at) if ax == 'x' else (at, y, u)), ry=ry, s=[1, r3((H - y) / 8), 1])

# ================= 0. ВХОД: служебный лифт под крышей =================
corr(-4, 4, 31, 44, 9, 6); B(-5, 5, 8, 16, 44, 45, 'cop'); P('lift', 0, 9, 41.6); L(0, 13.4, 38, WARM, .55, 16); P('lampw', -3.85, 11.6, 35, PI / 2); P('lampw', 3.85, 11.6, 35, -PI / 2); P('console', -2.9, 9, 42.6, PI * .75); sign('СИРОПНЫЕ ЦИСТЕРНЫ', 0, 14.2, 31.02 + .02, 0, 6, 1)
# ================= 1. ПРИЁМНЫЙ ЗАЛ =================
H1 = 20; room(-20, 20, -14, 30, H1, [(8, 'cop'), (99, 'tile')], n=[(0, 6, 3.2, 7.4)], s=[(0, 6, 9, 13.5)], w=[(0, 4, 11.2, 14.4)])
door(0, 9, 30.5, 6, 4.5, 1); door(0, 3.2, -14.5, 6, 4.2, 0); S['pools'].append(dict(r=[-20, 20, -14, 30], lo=-.3, hi=2.6, rt=30))
B(-4, 4, 8.4, 9, 26, 30, 'grt'); edge(-4, 4, 26, 30, 9); rail('z', -3.9, 26, 30, 9); rail('z', 3.9, 26, 30, 9)
for s in (-1, 1): P('bracket', s * 3.2, 8.4, 30, PI)
for s in (-1, 1):
    X = lambda a, b: (a, b) if s > 0 else (-b, -a)
    B(*X(12, 20), 0, 3.2, -8, 24, 'cop', 't'); D(*X(12, 20), 3.2, 3.22, -8, 24, 'stl'); edge(*X(12, 20), -8, 24, 3.22)
    steps(*X(7.2, 12), 18, 21, 0, 3.2, 6, 'x+' if s > 0 else 'x-'); steps(*X(3, 6), -8, -3.2, 0, 3.2, 6, 'z-')
    B(*X(3, 12), 2.8, 3.2, 7, 9, 'grt'); edge(*X(3, 12), 7, 9, 3.2); rail('x', 7.05, *X(3.4, 11.6), 3.2); rail('x', 8.95, *X(3.4, 11.6), 3.2)
    gal(*X(17, 20), -14, 24, 8); rail('z', s * 17.1, -10.6, 23.4, 8)
    for z in (-9, 2, 13, 23): B(s * 17.2 - .3, s * 17.2 + .3, 3.2, 7.6, z - .3, z + .3); P('post', s * 17.2, 3.2, z, 0, [1, 4.4 / 4, 1])
    B(s * 7.6 - 1.9, s * 7.6 + 1.9, 0, 3.4, 1.4, 4.6); P('pump', s * 7.6, 0, 3, PI / 2 * s); pad(s * 9.4, 0, 13.6, s * 8.4, 22.3, 0)
    valve(s * 19.5, 5.4, 8, -s * PI / 2); P('vbase', s * 19.3, 3.2, 8, -s * PI / 2)
    for z in (-5, 18): P('drum', s * 18.6, 3.2, z, z); P('drum', s * 18.4, 3.2, z + 1.2, z * 2); P('crate', s * 18.7, 3.2, z - 1.6, .2 * z)
    pipe(s * 19.35, 10.4, -14, 30); pipe(s * 19.3, 17.4, -14, 30, 1.4); P('lampw', s * 19.9, 11.2, -8, -s * PI / 2); P('lampw', s * 19.9, 11.2, 16, -s * PI / 2); P('nozzle', s * 12, 8.2, 29.95, PI); S['falls'].append([s * 12, 7.6, 28.9, 2.0, 7.6])
    for z in (-9, 12, 22): P('window', s * 19.96, 13.2, z, -s * PI / 2, 1.15)
    pil('z', s * 19.95, (-12.5, -3.5, 5, 17, 28), 0, H1, -s * PI / 2)
B(-20, 20, 0, 3.2, -14, -8, 'cop', 't'); D(-20, 20, 3.2, 3.22, -14, -8, 'stl'); edge(-20, 20, -14, -8, 3.22)
gal(-17, 17, -14, -11, 8); rail('x', -11.1, -16.4, 16.4, 8)
B(-3, 3, 0, 3.2, 5, 11, 'cop', 't'); D(-3, 3, 3.2, 3.22, 5, 11, 'stl'); edge(-3, 3, 5, 11, 3.22); B(-1.2, 1.2, 2.8, 3.2, -8, 5, 'grt'); rail('z', -1.12, -7.4, 4.6, 3.2); rail('z', 1.12, -7.4, 4.6, 3.2)
P('console', 0, 3.2, 8, PI); B(-1, 1, 3.2, 4.4, 7.5, 8.5)
for x, z in ((-9, 24), (9.4, 25.5), (-3.2, 24.6), (3, 16.4), (-13.5, 26.5)): B(x - .8, x + .8, 0, 1.6, z - .8, z + .8); P('crate', x, 0, z, x, 1.6)
for x, z in ((11, 27.6), (12.2, 26.4), (-10.6, 28), (0, 27.5)): B(x - .5, x + .5, 0, 1.3, z - .5, z + .5); P('drum', x, 0, z, x)
P('skyglass', 0, H1 - .3, 8, 0, [1, 1, 1]); pil('x', -13.95, (-15, -5.2, 5.2, 15), 3.2, H1, 0); P('arch', 0, 3.2, -13.9, 0, 1.0)
P('window', -10, 13.4, -13.96, 0, 1.15); P('window', 10, 13.4, -13.96, 0, 1.15); P('rose', 0, 14.6, -13.94, 0); sign('ПРИЁМНЫЙ ЗАЛ', 0, 10.4, -13.92, 0, 6.4, 1.05)
for x, z in ((-9, 16), (9, 16), (-9, -2), (9, -2)): S['hang'].append([x, H1, z, 12, WARM])
L(0, 2.2, 14, AMB, .5, 26); L(0, 2.2, -2, AMB, .45, 22); L(0, 14, 26, WARM, .5, 24)
# тайник 1: ниша над западной галереей (отскок от стены)
B(-24, -21, 10.2, 11.2, -3, 3, 'brk'); B(-24, -21, 14.4, 15.4, -3, 3, 'brk'); B(-25, -24, 10.2, 15.4, -3, 3, 'brk'); B(-24, -21, 11.2, 14.4, -3, -2, 'brk'); B(-24, -21, 11.2, 14.4, 2, 3, 'brk'); S['secrets'].append([-22.6, 11.2, 0]); P('alcove', -20, 11.2, 0, PI / 2); L(-22, 13, 0, 0xffd23a, .5, 9)
# ================= коридор 1–2 =================
corr(-3.5, 3.5, -27, -15, 3.2, 6.4); L(0, 8, -21, AMB, .5, 14); P('lampw', -3.4, 6.2, -18, PI / 2); P('lampw', 3.4, 6.2, -24, -PI / 2); pipe(-3.05, 8.8, -27, -15, .8); pipe(3.05, 8.8, -27, -15, .8); P('gauge', 3.45, 5.6, -19, -PI / 2); P('gauge', -3.45, 5.6, -23, PI / 2)
# ================= 2. РЕЗЕРВУАР №3 (цилиндр) =================
H2, TC, TR = 32, -48, 19.6; room(-20, 20, -68, -28, H2, 'cop', n=[(0, 6, 14, 18.5)], s=[(0, 6, 3.2, 7.7)], floor='pit')
S['tank'] = dict(x=0, z=TC, r=TR, h=H2, gaps=[[0, 3.2, 7.7], [r3(PI), 14, 18.5]]); door(0, 3.2, -27.5, 6, 4.5, 1); door(0, 14, -68.5, 6, 4.5, 0); S['pools'].append(dict(r=[-20, 20, -68, -28], lo=-.3, hi=8.6, rt=52))
n = 16                                      # грубая оболочка за цилиндром — для снарядов и врагов (игрока держит сам цилиндр)
for i in range(-n // 2, n // 2):
    a0, a1 = i * 40 / n, (i + 1) * 40 / n; am = min(abs(a0), abs(a1)); h = math.sqrt(max(0, (TR + .35) ** 2 - am * am)); dd = 20 - h
    if dd > .25 and max(abs(a0), abs(a1)) > 3.2: B(a0, a1, 0, H2, TC + h, TC + 20); B(a0, a1, 0, H2, TC - 20, TC - h)
B(-6, 6, 0, 3.2, -33.4, -28, 'cop', 't'); D(-6, 6, 3.2, 3.22, -33.4, -28, 'stl'); edge(-6, 6, -33.4, -28, 3.22)
for s in (-1, 1):
    for k in range(8):
        a = s * (.52 + k * .30); x, z, h = math.sin(a) * 16.4, TC + math.cos(a) * 16.4, 4.4 + k * 1.2
        if k == 7: x, z, h = s * 8.6, TC - 15.4, 12.8
        B(x - 2.3, x + 2.3, h - .5, h, z - 2.3, z + 2.3, 'grt'); edge(x - 2.3, x + 2.3, z - 2.3, z + 2.3, h); P('ledge', x, h - .5, z, a + PI)
        if k in (1, 4, 6): P('lampw', math.sin(a) * (TR - .12), h + 2.6, TC + math.cos(a) * (TR - .12), a + PI)
B(-6.4, 6.4, 13.5, 14, -68, -61, 'grt'); edge(-6.4, 6.4, -68, -61, 14); rail('x', -61.1, -6.2, -3.2, 14); rail('x', -61.1, 3.2, 6.2, 14); P('bracket', -5, 13.5, -67.4, 0, 1.3); P('bracket', 5, 13.5, -67.4, 0, 1.3)
B(-2.5, 2.5, 0, H2, TC - 2.5, TC + 2.5); P('pillar', 0, 0, TC, 0, [1, H2 / 32, 1])
B(-5, 5, 6.1, 6.5, TC - 5, TC + 5, 'grt'); edge(-5, 5, TC - 5, TC + 5, 6.5); B(-4, 4, 10.6, 11, TC - 4, TC + 4, 'grt'); edge(-4, 4, TC - 4, TC + 4, 11)
pad(0, 0, -40.6, 0, 20, -4); pad(0, 6.5, -52, 0, 21.8, -9.2)
for s in (-1, 1):
    for q in (-1, 1): S['rafts'].append([s * 7.6, TC + q * 7.6, 4.0, 4.0])
valve(0, 8.6, TC + 2.72, 0); valve(-TR + .25, 9.8, TC, PI / 2); valve(TR - .25, 9.8, TC, -PI / 2)
B(6.6, 10.2, 17.0, 17.4, -66.2, -63.0, 'grt'); edge(6.6, 10.2, -66.2, -63.0, 17.4); S['secrets'].append([8.6, 17.4, -64.4]); L(8.6, 19, -64.4, 0xffd23a, .4, 8)
sign('РЕЗЕРВУАР №3', 0, 21.5, -67.02, 0, 8, 1.4); P('nozzle', -14.2, 24, TC - 13.4, .82); S['falls'].append([-13.5, 23.5, TC - 12.7, 2.2, 23.5]); P('nozzle', 14.2, 26, TC + 13.4, PI + .82); S['falls'].append([13.5, 25.5, TC + 12.7, 2.2, 25.5])
L(0, 24, TC, WARM, .7, 46); L(-11, 5, TC, AMB, .5, 26); L(11, 5, TC, AMB, .5, 26); L(0, 17.5, -64, CY, .35, 14); P('rose', 0, 26, TC - TR + .15, 0); S['hang'].append([-7, H2, TC + 7, 20, WARM]); S['hang'].append([7, H2, TC - 7, 20, WARM])
for q in range(6): P('chain', math.sin(q * 1.05 + .5) * 12, H2, TC + math.cos(q * 1.05 + .5) * 12, q)
# ================= коридор 2–3 и шахта вниз =================
corr(-3.5, 3.5, -82, -69, 14, 6); L(0, 18.6, -75, WARM, .5, 14); P('lampw', -3.4, 16.8, -73, PI / 2); P('lampw', 3.4, 16.8, -79, -PI / 2); P('window', -3.46, 17.6, -76, PI / 2, .8); P('window', 3.46, 17.6, -76, -PI / 2, .8); P('drum', 2.6, 14, -71, 1); P('crate', -2.6, 14, -80.4, .3)
room(-5, 5, -93, -83, 21, 'brk', s=[(0, 7, 14, 20)], n=[(0, 6, 0, 4.5)]); P('chain', -3, 21, -90, 0); P('chain', 3.2, 21, -86, 1); pipe(-92.6, 9, -5, 5, .8, 'x'); P('lampw', -4.9, 4, -88, PI / 2); P('lampw', 4.9, 10, -88, -PI / 2); L(0, 3, -88, RED, .55, 14); L(0, 13, -88, WARM, .4, 14); sign('КОТЕЛЬНАЯ', 0, 6.2, -92.95, 0, 4, .8)
edge(-3.5, 3.5, -83, -82.4, 14)
corr(-3.5, 3.5, -97, -94, 0, 6, 'brk'); L(0, 4, -96, RED, .4, 9)
# ================= 3. КОТЕЛЬНЫЙ НЕФ =================
H3 = 24; room(-24, 24, -150, -98, H3, 'brk', s=[(0, 6, 0, 4.5)], n=[(0, 6, 2.8, 7.3)], floor='stl')
door(0, 0, -97.5, 6, 4.5, 1); door(0, 2.8, -150.5, 6, 4.5, 0)
BZ = (-107, -118, -129, -140)
for s in (-1, 1):
    X = lambda a, b: (a, b) if s > 0 else (-b, -a)
    for z in BZ: B(s * 10 - 2.5, s * 10 + 2.5, 0, 10, z - 2.5, z + 2.5); P('boiler', s * 10, 0, z, -s * PI / 2); L(s * 6.4, 2, z, RED, .45, 12)
    B(*X(16, 24), 0, 2.8, -146, -104, 'cop', 't'); D(*X(16, 24), 2.8, 2.82, -146, -104, 'stl'); edge(*X(16, 24), -146, -104, 2.82)
    steps(*X(17, 21), -104, -99.2, 0, 2.8, 6, 'z-'); steps(*X(11.6, 16), -114, -111, 0, 2.8, 6, 'x+' if s > 0 else 'x-'); steps(*X(11.6, 16), -136, -133, 0, 2.8, 6, 'x+' if s > 0 else 'x-')
    gal(*X(20.5, 24), -148, -104, 8); rail('z', s * 20.6, -132.6, -114.6, 8); rail('z', s * 20.6, -147.6, -136.4, 8); rail('z', s * 20.6, -110.8, -104.4, 8)
    for z in (-106, -116, -124, -131, -138, -146): B(s * 20.8 - .3, s * 20.8 + .3, 2.8 if z > -146 else 0, 7.6, z - .3, z + .3); P('post', s * 20.8, 2.8, z, 0, [1, 1.2, 1])
    pad(s * 18.2, 2.82, -125, s * 4.4, 18.6, 0); pad(s * 18.2, 2.82, -108, s * 4.4, 18.6, 0)
    for z in (-104, -112.5, -123.5, -134.5, -146): P('rib', s * 23.95, 0, z, -s * PI / 2)
    for z in (-108, -118, -129, -140): P('window', s * 23.96, 14, z, -s * PI / 2, 1.3)
    P('furnace', s * 7.4, 2.8, -148.9, 0); P('drum', s * 22.8, 2.8, -119, 1); P('drum', s * 22.6, 2.8, -120.3, 2); P('crate', s * 22.7, 2.8, -143.5, .4); P('crate', s * 14.6, 0, -101, .3, 1.4); B(s * 14.6 - .7, s * 14.6 + .7, 0, 1.4, -101.7, -100.3)
    pipe(s * 23.3, 11.6, -150, -98, 1.2); P('gauge', s * 23.9, 5.2, -112, -s * PI / 2); P('gauge', s * 23.9, 5.2, -135, -s * PI / 2); P('lampw', s * 23.9, 5.4, -123.5, -s * PI / 2); P('lampw', s * 23.9, 10.4, -112.5, -s * PI / 2); P('lampw', s * 23.9, 10.4, -134.5, -s * PI / 2)
    S['vents'].append([s * 14.2, 0, -124, 2.6])
for z0, z1 in ((-114.5, -111.5), (-136, -133)): B(-20.5, 20.5, 7.6, 8, z0, z1, 'grt'); edge(-20.5, 20.5, z0, z1, 8); rail('x', z0 + .1, -19.5, 19.5, 8); rail('x', z1 - .1, -19.5, 19.5, 8)
for i, z in enumerate((-107, -118, -129)): S['vents'].append([0, 0, z, i * 1.5])
B(-12, 12, 0, 2.8, -150, -143, 'cop', 't'); D(-12, 12, 2.8, 2.82, -150, -143, 'stl'); edge(-12, 12, -150, -143, 2.82); steps(-4, 4, -143, -138.2, 0, 2.8, 6, 'z-')
P('arch', 0, 2.8, -149.9, 0, 1.15); P('rose', 0, 15.5, -149.94, 0, 1.4); sign('КОТЕЛЬНЫЙ НЕФ', 0, 10.4, -149.92, 0, 7, 1.1); sign('ПАР ПО ЧАСАМ — ЛЕТИ', 0, 6.2, -98.06, PI, 5.4, .8)
for z in (-112.5, -123.5, -134.5): S['hang'].append([0, H3, z, 10, WARM])
L(0, 15, -124, WARM, .55, 40); S['secrets'].append([-10, 10, -129])
# ================= коридор к боссу =================
corr(-3.5, 3.5, -161, -151, 2.8, 6); L(0, 7, -156, AMB, .5, 13); P('lampw', -3.4, 5.6, -154, PI / 2); P('lampw', 3.4, 5.6, -154, -PI / 2); P('window', -3.46, 6.6, -157.5, PI / 2, .75); P('window', 3.46, 6.6, -157.5, -PI / 2, .75); P('console', 2.6, 2.8, -152.4, -2.2)
# ================= 4. СЕРДЦЕ СИРОПА =================
X1, Z0, Z1, H4, PD, RW, CZ = 30, -222, -162, 26, -18, 6, -192
B(-X1 - 1, X1 + 1, PD - 1, PD, Z0 - 1, Z1 + 1, 'pit'); B(-X1 - 1, X1 + 1, H4, H4 + 1, Z0 - 1, Z1 + 1, 'cei', 'c')
W4 = [(10.8, 'cop'), (99, 'tile')]; wall('x', Z1, -X1 - 1, X1 + 1, PD, H4, W4, [(0, 6, 2.8, 7.3)]); wall('x', Z0 - 1, -X1 - 1, X1 + 1, PD, H4, W4, [(0, 6, 2.8, 7.3)]); wall('z', -X1 - 1, Z0, Z1, PD, H4, W4); wall('z', X1, Z0, Z1, PD, H4, W4)
for x0, x1, z0, z1 in ((-X1, X1, Z1 - RW, Z1), (-X1, X1, Z0, Z0 + RW), (-X1, -X1 + RW, Z0 + RW, Z1 - RW), (X1 - RW, X1, Z0 + RW, Z1 - RW)): B(x0, x1, PD, 2.8, z0, z1, 'cop', 't'); D(x0, x1, 2.8, 2.82, z0, z1, 'stl')
for a in ((-X1 + RW - .188, X1 - RW + .188, Z1 - RW - .012, Z1 - RW + .2), (-X1 + RW - .188, X1 - RW + .188, Z0 + RW - .2, Z0 + RW + .012), (-X1 + RW - .2, -X1 + RW + .012, Z0 + RW + .012, Z1 - RW - .012), (X1 - RW - .012, X1 - RW + .2, Z0 + RW + .012, Z1 - RW - .012)): D(a[0], a[1], 2.78, 2.85, a[2], a[3], 'hz')
door(0, 2.8, Z1 + .5, 6, 4.5, 1); door(0, 2.8, Z0 - .5, 6, 4.5, 0); S['pools'].append(dict(r=[-X1, X1, Z0, Z1], lo=2.2, hi=2.45, rt=26, dry=2.2, deep=1, q=1))
for s in (-1, 1):
    for z, q in ((Z1 - 3.25, 1), (Z0 + 3.25, -1)):
        x0, x1 = (23.5, 30) if s > 0 else (-30, -23.5); B(x0, x1, 2.8, 6.8, z - 3.25, z + 3.25, 'cop', 't'); D(x0, x1, 6.8, 6.82, z - 3.25, z + 3.25, 'stl'); edge(x0, x1, z - 3.25, z + 3.25, 6.82); pad(s * 27, 2.82, z - q * 9.4, 0, 16.4, q * 9.2); P('bastion', s * 26.75, 2.8, z, 0)
    for z in (-180, -204): valve(s * 29.5, 5.2, z, -s * PI / 2); P('vbase', s * 29.3, 2.8, z, -s * PI / 2)
    for z in (-174, -186, -198, -210): P('rib', s * 29.95, 0, z, -s * PI / 2, [1.2, 1.07, 1.25])
    for z in (-180, -192, -204): P('window', s * 29.96, 15.5, z, -s * PI / 2, 1.6)
    for x in (9, 18): P('window', s * x, 14.5, Z1 - .04, PI, 1.4); P('pilasterB', s * (x - 4.5), 2.8, Z1 - .05, PI)
    P('lampw', s * 29.9, 8, -192, -s * PI / 2); P('nozzle', s * 29.95, 12, -192, -s * PI / 2, 1.3); S['falls'].append([s * 28.6, 11.4, -192, 2.6, 8.6]); P('lampw', s * 4.2, 6.2, Z1 - .1, PI); P('lampw', s * 4.2, 6.2, Z0 + .1, 0)
P('organ', -11.4, 2.8, Z0 + 2.3, 0, [1.25, 1.6, 1.25]); P('organ', 11.4, 2.8, Z0 + 2.3, 0, [1.25, 1.6, 1.25]); B(-17.6, -5.2, 2.8, 6.6, Z0, Z0 + 3.1); B(5.2, 17.6, 2.8, 6.6, Z0, Z0 + 3.1); P('arch', 0, 2.8, Z0 + .12, 0, 1.15); P('rose', 0, 17, Z0 + .06, 0, 1.6); sign('СЕРДЦЕ СИРОПА', 0, 11.2, Z0 + .08, 0, 10, 1.6)
for k in range(8):
    a = (k + .5) / 8 * 2 * PI; x, z = math.sin(a) * 15.5, CZ + math.cos(a) * 15.5; S['islands'].append([r3(x), r3(z), 3.2, 2.8, PD]); st = 1.6
    for i in range(4): zz = -3.2 + st * (i + .5); hw = math.sqrt(3.2 ** 2 - zz * zz); B(x - hw, x + hw, PD, 2.8, z + zz - st / 2, z + zz + st / 2)
    P('isle', x, 2.8, z, a)
for x, z, w, d in ((-12, Z1 - RW - .9, 5, 1.8), (12, Z1 - RW - .9, 5, 1.8), (-12, Z0 + RW + .9, 5, 1.8), (12, Z0 + RW + .9, 5, 1.8), (-X1 + RW + .9, -180, 1.8, 5), (-X1 + RW + .9, -204, 1.8, 5), (X1 - RW - .9, -180, 1.8, 5), (X1 - RW - .9, -204, 1.8, 5)): B(x - w / 2, x + w / 2, PD, 2.4, z - d / 2, z + d / 2, 'crt')
L(-18, 7, -178, AMB, .5, 30); L(18, 7, -206, AMB, .5, 30); L(0, 3, CZ, AMB, .65, 36); L(0, 16, Z0 + 6, WARM, .6, 30)
for x, z in ((-15, -177), (15, -177), (-15, -207), (15, -207), (0, CZ)): S['hang'].append([x, H4, z, 14, WARM])
corr(-3.5, 3.5, -233, -223, 2.8, 6); B(-4.5, 4.5, 1.8, 9.8, -234, -233, 'cop'); L(0, 7, -228, 0x7affc0, .5, 13); P('lift', 0, 2.8, -231.2, PI); P('lampw', -3.4, 5.6, -226, PI / 2); P('lampw', 3.4, 5.6, -226, -PI / 2)
S['mapB'] = [-32, 32, -235, 46]; S['boss'] = dict(x=0, z=CZ, r=19, shore=2.82, x1=X1, z0=Z0, z1=Z1, rw=RW)
S['level'] = dict(start=[0, 9, 41], open=[0, 2, 4, 6], exitTrig=[-3.4, 3.4, -233, -225, 2.8], par=540, rooms=[
 dict(name='ПРИЁМНЫЙ ЗАЛ', trig=[-20, 20, -13.5, 25.4], bounds=[-20.5, 20.5, -14.5, 30.5], cp=[0, 9, 28.4], entry=0, exit=1, sp=[[-15, 3.2, -3], [15, 3.2, -3], [-15, 3.2, 14], [15, 3.2, 14], [-8, 3.2, -11], [8, 3.2, -11], [0, 3.2, 9.8], [0, 0, 15], [-5, 0, 22], [5, 0, 22], [-18.5, 8, 4], [18.5, 8, 4]], waves=[dict(vend=4, can=3), dict(can=4, vend=3, drone=2), dict(golem=1, vend=2, can=3, drone=2)]),
 dict(name='РЕЗЕРВУАР', trig=[-20, 20, -67, -33.2], bounds=[-20.5, 20.5, -68.5, -27.5], zone=[0, -48, 19.3], cp=[0, 3.2, -30.4], entry=2, exit=3, sp=[[-11, 0, -50], [11, 0, -50], [3.9, 6.5, -48], [-3.9, 6.5, -48], [0, 0, -60], [-12, 0, -40], [12, 0, -40], [4.6, 14, -64.5], [-4.6, 14, -64.5]], waves=[dict(jelly=2, vend=3, can=2), dict(golem=1, jelly=3, can=2), dict(jelly=4, vend=3, drone=2)]),
 dict(name='КОТЕЛЬНЫЙ НЕФ', trig=[-24, 24, -149, -102.5], bounds=[-24.5, 24.5, -150.5, -97.5], cp=[0, 0, -100.5], entry=4, exit=5, sp=[[0, 0, -113], [0, 0, -124], [0, 0, -134], [-18.5, 2.8, -118], [18.5, 2.8, -118], [-18.5, 2.8, -140], [18.5, 2.8, -140], [-22, 8, -126], [22, 8, -126], [0, 8, -134.5], [0, 2.8, -146.5], [-4.6, 0, -119]], waves=[dict(vend=4, drone=2, can=2), dict(golem=2, can=4, drone=2), dict(golem=2, vend=3, jelly=2, drone=2)]),
 dict(name='СЕРДЦЕ СИРОПА', trig=[-30, 30, -222, -167.2], bounds=[-30.5, 30.5, -222.5, -161.5], cp=[8, 2.8, -164.6], entry=6, exit=7, bossAt=[0, 0, CZ], sp=[[r3(math.sin((k + .5) / 8 * 2 * PI) * 15.5), 2.8, r3(CZ + math.cos((k + .5) / 8 * 2 * PI) * 15.5)] for k in range(8)], waves=[dict(queen=1)], rein=[dict(at=.7, w=dict(jelly=2)), dict(at=.35, w=dict(jelly=3))])])

# ================= ПРОВЕРКИ =================
G = .5; XA, XB, YA, YB, ZA, ZB = -34, 34, -20, 36, -237, 48; NX, NY, NZ = int((XB - XA) / G), int((YB - YA) / G), int((ZB - ZA) / G)
sol = np.zeros((NX, NY, NZ), bool); err = []
def ci(v, a): return (v - a) / G
for b in S['boxes']:
    x, y, z, w, h, d = b[:6]; i0, i1 = [int(math.ceil(ci(x + s * w / 2, XA) - .5 - 1e-6)) for s in (-1, 1)]; j0, j1 = [int(math.ceil(ci(v, YA) - .5 - 1e-6)) for v in (y, y + h)]; k0, k1 = [int(math.ceil(ci(z + s * d / 2, ZA) - .5 - 1e-6)) for s in (-1, 1)]
    if j1 == j0: j1 = j0 + 1
    sol[max(0, i0):max(0, i1), max(0, j0):max(0, j1), max(0, k0):max(0, k1)] = True
cell = lambda p: (int(ci(p[0], XA)), int(ci(p[1] + .01, YA)), int(ci(p[2], ZA)))
# цилиндр резервуара — твёрдый снаружи, кроме проёмов
T = S['tank']; xs = XA + (np.arange(NX) + .5) * G; ys = YA + (np.arange(NY) + .5) * G; zs = ZA + (np.arange(NZ) + .5) * G
# 1. дыры: заливка из старта
def flood(start):
    seen = np.zeros_like(sol); fr = np.array([start]); seen[start] = True; out = None
    D6 = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
    while len(fr):
        n = (fr[:, None, :] + D6[None]).reshape(-1, 3); ok = (n >= 0).all(1) & (n < (NX, NY, NZ)).all(1)
        if not ok.all(): return seen, fr[0]
        f = np.ravel_multi_index(n.T, sol.shape); f = np.unique(f); f = f[~sol.ravel()[f] & ~seen.ravel()[f]]; seen.ravel()[f] = True; fr = np.array(np.unravel_index(f, sol.shape)).T
    return seen, None
st = cell([S['level']['start'][0], S['level']['start'][1] + 1, S['level']['start'][2]]); seen, leak = flood(st)
if leak is not None: err.append('ДЫРА В ОБОЛОЧКЕ около %s' % [round(a + (int(v) + .5) * G, 1) for a, v in zip((XA, YA, ZA), leak)])
# 2. где можно стоять: опора снизу, 2 м свободно сверху, достижимо заливкой
fl = np.zeros_like(sol); fl[:, 1:, :] = sol[:, :-1, :] & ~sol[:, 1:, :] & seen[:, 1:, :]
for q in range(1, 4): fl[:, :-q, :] &= ~sol[:, q:, :]
stand = {}
for i, j, k in np.argwhere(fl): stand.setdefault((int(i), int(k)), []).append(int(j))
free = lambda i, j, k: 0 <= i < NX and 0 <= j < NY and 0 <= k < NZ and not sol[i, j, k]
def clear(i0, j, k0, i1, k1, hh=3):
    n = max(abs(i1 - i0), abs(k1 - k0), 1)
    for t in range(n + 1):
        a, c = round(i0 + (i1 - i0) * t / n), round(k0 + (k1 - k0) * t / n)
        for q in range(hh):
            if not free(a, j + q, c): return False
    return True
def drop(i, j, k):      # падение вниз до опоры
    while j > 0 and not sol[i, j - 1, k]: j -= 1
    return j
R = [(a, c) for a in range(-12, 13, 2) for c in range(-12, 13, 2) if 0 < a * a + c * c <= 144]
def arc(x, y, z, vx, vy, vz):
    for _ in range(400):
        dt = .02; x += vx * dt; z += vz * dt; y += vy * dt; vy -= 27 * dt; c = cell((x, y, z))
        if not all(0 <= v < m for v, m in zip(c, (NX, NY, NZ))): return None
        if sol[c]:
            if vy < 0: return (c[0], c[1] + 1, c[2])
            x -= vx * dt; z -= vz * dt; vx = vz = 0
    return None
def reach(wallj):
    q0 = cell(S['level']['start']); q = [(q0[0], drop(*q0), q0[2])]; vis = set(q); par = {q[0]: None}; hi = 0
    ex = {}
    for p in S['pads']:
        c = cell(p[:3]); a = arc(*[p[0], p[1] + .3, p[2]], *p[3:6])
        if a is None: err.append('гейзер %s никуда не приводит' % p[:3]); continue
        for di in range(-2, 3):
            for dk in range(-2, 3): ex.setdefault((c[0] + di, c[2] + dk), []).append(('pad', a, c[1]))
    for v in S['vents']:
        c = cell(v[:3])
        for di in range(-2, 3):
            for dk in range(-2, 3): ex.setdefault((c[0] + di, c[2] + dk), []).append(('vent', None, c[1]))
    while q:
        i, j, k = q.pop(); nx = []
        for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if free(i + a, j + 1, k + c) and free(i + a, j + 2, k + c):
                jj = drop(i + a, j + 1, k + c)
                if jj > 3 or YA + jj * G > -19: nx.append((i + a, jj, k + c))
        for a, c in R:
            for jt in stand.get((i + a, k + c), ()):
                up = jt - j
                if -2 <= up <= 4:
                    top = max(j, jt) + 1
                    if all(free(i, j + h, k) for h in range(max(up, 0) + 4)) and clear(i, top, k, i + a, k + c, 2): nx.append((i + a, jt, k + c))
        if wallj and any(not free(i + a, j + 5, k + c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2))):
            for a in range(-6, 7):
                for c in range(-6, 7):
                    for jt in stand.get((i + a, k + c), ()):
                        if 4 < jt - j <= 8 and all(free(i, j + h, k) for h in range(jt - j + 3)) and clear(i, jt, k, i + a, k + c, 3): nx.append((i + a, jt, k + c))
        for kind, tgt, jy in ex.get((i, k), ()):
            if abs(jy - j) > 1: continue
            if kind == 'pad': nx.append((tgt[0], drop(*tgt) if free(*tgt) else tgt[1], tgt[2]))
            else:
                for a in range(-14, 15, 2):
                    for c in range(-14, 15, 2):
                        for jt in stand.get((i + a, k + c), ()):
                            if 0 < jt - j <= 16 and all(free(i, j + h, k) for h in range(jt - j + 3)) and clear(i, jt + 1, k, i + a, k + c, 2): nx.append((i + a, jt, k + c))
        for s in nx:
            if s not in vis: vis.add(s); par[s] = (i, j, k); q.append(s)
    return vis
vis = reach(False); visw = reach(True)
def near(V, p, r=2, dy=2):
    c = cell(p); return any((c[0] + a, c[1] + b, c[2] + d) in V for a in range(-r, r + 1) for d in range(-r, r + 1) for b in range(-dy, dy + 1))
LV = S['level']
for i, Rm in enumerate(LV['rooms']):
    if not near(vis, Rm['cp']): err.append('чекпоинт недостижим: ' + Rm['name'])
    for p in Rm['sp']:
        c = cell(p)
        if not (near(vis, p, 2, 2) or near(visw, p, 2, 2)): err.append('появление недостижимо/в стене: %s %s' % (Rm['name'], p))
        if not any(abs(YA + jt * G - p[1]) <= .55 for jt in stand.get((c[0], c[2]), ())): err.append('нет опоры под появлением: %s %s' % (Rm['name'], p))
        if sol[c[0], c[1] + 1, c[2]]: err.append('появление в стене: %s %s' % (Rm['name'], p))
    d = S['doors'][Rm['exit']]; p = [d[0], d[1], d[2]]
    if not near(vis, p): err.append('выход недостижим: ' + Rm['name'])
    # проём двери свободен
    for dx in (-2, 0, 2):
        for dy in (.5, 1.5, 2.5, 3.5):
            for dz in (-1.2, 0, 1.2):
                if sol[cell([d[0] + dx, d[1] + dy, d[2] + dz])]: err.append('проём двери перекрыт: %s %s' % (Rm['name'], [dx, dy, dz]))
e = LV['exitTrig']
if not near(vis, [0, e[4], (e[2] + e[3]) / 2]): err.append('финиш недостижим')
for p in S['secrets']:
    if not near(visw, p): err.append('тайник недостижим: %s' % p)
# 3. безвыходность: из любого достижимого места можно попасть дальше — в зале 4 дно под сиропом, там плавают
pools = S['pools']
# 4. мерцание: совпадающие видимые грани одного направления
vb = [b for b in S['boxes'] + [d + [''] for d in S['deco']] if b[6]]
E = [(b[0] - b[3] / 2, b[0] + b[3] / 2, b[1], b[1] + b[4], b[2] - b[5] / 2, b[2] + b[5] / 2, b[6]) for b in vb]; zf = 0; zl = []
for a in range(len(E)):
    for c in range(a + 1, len(E)):
        A, C = E[a], E[c]
        for ax in range(3):
            o = [q for q in range(3) if q != ax]; ov = 1
            for q in o: ov *= max(0, min(A[q * 2 + 1], C[q * 2 + 1]) - max(A[q * 2], C[q * 2]))
            if ov < .05: continue
            for sd in (0, 1):
                if abs(A[ax * 2 + sd] - C[ax * 2 + sd]) < .004:
                    # грань видна, если точка перед ней свободна
                    pt = [0, 0, 0]; pt[ax] = A[ax * 2 + sd] + (.3 if sd else -.3)
                    for q in o: pt[q] = (max(A[q * 2], C[q * 2]) + min(A[q * 2 + 1], C[q * 2 + 1])) / 2
                    cc = cell((pt[0], pt[1], pt[2]))
                    if all(0 <= v < m for v, m in zip(cc, (NX, NY, NZ))) and seen[cc] and A[6] != C[6]: zf += 1; zl.append((A, C, 'xyz'[ax] + '-+'[sd], round(ov, 2)))
for z in zl[:12]: err.append('совпадающие грани %s %.2f м²: %s | %s' % (z[2], z[3], [round(v, 2) if not isinstance(v, str) else v for v in z[0]], [round(v, 2) if not isinstance(v, str) else v for v in z[1]]))
S['ports'] = [[s * 11.98, .9, z, -s * PI / 2] for s in (-1, 1) for z in (-4, 14, 22.5)] + [[s * 6, .9, 29.98, PI] for s in (-1, 1)] + [[round(math.sin(a) * 19.5, 3), 1.1, round(-48 + math.cos(a) * 19.5, 3), round(a + PI, 4)] for a in [PI / 8 + k * PI / 4 for k in range(8)]] + [[s * 23.98, 1.3, z, -s * PI / 2] for s in (-1, 1) for z in (-173, -192, -211)] + [[0, 1.3, -215.98, 0], [0, 1.3, -168.02, PI]]      # подсветка в стенках бассейнов
print('коробок', len(S['boxes']), 'деко', len(S['deco']), 'предметов', len(S['props']), 'ламп', len(S['lights']), '| достижимо клеток', len(vis), '/ с отскоками', len(visw), '| мерцаний', zf)
for e_ in err: print('!!', e_)
json.dump(S, open(os.path.join(HERE, 'l2_map.json'), 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
print('l2_map.json', os.path.getsize(os.path.join(HERE, 'l2_map.json')) // 1024, 'КБ', 'ОШИБОК: %d' % len(err))
if '--plan' in sys.argv:
    from PIL import Image, ImageDraw
    out = sys.argv[sys.argv.index('--plan') + 1]; os.makedirs(out, exist_ok=True); K = 10; W, Hh = int((XB - XA) * K), int((ZB - ZA) * K); im = Image.new('RGB', (W, Hh), (16, 12, 14)); d = ImageDraw.Draw(im); X_ = lambda x: (x - XA) * K; Z_ = lambda z: (ZB - z) * K
    COL = dict(stl=(150, 144, 140), cop=(140, 62, 44), tile=(120, 104, 80), grt=(96, 112, 120), brk=(84, 52, 44), stp=(176, 168, 160), crt=(190, 120, 40), pit=(40, 26, 20))
    for b in sorted([b for b in S['boxes'] if not (len(b) > 7 and b[7] == 'c')], key=lambda b: b[1] + b[4]):
        c = COL.get(b[6], (70, 60, 62)); t = max(.35, min(1.25, .55 + (b[1] + b[4]) * .05)) if b[4] < 19 else .35; d.rectangle((X_(b[0] - b[3] / 2), Z_(b[2] + b[5] / 2), X_(b[0] + b[3] / 2), Z_(b[2] - b[5] / 2)), fill=tuple(min(255, int(v * t)) for v in c), outline=(30, 24, 24))
    for (i, k), js in stand.items():
        if any((i, j, k) in vis for j in js): d.point((i * G * K + 2, (Hh - k * G * K) - 3), fill=(80, 255, 140))
    for p in S['pads']: d.ellipse((X_(p[0]) - 9, Z_(p[2]) - 9, X_(p[0]) + 9, Z_(p[2]) + 9), outline=(60, 240, 255), width=4)
    for p in S['vents']: d.ellipse((X_(p[0]) - 12, Z_(p[2]) - 12, X_(p[0]) + 12, Z_(p[2]) + 12), outline=(255, 255, 255), width=4)
    for p in S['valves']: d.rectangle((X_(p[0]) - 6, Z_(p[2]) - 6, X_(p[0]) + 6, Z_(p[2]) + 6), fill=(255, 40, 40))
    for p in S['rafts']: d.rectangle((X_(p[0] - p[2] / 2), Z_(p[1] + p[3] / 2), X_(p[0] + p[2] / 2), Z_(p[1] - p[3] / 2)), outline=(120, 240, 255), width=4)
    for Rm in LV['rooms']:
        for p in Rm['sp']: d.ellipse((X_(p[0]) - 5, Z_(p[2]) - 5, X_(p[0]) + 5, Z_(p[2]) + 5), fill=(255, 90, 90))
    for p in S['secrets']: d.ellipse((X_(p[0]) - 8, Z_(p[2]) - 8, X_(p[0]) + 8, Z_(p[2]) + 8), fill=(255, 220, 60))
    d.ellipse((X_(0) - TR * K, Z_(TC) - TR * K, X_(0) + TR * K, Z_(TC) + TR * K), outline=(200, 120, 60), width=4)
    h = Hh // 3 + 1; sh = Image.new('RGB', (W * 3 + 40, h), (0, 0, 0))
    for i in range(3): sh.paste(im.crop((0, i * h, W, min(Hh, (i + 1) * h))), (i * (W + 20), 0))
    sh.save(os.path.join(out, 'l2_plan.png'))
