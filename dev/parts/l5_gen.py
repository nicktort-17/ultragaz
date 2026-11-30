# Карта уровня 5 «Чёрный понедельник» (биржа): данные → проверки → dev/parts/l5_map.json (его читает exch_world.js через patch_exch.py).
#   python dev/parts/l5_gen.py [--plan папка]
# Игрок идёт от храма (z 64, y 36) вниз в лифт и дальше в −z: вестибюль → зал → аквариум → яма → шлюз → хранилище → цепь.
# Столбы, гонги, стекло храма, печать и двери собирает exch_world.js; их места здесь и там одни и те же (cols, gongs).
# Ритм: храм (учёба удара) → вестибюль (учёба столба) → зал (бой, ярусы, слитки) → аквариум (покой, учёба гонга) → яма (бой над бездной) → шлюз (покой) → хранилище (босс) → цепь (побег).
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lvl_check import Check
PI = math.pi; S = dict(boxes=[], deco=[], props=[], signs=[], lights=[], secrets=[], planes=[], cols=[], gongs=[], tubes=[], belts=[], ingots=[], screens=[], leds=[], pads=[], marks=[])
r3 = lambda v: round(float(v), 3)
def B(x0, x1, y0, y1, z0, z1, m='', s=4): S['boxes'].append([r3((x0 + x1) / 2), r3(y0), r3((z0 + z1) / 2), r3(x1 - x0), r3(y1 - y0), r3(z1 - z0), m, 8 if m == 'mar' else s])
def D(x0, x1, y0, y1, z0, z1, m, s=4): S['deco'].append([r3((x0 + x1) / 2), r3(y0), r3((z0 + z1) / 2), r3(x1 - x0), r3(y1 - y0), r3(z1 - z0), m, 8 if m == 'mar' else s])
def P(n, x, y, z, ry=0, s=1): S['props'].append([n, r3(x), r3(y), r3(z), r3(ry), s])
def L(x, y, z, c, i, d): S['lights'].append([r3(x), r3(y), r3(z), c, i, d])
def sign(t, x, y, z, ry, w, h, fg='#ffcf6a', bg='#0b0b10'): S['signs'].append([t, r3(x), r3(y), r3(z), r3(ry), w, h, fg, bg])
def plane(t, x, y, z, w, h, ry, u=1, v=1): S['planes'].append([t, r3(x), r3(y), r3(z), r3(w), r3(h), r3(ry), r3(u), r3(v)])
def scr(x, y, z, ry, w, h, k): S['screens'].append([r3(x), r3(y), r3(z), r3(ry), w, h, k])
def led(x, y, z, ry, w, h, t, sp=.03): S['leds'].append([r3(x), r3(y), r3(z), r3(ry), w, h, t, sp])
def tube(mouth, pts, v): S['tubes'].append(dict(m=[r3(q) for q in mouth], p=[[r3(q) for q in p] for p in pts], v=v)); P('tmouth', *mouth)
def belt(x, z, w, d, vx, vz, y): S['belts'].append([x, z, w, d, vx, vz, y])
def ingot(x, y, z, top): S['ingots'].append([x, y, z, top]); P('winch', x, top, z)
def gong(x, y, z, ry, room, lesson=0): S['gongs'].append([x, y, z, r3(ry), room, lesson])
def solidp(n, x, y, z, w, h, d, ry=0, s=1): B(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2); P(n, x, y, z, ry, s)
X = lambda s, a, b: (a, b) if s > 0 else (-b, -a)
F, G = 6, -30; AM, GR, RD, GD, BL = 0xffc080, 0x2bff84, 0xff2a3a, 0xffdcb0, 0x58b8ff


def col(room, x, z, w, d, tier=2, gx=0, gz=0, nx=1, mn=None): S['cols'].append([room, x, z, w, d, tier, gx, gz, nx, mn])
def slab(x0, x1, z0, z1, y, h, m='flo'):
    """пол: верх с рисунком, ниже — мрамор"""
    if h <= 1.2: B(x0, x1, y - h, y, z0, z1, m, 4); return
    B(x0, x1, y - .5, y, z0, z1, m, 4); B(x0, x1, y - h, y - .5, z0, z1, 'mar', 4)
def trim(x0, x1, z0, z1, y, t=.18): [D(*q, 'gold', 1) for q in ((x0 - t / 2, x1 + t / 2, y - .34, y + .04, z0 - t / 2, z0 + t / 2), (x0 - t / 2, x1 + t / 2, y - .34, y + .04, z1 - t / 2, z1 + t / 2), (x0 - t / 2, x0 + t / 2, y - .34, y + .04, z0 + t / 2, z1 - t / 2), (x1 - t / 2, x1 + t / 2, y - .34, y + .04, z0 + t / 2, z1 - t / 2))]
def wall(ax, k, a, b, y0, y1, m='mar', ops=(), t=1.0, s=4):
    put = lambda p, q, u, v: (q - p > .02 and v - u > .02) and (B(p, q, u, v, k - t / 2, k + t / 2, m, s) if ax == 'x' else B(k - t / 2, k + t / 2, u, v, p, q, m, s)); c = a
    for o, w, y, h in sorted(ops): put(c, o - w / 2, y0, y1); put(o - w / 2, o + w / 2, y0, y); put(o - w / 2, o + w / 2, y + h, y1); c = o + w / 2
    put(c, b, y0, y1)
def bands(ax, k, n, a, b, ops=(), lv=((F, F + 1.1, 'mal', .10), (F + 1.1, F + 1.25, 'gold', .14), (F + 1.25, F + 9.2, 'pan', .05), (F + 9.2, F + 9.7, 'gold', .16))):
    """полосы вдоль стены: цоколь из малахита, золотые тяги; n — в какую сторону смотрит стена"""
    seg = []; c = a
    for o, w in sorted(ops): seg.append((c, o - w / 2)); c = o + w / 2
    seg.append((c, b))
    for p, q in seg:
        for y0, y1, m, t in lv:
            if q - p > .1: (D(p, q, y0, y1, *((k, k + t) if n > 0 else (k - t, k)), m, 8 if m == 'pan' else 4) if ax == 'x' else D(*((k, k + t) if n > 0 else (k - t, k)), y0, y1, p, q, m, 8 if m == 'pan' else 4))
def rail(ax, at, a0, a1, y):
    n = max(1, round(abs(a1 - a0) / 2)); st = (a1 - a0) / n
    for i in range(n): u = a0 + st * (i + .5); P('rail', *((u, y, at, 0) if ax == 'x' else (at, y, u, PI / 2)), s=[r3(abs(st) / 2), 1, 1])
    lo, hi = sorted((a0, a1)); B(*((lo, hi, y, y + 1.0, at - .06, at + .06) if ax == 'x' else (at - .06, at + .06, y, y + 1.0, lo, hi)))
def steps(x0, x1, za, zb, y0, y1, n, m='mar'):
    """лестница вдоль z: от za (низ) к zb (верх)"""
    for k in range(n): u0, u1 = za + (zb - za) * k / n, za + (zb - za) * (k + 1) / n; B(x0, x1, y0, y0 + (y1 - y0) * (k + 1) / n, min(u0, u1), max(u0, u1), m, 4); D(x0 + .05, x1 - .05, y0 + (y1 - y0) * (k + 1) / n - .02, y0 + (y1 - y0) * (k + 1) / n + .03, *sorted((u0 - math.copysign(.04, zb - za), u0 + math.copysign(.12, zb - za))), 'gold', 1)
def pil(x, z, y, ry, s=1): P('dpil', x, y, z, ry, s)

# ================= ХРАМ РОСТА: x ±13, z 34…68, пол y 36 =================
T, TZ = F + 30, 50; H = T + 15
slab(-13, 13, 34, TZ - 3.5, T, 2); slab(-13, 13, TZ + 3.5, 68, T, 2); slab(-13, -3.5, TZ - 3.5, TZ + 3.5, T, 2); slab(3.5, 13, TZ - 3.5, TZ + 3.5, T, 2); trim(-3.5, 3.5, TZ - 3.5, TZ + 3.5, T)
wall('x', 33.5, -14, 14, T - 2, H, 'mar', s=4); wall('x', 68.5, -14, 14, T - 2, H, 'mar', s=4); wall('z', -13.5, 34, 68, T - 2, H, 'mar', s=4); wall('z', 13.5, 34, 68, T - 2, H, 'mar', s=4); B(-14, 14, H, H + 1, 33, 69, 'cei', 4)
for z in (TZ - 3.8, TZ + 3.8): wall('x', z, -4.1, 4.1, F + 13, T - 2, 'pan', (), .6)
for x in (-3.8, 3.8): wall('z', x, TZ - 3.5, TZ + 3.5, F + 13, T - 2, 'pan', (), .6)
for y in range(F + 15, T - 3, 4):
    for s in (-1, 1): D(*X(s, 3.43, 3.49), y, y + .14, TZ - 3.5, TZ + 3.5, 'neonG', 1); D(-3.5, 3.5, y, y + .14, *((TZ + 3.43, TZ + 3.49) if s > 0 else (TZ - 3.49, TZ - 3.43)), 'neonG', 1)
D(-2.6, 2.6, T - .02, T + .03, TZ + 3.9, 67.6, 'carp', 4); D(-2.6, 2.6, T - .02, T + .03, 41.4, TZ - 3.9, 'carp', 4)
for s in (-1, 1):
    for z in (38, 45, 55, 62): solidp('dcol', s * 10, T, z, 1.5, H - T, 1.5, 0, [1.3, r3((H - T) / 4), 1.3])
    for z in (41.5, 50, 58.5): plane('exwin', s * 12.96, T + 6.2, z, 4.2, 8.4, -s * PI / 2); P('winfr', s * 12.92, T + 2, z, -s * PI / 2); L(s * 11, T + 6, z, (GR, GD, RD)[int((z - 41.5) // 8.5)] if s > 0 else (RD, GD, GR)[int((z - 41.5) // 8.5)], .5, 12)
    B(*X(s, 5.1, 7.7), T, T + 1.1, TZ - 3, TZ + 3, 'mal', 4); D(*X(s, 5.0, 7.8), T + 1.1, T + 1.2, TZ - 3.1, TZ + 3.1, 'gold', 2); B(*X(s, 7.1, 8.7), T, T + 2.2, TZ - 2.2, TZ + 2.2, 'mal', 4); D(*X(s, 7.0, 8.8), T + 2.2, T + 2.3, TZ - 2.3, TZ + 2.3, 'gold', 2)
    for z in (56.6, 59.4, 62.2): solidp('pew', s * 5.4, T, z, 4.2, .9, .9, PI)
    P('candel', s * 4.6, T, 40.4); L(s * 4.6, T + 2.6, 40.4, AM, .45, 9); P('candel', s * 11.6, T, 66); L(s * 11.6, T + 2.6, 66, AM, .4, 8); led(s * 12.9, T + 12.2, 51, -s * PI / 2, 30, .9, 'ЗАВЕЩАНИЕ ПЕПСШТЕЙНА|ВЕРУЙ В РОСТ|▼ ВСЁ, ЧТО ПАДАЕТ, БЫЛО НАВЕРХУ|НЕ БЕЙ В СТЕКЛО', r3(.03 * s)); P('banner' + ('g' if s > 0 else 'r'), s * 7.4, T + 10.4, 34.15, 0, 1.3)
B(-6.5, 6.5, T, T + .5, 34, 40, 'mal', 4); B(-5, 5, T, T + 1.0, 34, 38.8, 'mal', 4); trim(-6.5, 6.5, 34.1, 40, T + .5); B(-1.6, 1.6, T + 1, T + 7, 35.4, 38); P('idol', 0, T + 1, 36.6)
for z in (38, 45, 55, 62): P('rib', 0, H, z, 0)
P('chand', 0, H - 1.2, TZ + 8.5); P('chand', 0, H - 1.2, TZ - 8.5); L(0, T + 10, 58.5, GD, .8, 26); L(0, T + 10, 41.5, GD, .8, 26); L(0, T - 8, TZ, GR, 1, 24); sign('ХРАМ РОСТА', 0, T + 12.2, 34.06, 0, 11, 1.8); sign('ПРЫГНИ И НАЖМИ C: РЫВОК ВНИЗ ЛОМАЕТ СТЕКЛО', 0, T + 9.4, 34.22, 0, 9, .8, '#2bff84', '#06080a'); D(-4.6, 4.6, T + 8.95, T + 9.85, 34.02, 34.16, 'blk', 2)

# ================= ЛИФТ И ВЕСТИБЮЛЬ: x ±5,5, z 34…54 =================
slab(-5.5, 5.5, 42, 54, F, 2); B(-5.5, 5.5, F - 36.4, F + 3.6, 35, 36, 'mar', 4); wall('z', -6, 35, 54, G, F + 12); wall('z', 6, 35, 54, G, F + 12); wall('x', 54.5, -6.5, 6.5, F - 2, F + 12); B(-6.5, 6.5, F + 12, F + 13, 35, 46.5, 'cei', 4); B(-6.5, 6.5, F + 12, F + 13, 53.5, 55, 'cei', 4); B(-6.5, -3.5, F + 12, F + 13, 46.5, 53.5, 'cei', 4); B(3.5, 6.5, F + 12, F + 13, 46.5, 53.5, 'cei', 4); wall('x', 42.2, -5.5, 5.5, G, F - 2, 'mar', (), .4, 4)
col(-1, -2.75, 39, 5.5, 6); col(-1, 2.75, 39, 5.5, 6)
for s in (-1, 1): bands('z', s * 5.5, -s, 42.2, 54, (), ((F, F + 1.1, 'mal', .08), (F + 1.1, F + 1.22, 'gold', .12), (F + 9.6, F + 10, 'gold', .12))); scr(s * 5.36, F + 5.2, 39, -s * PI / 2, 3.6, 2.2, 4 if s > 0 else 1); P('board', s * 5.46, F + 5.2, 39, -s * PI / 2, [.31, .31, .6]); led(s * 5.36, F + 8.4, 45, -s * PI / 2, 16, .8, 'ПОКУПАЙ НА ПАДЕНИИ|ГАЗ −38%|ПЕП −100%|АНГИДРИД +400%|ДОЛГ +9%'); [P('sconce', s * 5.42, F + 5.6, z, -s * PI / 2) or L(s * 4.8, F + 6, z, AM, .3, 8) for z in (44.4, 52.6)]
sign('УДАР В ПОЛ (C в прыжке)', 0, F + 6.6, 36.04, 0, 7, .8, '#2bff84', '#06080a'); sign('СТОЛБ ▼   СОСЕД ▲', 0, F + 5.7, 36.04, 0, 7, .7, '#ffb52a', '#06080a'); D(-3.7, 3.7, F + 5.25, F + 7.1, 35.9, 36.0, 'blk', 2); P('cage', 0, F, TZ); S['lights'] += [[0, F + 5, 48, AM, .6, 20], [0, F + 8, 38, GR, .5, 16], [0, -4, 39, RD, .6, 18]]

# ================= 5-1 ОПЕРАЦИОННЫЙ ЗАЛ: x ±22, z −14…34 =================
HX, Z0, Z1, H = 22, -14, 34, F + 22; M1 = F + 3.6; M2 = F + 9
slab(-HX, HX, 22, Z1, F, 36); slab(-HX, HX, Z0, -2, F, 36); slab(-HX, -12, -2, 22, F, 36); slab(12, HX, -2, 22, F, 36); trim(-12, 12, -2, 22, F)
for gz in range(3):
    for gx in range(3): col(0, -8 + gx * 8, 2 + gz * 8, 8, 8, 2, gx, gz, 3)
wall('x', Z1 + .5, -HX - 1, HX + 1, G, H, ops=((0, 6, M1, 4.4),)); wall('x', Z0 - .5, -HX - 1, HX + 1, G, H, ops=((0, 6, F, 5),)); wall('z', -HX - .5, Z0, Z1, G, H); wall('z', HX + .5, Z0, Z1, G, H); B(-HX - 1, HX + 1, H, H + 1, Z0 - 1, Z1 + 1, 'cei', 4)
bands('x', Z0, 1, -HX, HX, ((0, 8),)); bands('x', Z1, -1, -HX, HX, (), ((F, F + 1.1, 'mal', .1), (F + 1.1, F + 1.25, 'gold', .14), (F + 9.2, F + 9.7, 'gold', .16)))
for s in (-1, 1): bands('z', s * HX, -s, Z0, Z1)
# галерея буквой П: вход, бока, лестницы вниз
B(-HX, HX, M1 - .6, M1, 29, Z1, 'mar', 4); D(-HX + .2, HX - .2, M1 - .02, M1 + .03, 29.3, Z1 - .2, 'carp', 4); D(-16, 16, M1 - .7, M1 + .04, 28.9, 29.0, 'gold', 2)
for s in (-1, 1):
    B(*X(s, 16, HX), M1 - .6, M1, -4, 29, 'mar', 4); D(*X(s, 16.3, HX - .2), M1 - .02, M1 + .03, -3.9, 29.3, 'carp', 4); D(*X(s, 15.9, 16), M1 - .7, M1 + .04, -4, 29, 'gold', 2); steps(*X(s, 17, 21), -10.4, -4, F, M1, 8)
    for z in (-3.2, 4, 11, 18, 25): B(s * 16.5 - .4, s * 16.5 + .4, F, M1 - .6, z - .4, z + .4); P('dcol', s * 16.5, F, z, 0, [.85, .75, .85])
    rail('z', s * 16.1, -4, 3, M1); rail('z', s * 16.1, 8, 13, M1); rail('z', s * 16.1, 18, 29, M1); rail('x', 29.1, s * 4, s * 15.9, M1); rail('z', s * 21.9, -3.9, 0, M1) if 0 else None
    B(s * 8 - .4, s * 8 + .4, F, M1 - .6, 29.0, 29.8); P('dcol', s * 8, F, 29.4, 0, [.85, .75, .85])
    # ложа на высоте 9 м: сюда возит пневмотруба
    B(*X(s, 18.4, HX), M2 - .6, M2, 3, 18, 'mar', 4); D(*X(s, 18.7, HX - .2), M2 - .02, M2 + .03, 3.2, 17.8, 'carp', 4); D(*X(s, 18.3, 18.4), M2 - .7, M2 + .04, 3, 18, 'gold', 2); rail('z', s * 18.5, 3.1, 8, M2); rail('z', s * 18.5, 13, 17.9, M2); rail('x', 3.1, s * 18.5, s * 21.9, M2); P('bench', s * 21.2, M2, 14.6, -s * PI / 2); [P('corb', s * 21.9, M2 - .6, z, -s * PI / 2) for z in (4.5, 10.5, 16.5)]
    tube((s * 13.6, F, 25.6), [(s * 13.6, F + 4, 25.6), (s * 13.6, F + 9, 25.6), (s * 14.2, F + 14, 25), (s * 17.4, F + 15.6, 21.5), (s * 20, F + 14.2, 17.4), (s * 20.3, F + 12.4, 14.8)], [0, -3, -8]); belt(s * 14, 10, 2.0, 23, 0, 7 if s > 0 else -7, F)
    for z in (-8, 10, 26): pil(s * 21.98, z, F, -s * PI / 2)
    pil(s * 21.98, -8, F + 10, -s * PI / 2); pil(s * 21.98, 26, F + 10, -s * PI / 2)
    P('board', s * 21.96, F + 15.4, 2.6, -s * PI / 2); P('board', s * 21.96, F + 15.4, 18.4, -s * PI / 2); scr(s * 21.78, F + 15.4, 2.6, -s * PI / 2, 12, 7.2, 0 if s > 0 else 3); scr(s * 21.78, F + 15.4, 18.4, -s * PI / 2, 12, 7.2, 5 if s > 0 else 2); led(s * 21.8, F + 20.4, 9.5, -s * PI / 2, 40, 1.2, 'ГАЗ −38%|ПЕП −100%|СИРОП +4%|АНГИДРИД +400%|КОЛА −99%|ПИВО −66%|ПОКУПАЙ НА ПАДЕНИИ', r3(.02 * s))
    for z in (2.4, 7.4, 14.6, 21.6): solidp('desk', s * 19.4, F, z, 1.4, 1.05, 3.4, -s * PI / 2); L(s * 18.6, F + 2, z, GR, .18, 6)
    for z in (4.9, 12.2, 18.8, 26.6): P('counter', s * 21.5, F, z, -s * PI / 2); B(*X(s, 21.0, 22), F, F + 2.4, z - 1.5, z + 1.5)
    P('torch', s * 12.4, F, -7.6); B(s * 12.4 - .2, s * 12.4 + .2, F, F + 2.2, -7.8, -7.4); L(s * 12.4, F + 2.8, -7.6, AM, .5, 12); P('ropep', s * 4.4, F, -9, PI / 2); P('ropep', s * 4.4, F, -11, PI / 2); P('ropep', s * 4.4, M1, 30.4, PI / 2); [P('sconce', s * 21.9, F + 6.4, z, -s * PI / 2) or L(s * 21, F + 6.8, z, AM, .32, 9) for z in (-2, 4.5, 15.5, 22)]
    gong(s * 11, F + 2.6, Z0 + 1.6, 0, 0); B(s * 11 - 2.7, s * 11 + 2.7, F, F + .35, Z0 + .6, Z0 + 2.6, 'gold', 2); sign('ГОНГ: СТРЕЛЯЙ', s * 11, F + 6.1, Z0 + 1.6, 0, 5.6, 1.1, '#ffcf6a', '#120d06'); L(s * 11, F + 4, Z0 + 4.6, 0xffb52a, 1.2, 16); P('board', s * 12.6, F + 13.6, Z0 + .04, 0, [.92, .9, 1]); scr(s * 12.6, F + 13.6, Z0 + .2, 0, 11, 6.5, 1 if s > 0 else 4); P('banner' + ('g' if s > 0 else 'r'), s * 5.2, F + 13, Z0 + .12, 0); solidp('gold1', s * 8.6, F, 25.8, 1.6, 1.1, 1.6, s * .3); solidp('tickerm', s * 5.4, F, 27.4, .9, 1.5, .9, s * .4)
sign('АКВАРИУМ', 0, F + 5.95, Z0 + .68, 0, 5.4, .9); P('clock', 0, F + 13.6, Z0 + .1); led(0, F + 10.4, Z0 + .22, 0, 8, 1.0, '▼ КРАХ РЫНКА|ВСЕ ПРОДАЮТ|ПОКУПАЙ НА ПАДЕНИИ|▼ МАРЖИН-КОЛЛ', .035); P('doorx', 0, F, Z0 + .02, 0); P('doorx', 0, M1, Z1 - .02, PI, [1, .88, 1]); P('sunb', 0, F + 17.4, Z1 - .06, PI, 1.2); P('gchand', 0, H - .2, 10); P('rostrum', 0, F, 26.6, PI); B(-1.4, 1.4, F, F + 1.3, 25.6, 27.4); [P('arch', 0, H, z, 0) for z in (-2, 10, 22)]
for x in (-8, 8):
    for z in (2, 18): ingot(x, F + 9.4, z, H)
S['lights'] += [[0, F + 13, 10, 0xffdcb0, 1.0, 46], [-15, F + 6, 24, AM, .55, 22], [15, F + 6, 24, AM, .55, 22], [0, F + 9, -9, GR, .55, 26], [0, -4, 10, RD, .9, 30], [-20, M2 + 3, 10, GD, .4, 12], [20, M2 + 3, 10, GD, .4, 12]]; S['secrets'].append([-20.4, M2, 5.2])

# ================= АКВАРИУМ: x ±4, z −32…−15 =================
slab(-4, 4, -19, -15, F, 10); slab(-4, 4, -31, -29, F, 10)
for s in (-1, 1): B(*X(s, 4, 5), F - 10, F - 1, -29, -19, 'mar', 4); B(*X(s, 4, 5), F - 1, F + 8, -31, -15); plane('GLASS', s * 4.02, F + 3.4, -23.5, 17, 6.8, -s * PI / 2); D(*X(s, 4.0, 4.5), F - .1, F + .35, -31, -15, 'gold', 2)
trim(-4, 4, -29, -19, F); B(-5, 5, F + 7.2, F + 7.6, -31, -15, 'cei', 4); col(-2, 0, -21.5, 8, 5, 4); col(-2, 0, -26.5, 8, 5, 0); B(-4, 4, F + 3.6, F + 7.2, -19.25, -18.95); plane('GLASS', 0, F + 5.4, -19.1, 8, 3.6, 0); gong(0, F + 4.9, -30.4, 0, -2, 1); gong(-3.5, F + 4.6, -21.5, PI / 2, -2, 1); sign('СТРЕЛЯЙ В ГОНГ: ВЕРХ ⇄ НИЗ', 0, F + 6.5, -18.9, 0, 7.4, .7, '#ffb52a', '#06080a')
for z in (-15.4, -19.4, -23.5, -27.4, -31.6): P('aqrib', 0, F, z)
led(0, F + 6.2, -31.3, 0, 7, .6, 'АКТИВ «АНГИДРИД» +400%|ПРИЗНАКИ СОЗНАНИЯ|НЕ ОТКРЫВАТЬ', .05); S['lights'] += [[0, F + 4, -24, 0xffb52a, .5, 14], [-14, F + 2, -20, BL, .9, 22], [14, F + 2, -28, BL, .9, 22], [-30, F + 4, -24, GR, 1.2, 40], [0, F + 5.5, -23.5, 0x7fe0c0, .5, 18], [0, -6, -24, BL, .6, 20]]
for i in range(30):
    s = 1 if i % 2 else -1; a = i * 2.4; x = s * (12 + (i * 37) % 26); z = -23.5 + math.sin(a) * 6.6; P('srock%d' % (i % 2), x, -14 + (i * 7) % 6, z, a, [1.6 + (i * 13 % 5) * .3, 2.2 + (i * 7 % 4) * .5, 1.6 + (i * 11 % 5) * .25])
for x, z, h in ((-8, -19, 10), (-9.5, -27, 12), (-13, -23, 13), (8.5, -18, 11), (10, -25, 13), (13, -29, 12), (-17, -29, 14), (17, -20, 13), (-7.4, -30, 9), (7.2, -30.4, 10)): P('kelp', x, F - h, z, x, [1.2, h / 8 * 1.2, 1.2])
for x, y, z in ((-9, F + 4, -21), (-13, F + 1, -27), (9, F + 2.5, -26), (14, F + 5, -20), (7.6, F - 1, -19.4), (-7.8, F + 6, -28.6)): P('jellyf', x, y, z, x)
P('subw', 24, -9, -24, .7); P('anchor', -11, -5, -20, .5)

# ================= 5-2 ТОРГОВАЯ ЯМА: x ±26, z −92…−32 =================
PX, Z0, Z1, H = 26, -92, -32, F + 28; U1, U2 = F + 3.6, F + 9.6
slab(-PX, PX, -44, Z1, F, 36); slab(-PX, PX, Z0, -80, F, 36); trim(-PX, PX, -44, -32.3, F); trim(-PX, PX, -91.7, -80, F)
for gz in range(3):
    for gx in range(4): col(1, -12 + gx * 8, -50 - gz * 12, 8, 12, 2, gx, gz, 4)
wall('x', Z1 + .5, -PX - 1, PX + 1, G, H, ops=((0, 8, F, 7),)); wall('x', Z0 - .5, -PX - 1, PX + 1, G, H, ops=((0, 6, F, 5),)); wall('z', -PX - .5, Z0, Z1, G, H); wall('z', PX + .5, Z0, Z1, G, H); B(-PX - 1, PX + 1, H, H + 1, Z0 - 1, Z1 + 1, 'cei', 4); bands('x', Z0, 1, -PX, PX, ((0, 8),)); bands('x', Z1, -1, -PX, PX, ((0, 9),)); [bands('z', s * PX, -s, Z0, Z1) for s in (-1, 1)]
for s in (-1, 1):
    B(*X(s, 19, PX), U1 - .8, U1, -80, -44, 'mar', 4); D(*X(s, 19.3, PX - .2), U1 - .02, U1 + .03, -79.9, -44.1, 'carp', 4); D(*X(s, 18.9, 19), U1 - .9, U1 + .04, -80, -44, 'gold', 2); steps(*X(s, 20, 25), -36.8, -44, F, U1, 8); steps(*X(s, 20, 25), -87.2, -80, F, U1, 8)
    for z in (-48, -62, -76): B(s * 22.5 - .7, s * 22.5 + .7, G, U1 - .8, z - .7, z + .7, 'mar', 4); D(s * 22.5 - .85, s * 22.5 + .85, U1 - 1.6, U1 - .8, z - .85, z + .85, 'gold', 2)
    rail('z', s * 19.1, -44, -56, U1); rail('z', s * 19.1, -68, -80, U1); rail('z', s * 19.1, -59.5, -64.5, U1)
    B(*X(s, 22.4, PX), U2 - .6, U2, -70, -54, 'mar', 4); D(*X(s, 22.7, PX - .2), U2 - .02, U2 + .03, -69.8, -54.2, 'carp', 4); D(*X(s, 22.3, 22.4), U2 - .7, U2 + .04, -70, -54, 'gold', 2); rail('z', s * 22.5, -54.1, -59, U2); rail('z', s * 22.5, -65, -69.9, U2); [P('corb', s * 25.9, U2 - .6, z, -s * PI / 2) for z in (-56, -62, -68)]
    gong(s * 25, F + 6.6, -62, -s * PI / 2, 1)
    for z in (-38, -50, -74, -86): pil(s * 25.98, z, F, -s * PI / 2) ; pil(s * 25.98, z, F + 10, -s * PI / 2)
    P('board', s * 25.96, F + 16.6, -46, -s * PI / 2); P('board', s * 25.96, F + 16.6, -78, -s * PI / 2); scr(s * 25.78, F + 16.6, -46, -s * PI / 2, 12, 7.2, 1 if s > 0 else 3); scr(s * 25.78, F + 16.6, -78, -s * PI / 2, 12, 7.2, 5 if s > 0 else 1); led(s * 25.8, F + 22.4, -62, -s * PI / 2, 52, 1.4, 'МАРЖИН-КОЛЛ|ГАЗ −61%|▼ ПРОДАВАЙ|СИРОП −44%|ПЕП −100%|АНГИДРИД +900%|▼ КРАХ', r3(.02 * s)); P('banner' + ('g' if s > 0 else 'r'), s * 25.88, F + 18.4, -62, -s * PI / 2, 1.4)
    solidp('desk', s * 12, F, -34.6, 3.4, 1.05, 1.4, 0); solidp('desk', s * 9, F, -89.6, 3.4, 1.05, 1.4, PI); B(s * 16 - 1.2, s * 16 + 1.2, F, F + 1.2, -91.2, -88.8, 'mal', 4); B(s * 18 - 1.2, s * 18 + 1.2, F, F + 1.2, -35.2, -32.8, 'mal', 4); D(s * 16 - 1.3, s * 16 + 1.3, F + 1.2, F + 1.3, -91.3, -88.7, 'gold', 2); D(s * 18 - 1.3, s * 18 + 1.3, F + 1.2, F + 1.3, -35.3, -32.7, 'gold', 2); [P('sconce', s * 25.9, U1 + 3.2, z, -s * PI / 2) or L(s * 25, U1 + 3.6, z, AM, .32, 9) for z in (-46.5, -55, -69, -77.5)]; [P('torch', s * 5.6, F, z) or B(s * 5.6 - .2, s * 5.6 + .2, F, F + 2.2, z - .2, z + .2) or L(s * 5.6, F + 2.8, z, AM, .5, 12) for z in (-33.6, -90.4)]; P('tickerm', s * 24.6, U2, -67.6, -s * PI / 2); P('bench', s * 25.3, U2, -57, -s * PI / 2); solidp('gold0', s * 23.8, F, -90, 2.6, 1.5, 2.6, s * .2); P('cart', s * 8.4, F, -42.2, s * .6)
tube((-16.6, F, -41.4), [(-16.6, F + 4, -41.4), (-16.6, F + 9, -41.4), (-17, F + 15, -42.5), (-20, F + 18, -46.5), (-23.8, F + 16, -51.5), (-24.2, F + 13.6, -55.4)], [0, -3, -8]); tube((16.6, F, -82.6), [(16.6, F + 4, -82.6), (16.6, F + 9, -82.6), (17, F + 15, -81.5), (20, F + 18, -77.5), (23.8, F + 16, -72.5), (24.2, F + 13.6, -68.6)], [0, -3, 8])
belt(0, -37.4, 28, 2.0, 7, 0, F); belt(0, -86.6, 28, 2.0, -7, 0, F); P('cube', 0, F + 15.5, -62); [scr(math.sin(a) * 4.75, F + 18.1, -62 + math.cos(a) * 4.75, a, 3.5, 2.8, k) for k, a in enumerate([q * PI / 4 for q in range(8)])]; [P('arch', 0, H, z, 0, [1.18, 1.2, 1]) for z in (-40, -62, -84)]
for x in (-12, 12):
    for z in (-50, -74): ingot(x, F + 9.4, z, H)
sign('ХРАНИЛИЩЕ', 0, F + 5.95, Z0 + .68, 0, 5.4, .9); P('doorx', 0, F, Z0 + .02, 0); P('sunb', 0, F + 17, Z0 + .06, 0, 1.5); P('sunb', 0, F + 17, Z1 - .06, PI, 1.5); sign('ТОРГОВАЯ ЯМА', 0, F + 10.8, Z0 + .3, 0, 14, 2.2); D(-7.4, 7.4, F + 9.6, F + 12, Z0, Z0 + .24, 'blk', 2)
S['lights'] += [[0, F + 14, -62, 0xffdcb0, .9, 56], [0, -2, -62, RD, 1.2, 44], [-18, F + 7, -38, AM, .55, 24], [18, F + 7, -38, AM, .55, 24], [-16, F + 7, -86, GR, .6, 26], [16, F + 7, -86, RD, .6, 26], [-24, U2 + 3, -62, GD, .4, 12], [24, U2 + 3, -62, GD, .4, 12]]; S['secrets'].append([24.4, U2, -56.4])

# ================= ШЛЮЗ ХРАНИЛИЩА: x ±5, z −112…−93 =================
slab(-5, 5, -111, -93, F, 2); wall('z', -5.5, -111, -93, F - 2, F + 9, 'safe', (), 1, 4); wall('z', 5.5, -111, -93, F - 2, F + 9, 'safe', (), 1, 4); B(-6, 6, F + 9, F + 9.5, -111, -93, 'cei', 4); D(-1.8, 1.8, F - .02, F + .03, -110.8, -93.2, 'carp', 4)
for z in (-96, -101, -106): P('lockrib', 0, F, z)
P('vring', 0, F, -111.4); P('vdoor', -10.6, F, -112.02, PI)
for s in (-1, 1): scr(s * 4.94, F + 4.4, -98.5, -s * PI / 2, 4, 2.5, 4); led(s * 4.93, F + 6.8, -102, -s * PI / 2, 14, .7, 'УРОВЕНЬ ДОСТУПА: НАСЛЕДНИК|ВЕС АКТИВА: ВЕСЬ ГАЗ МИРА', .03); solidp('gold1', s * 4.1, F, -103.6, 1.4, 1.1, 1.4, s * .2); P('cart', s * 3.8, F, -95.4, s * .3); P('alarm', s * 4.8, F + 7.6, -107, -s * PI / 2)
S['lights'] += [[0, F + 6, -102, AM, .7, 20], [0, F + 6, -108, RD, .5, 14]]

# ================= 5-3 ХРАНИЛИЩЕ: центр (0, −156), 88 × 88; арена босса — пол, столбы и печать не двигать =================
VX, C = 44, -156; Z0, Z1, H = C - 44, -112, F + 34
iscol = lambda i, j: (abs(i) == 3 and abs(j) <= 1) or (abs(j) == 3 and abs(i) <= 1)
for j in range(-5, 6):
    st = None
    for i in range(-5, 7):
        free = i <= 5 and not iscol(i, j) and not (abs(i) <= 2 and abs(j) <= 2)
        if free and st is None: st = i
        if not free and st is not None: slab(st * 8 - 4, (i - 1) * 8 + 4, C + j * 8 - 4, C + j * 8 + 4, F, 36 if abs(j) == 5 or st == -5 or i - 1 == 5 else 16, 'mar'); st = None
    for i in range(-5, 6):
        if iscol(i, j): col(2, i * 8, C + j * 8, 8, 8, 4 if (i + j) % 2 else 2, i + 3, j + 3, 7, 2)
trim(-20, 20, C - 20, C + 20, F); wall('x', Z1 + .5, -VX - 1, VX + 1, G, H, 'mar', ((0, 10, F, 9),), 1, 4); wall('x', Z0 - .5, -VX - 1, VX + 1, G, H, 'mar', (), 1, 4); wall('z', -VX - .5, Z0, Z1, G, H, 'mar', (), 1, 4); wall('z', VX + .5, Z0, Z1, G, H, 'mar', (), 1, 4); B(-VX - 1, VX + 1, H, H + 1, Z0 - 1, Z1 + 1, 'cei', 4)
SB = ((F, F + .5, 'gold', .12), (F + .5, F + 9.4, 'safe', .08), (F + 9.4, F + 10.2, 'gold', .3)); bands('x', Z0, 1, -VX, VX, (), SB); bands('x', Z1, -1, -VX, VX, ((0, 12),), SB); [bands('z', s * VX, -s, Z0, Z1, (), SB) for s in (-1, 1)]
for sx in (-1, 1):
    for sz in (-1, 1):
        B(sx * 35 - 2.2, sx * 35 + 2.2, F, H, C + sz * 35 - 2.2, C + sz * 35 + 2.2, 'mal', 4); [D(sx * 35 - w, sx * 35 + w, y0, y1, C + sz * 35 - w, C + sz * 35 + w, 'gold', 2) for w, y0, y1 in ((2.5, F, F + .8), (2.35, F + 9, F + 9.5), (2.5, F + 20, F + 20.6))]; solidp('gold0', sx * 40.8, F, C + sz * 40.8, 4.4, 2.2, 4.4, 0, 1.6); P('coins', sx * 37.4, F, C + sz * 41.4, 1); P('coins', sx * 41.6, F, C + sz * 36.8, 2, .8); solidp('gold1', sx * 41.6, F, C + sz * 33, 1.8, 1.2, 1.8, .2, 1.1)
        tube((sx * 40.4, F, C + sz * 14), [(sx * 40.4, F + 4, C + sz * 14), (sx * 40.4, F + 10, C + sz * 14), (sx * 39.6, F + 17, C + sz * 13.6), (sx * 34, F + 20, C + sz * 12), (sx * 26, F + 17.4, C + sz * 9), (sx * 21.4, F + 14, C + sz * 7.4)], [-sx * 10, -1, -sz * 2.5]); ingot(sx * 27.4, F + 13, C + sz * 27.4, H); P('torch', sx * 33.4, F, C + sz * 43); B(sx * 33.4 - .2, sx * 33.4 + .2, F, F + 2.2, C + sz * 43 - .2, C + sz * 43 + .2); L(sx * 33, F + 3, C + sz * 42, AM, .5, 14)
for s in (-1, 1):
    for z in (-38, -18, 18, 38): pil(s * 43.98, C + z, F + 10.2, -s * PI / 2, [1.3, 1.2, 1]); P('safew', s * 43.9, F, C + z * .72, -s * PI / 2)
    for x in (-30, -12, 12, 30): pil(x, (C + s * 44) - s * .02, F + 10.2, 0 if s < 0 else PI, [1.3, 1.2, 1])
    led(s * 43.8, F + 24, C, -s * PI / 2, 80, 1.8, '▲ БЫК|▲ ПОКУПАЙ|+900%' if s > 0 else '▼ МЕДВЕДЬ|▼ ПРОДАВАЙ|−900%', r3(.03 * s)); P('board', s * 43.96, F + 16.4, C, -s * PI / 2, [1.62, 1.4, 1]); scr(s * 43.78, F + 16.4, C, -s * PI / 2, 20, 10.4, 0 if s > 0 else 1); gong(s * 42.6, F + 6.4, C, -s * PI / 2, 2); gong(s * 26, F + 6.4, C + s * 42.6, PI if s > 0 else 0, 2); P('banner' + ('g' if s > 0 else 'r'), s * 43.86, F + 19, C + 28, -s * PI / 2, 1.6); P('banner' + ('g' if s > 0 else 'r'), s * 43.86, F + 19, C - 28, -s * PI / 2, 1.6)
[P('arch', 0, H, z, 0, [1.98, 1.5, 1.3]) for z in (C + 30, C, C - 30)]; P('gchand', 0, H - .6, C + 30, .785); P('gchand', 0, H - .6, C - 30, .785); P('sunb', 0, F + 17, Z0 + .06, 0, 2); P('board', 0, F + 27, Z0 + .04, 0, [1.78, 1.2, 1]); scr(0, F + 27, Z0 + .22, 0, 22, 8.8, 4); sign('ХРАНИЛИЩЕ', 0, F + 12.4, Z0 + .36, 0, 18, 2.4); D(-9.4, 9.4, F + 11.1, F + 13.7, Z0, Z0 + .28, 'blk', 2); P('vring', 0, F, Z1 - .1, PI); S['secrets'].append([0, F, Z0 + 2.6]); solidp('gold1', 3.4, F, Z0 + 1.6, 1.4, 1.1, 1.4, .1); solidp('gold1', -3.4, F, Z0 + 1.6, 1.4, 1.1, 1.4, -.2)
S['lights'] += [[0, F + 18, C, 0xffdcb0, 1.3, 74], [0, F + 22, C + 30, 0xffdcb0, 1.1, 50], [0, F + 22, C - 30, 0xffdcb0, 1.1, 50], [-34, F + 8, C + 24, RD, .8, 34], [34, F + 8, C - 24, GR, .8, 34], [34, F + 8, C + 24, AM, .9, 38], [-34, F + 8, C - 24, AM, .9, 38], [0, F + 5, C, GR, .6, 34]]
S['level'] = dict(start=[0, 36, 64], open=[], par=660, rooms=[
    dict(name='ОПЕРАЦИОННЫЙ ЗАЛ', trig=[-22, 22, -13, 28.6], bounds=[-21.6, 21.6, -13.6, 34.2], cp=[0, 9.6, 31.5], entry=0, exit=1, sp=[[-8, 6, 2], [8, 6, 2], [0, 6, 10], [-8, 6, 18], [8, 6, 18], [-9, 6, -6], [9, 6, -6], [0, 6, -9], [-19, M1, 2], [19, M1, 22], [0, 6, 2]], waves=[dict(vend=4, can=3), dict(broker=1, vend=3, drone=2), dict(broker=2, can=3, ticker=1)]),
    dict(name='ТОРГОВАЯ ЯМА', trig=[-25, 25, -90, -35], bounds=[-25.6, 25.6, -91.8, -32.2], cp=[0, 6, -34], entry=1, exit=2, sp=[[-12, 6, -50], [4, 6, -50], [-4, 6, -62], [12, 6, -62], [-12, 6, -74], [4, 6, -74], [0, 6, -84], [-11, 6, -83], [11, 6, -83], [-21, U1, -62], [21, U1, -62], [-8, 6, -41]], waves=[dict(vend=4, can=3, ticker=1), dict(broker=2, vend=3, drone=2, ticker=1), dict(collector=1, broker=1, can=4, ticker=1), dict(collector=2, broker=1, vend=2, drone=2)]),
    dict(name='ХРАНИЛИЩЕ', trig=[-43, 43, -199, -114.5], bounds=[-43.6, 43.6, -199.6, -112.4], cp=[0, 6, -114], entry=2, exit=None, bossAt=[0, 6, -156], sp=[[-12, 6, -146], [12, 6, -146], [-12, 6, -166], [12, 6, -166], [0, 6, -190], [-38, 6, -156], [38, 6, -156]], waves=[dict(bull=1, bear=1)]),
    dict(name='ЦЕПЬ', trig=[-9, 9, -309, -291], bounds=[-10, 10, -310, -290], cp=[0, 6, -295], entry=None, exit=None, sp=[[-4, 6, -303], [4, 6, -303], [0, 6, -300], [-4, 6, -297], [4, 6, -297], [0, 6, -305]], waves=[dict(ticker=1, drone=2, can=2), dict(ticker=2, vend=2, can=2), dict(drone=4, ticker=2)])])


def spline(pts, n=60):
    """CatmullRomCurve3(type 'catmullrom', tension .5) из three.js"""
    P_ = [np.array(p, float) for p in pts]; l = len(P_); out = []
    for k in range(n + 1):
        u = (l - 1) * k / n; i = min(int(u), l - 2); w = u - i; p0 = P_[i - 1] if i > 0 else 2 * P_[0] - P_[1]; p1, p2 = P_[i], P_[i + 1]; p3 = P_[i + 2] if i + 2 < l else 2 * P_[-1] - P_[-2]; t0, t1 = (p2 - p0) * .5, (p3 - p1) * .5
        out.append((2 * p1 - 2 * p2 + t0 + t1) * w ** 3 + (-3 * p1 + 3 * p2 - 2 * t0 - t1) * w ** 2 + t0 * w + p1)
    return out


DOORS = [[0, F + 3.6, 34.5, 6, 4.4], [0, F, -14.5, 6, 5], [0, F, -92.5, 6, 5]]
if __name__ == '__main__':
    lo, hi = (-46, -4, -202), (46, 52, 70); CB = [[c[1], F - 16 + (c[5] - 2) * 1.8, c[2], c[3], 16, c[4], ''] for c in S['cols'] if c[0] >= 0] + [[c[1], F - 16 + (1.8 if c[0] == -1 and c[1] > 0 else 0), c[2], c[3], 16, c[4], ''] for c in S['cols'] if c[0] < 0] + [[0, F - 1, C, 40, 1, 40, '']]
    glass = [[0, T - 1.6, TZ, 7, 1.6, 7, '']]; mk = lambda ex=(): Check(dict(S, boxes=S['boxes'] + CB + list(ex)), lo, hi); Ck = mk(glass); st = S['level']['start']; st = [st[0], st[1] + .2, st[2]]
    def flood(K, starts, wj=False):
        """волна с учётом пневмотруб: труба работает, если её вход достижим"""
        done = set(); V = K.reach(starts, wj)
        while 1:
            new = [i for i, t in enumerate(S['tubes']) if i not in done and K.near(V, t['m'], 2, 1)]
            if not new: return V
            for i in new: e, v = S['tubes'][i]['p'][-1], S['tubes'][i]['v']; a = K.arc(*e, *v); starts = starts + [[*K.pos(a)]] if a and a != 'bump' else starts; done.add(i); (a and a != 'bump') or Ck.err.append('труба %s бьёт в стену' % S['tubes'][i]['m'])
            V = K.reach(starts, wj)
    VT = Ck.reach([st]); [Ck.err.append('храм: недостижимо ' + n) for n, p in (('стекло', [0, T, TZ]), ('алтарь', [7.9, T + 2.2, TZ]), ('алтарь2', [-7.9, T + 2.2, TZ])) if not Ck.near(VT, p, 2, 1)]
    Cm = mk(); Cm.err = Ck.err; V = flood(Cm, [[0, F + .2, 48]]); VW = flood(Cm, [[0, F + .2, 48]], True); R = S['level']['rooms'][:3]; Cm.S = dict(S, level=dict(rooms=R)); Cm.rooms(st, V, VW)
    bad = [p for p in Cm.traps(V, R[2]['cp']) if p[1] > F - 1 and p[2] > -111 and p[1] < 30]
    if len(bad) > 8: Cm.err.append('из %d клеток нет пути дальше, например %s' % (len(bad), bad[:: max(1, len(bad) // 8)][:8]))
    for k, (x, y, z, w, h) in enumerate(DOORS):
        K = mk([[x, y, z, w, h, 1.0, '']]); V2 = flood(K, [[0, F + .2, 48]], True); tg = [R[0]['cp'], [0, F, -17], [0, F, -96]][k]
        if K.near(V2, tg, 1, 1): Cm.err.append('дверь %d можно обойти: %s' % (k, K.trace(tg)))
    Cm.err += Cm.zfight()[:24]
    for t in S['tubes']:
        for p in spline(t['p'])[2:]:
            c = Cm.cell(p); hit = any(Cm.sol[c[0] + a, c[1] + b, c[2] + d] for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if all(0 <= q < n for q, n in zip((c[0] + a, c[1] + b, c[2] + d), Cm.N)))
            if hit: Cm.err.append('труба %s задевает %s' % (t['m'], [round(float(q), 1) for q in p])); break
        c = Cm.cell(t['m']); any(Cm.sol[c[0] + a, c[1] + b, c[2] + d] for a in (-2, 0, 2) for b in range(1, 8) for d in (-2, 0, 2)) and Cm.err.append('над входом трубы занято: %s' % t['m'])
    for x, y, z, top in S['ingots']:
        c = Cm.cell((x, y, z)); any(Cm.sol[c[0] + a, c[1] + b, c[2] + d] for a in (-3, 0, 3) for b in range(-4, 5) for d in (-3, 0, 3)) and Cm.err.append('слиток занят: %s' % [x, y, z])
    print('коробок', len(S['boxes']), 'деко', len(S['deco']), 'предметов', len(S['props']), 'видов', len({p[0] for p in S['props']}), 'столбов', len(S['cols']), 'ламп', len(S['lights']), '| достижимо', len(V), '/ с отскоками', len(VW))
    for e in Cm.err: print('!!', e)
    S['tag'] = 1; json.dump(S, open(os.path.join(HERE, 'l5_map.json'), 'w', encoding='utf8', newline='\n'), ensure_ascii=False, separators=(',', ':')); print('l5_map.json', os.path.getsize(os.path.join(HERE, 'l5_map.json')) // 1024, 'КБ  ОШИБОК:', len(Cm.err)); print(sorted({p[0] for p in S['props']}), sorted({b[6] for b in S['boxes'] + S['deco']}))
    if '--plan' in sys.argv:
        from PIL import Image, ImageDraw
        out = sys.argv[sys.argv.index('--plan') + 1]; os.makedirs(out, exist_ok=True); K = 9; CO = dict(flo=(66, 62, 78), mar=(46, 44, 58), pan=(96, 60, 40), gold=(206, 150, 56), carp=(132, 28, 44), mal=(28, 96, 72), safe=(110, 116, 128), cei=(24, 22, 30), blk=(16, 16, 20), neonG=(43, 255, 132))
        def sheet(z0, z1, x0, x1, cut):
            W, Hh = int((x1 - x0) * K), int((z1 - z0) * K); im = Image.new('RGB', (W, Hh), (26, 6, 12)); d = ImageDraw.Draw(im); X_ = lambda x: (x - x0) * K; Z_ = lambda z: (z1 - z) * K; rc = lambda cx, cz, w, dd: (X_(cx - w / 2), Z_(cz + dd / 2), X_(cx + w / 2), Z_(cz - dd / 2))
            for b in sorted(S['boxes'] + S['deco'], key=lambda b: b[1] + b[4]):
                if b[6] in ('', 'cei') or b[1] + b[4] > cut and b[4] > 9 and b[6] in ('pan', 'mar', 'safe') or b[1] > cut: continue
                t = .6 + min(max(b[1] + b[4] - F, 0), 12) * .06; d.rectangle(rc(b[0], b[2], b[3], b[5]), fill=tuple(int(min(255, v * t)) for v in CO.get(b[6], (200, 80, 200))), outline=(20, 16, 20))
            for c in S['cols']: d.rectangle(rc(c[1], c[2], c[3], c[4]), fill=(40, 70 + c[5] * 26, 62), outline=(240, 180, 60), width=2)
            for b in S['belts']: d.rectangle(rc(b[0], b[1], b[2], b[3]), fill=(30, 90, 120), outline=(90, 220, 255))
            for p in S['props']: (p[0] in ('desk', 'counter', 'gold0', 'gold1', 'pew', 'rostrum')) and d.ellipse((X_(p[1]) - 5, Z_(p[3]) - 5, X_(p[1]) + 5, Z_(p[3]) + 5), fill=(180, 120, 60))
            for t in S['tubes']: q = [(X_(p[0]), Z_(p[2])) for p in spline(t['p'])]; d.line(q, fill=(90, 230, 255), width=4); d.ellipse((X_(t['m'][0]) - 9, Z_(t['m'][2]) - 9, X_(t['m'][0]) + 9, Z_(t['m'][2]) + 9), outline=(90, 230, 255), width=4)
            for q in S['ingots']: d.rectangle(rc(q[0], q[2], 2.4, 1.2), fill=(255, 210, 70), outline=(0, 0, 0))
            for q in S['gongs']: d.ellipse((X_(q[0]) - 8, Z_(q[2]) - 8, X_(q[0]) + 8, Z_(q[2]) + 8), outline=(255, 180, 40), width=4)
            for R_ in S['level']['rooms']:
                for p in R_['sp']: d.ellipse((X_(p[0]) - 4, Z_(p[2]) - 4, X_(p[0]) + 4, Z_(p[2]) + 4), fill=(255, 60, 60) if p[1] < 8 else (255, 130, 220))
            for q in S['secrets']: d.ellipse((X_(q[0]) - 8, Z_(q[2]) - 8, X_(q[0]) + 8, Z_(q[2]) + 8), fill=(255, 240, 60))
            for x, y, z, w, h in DOORS: z0 < z < z1 and d.line((X_(x - w / 2), Z_(z), X_(x + w / 2), Z_(z)), fill=(255, 40, 40), width=5)
            return im
        a, b, c = sheet(-34, 56, -28, 28, 17), sheet(-114, -30, -28, 28, 17), sheet(-202, -110, -46, 46, 20); im = Image.new('RGB', (a.width + b.width + c.width + 20, max(a.height, b.height, c.height)), (10, 8, 12)); im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); im.paste(c, (a.width + b.width + 20, 0)); im.save(os.path.join(out, 'l5_plan.png'))
