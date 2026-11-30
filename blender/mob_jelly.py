# Сиропный сгусток SIR-07 (медуза): живая капля сиропа с рубиновым глазом внутри, металла нет. Лист — pipeline/mob-jelly/ref/sheet-02.png.
# Начало координат — e.pos (центр тела), перёд −Y. Узлы: shell (полупрозрачный), lip, core, eye → pupil, bud, foam, cap, sugar,
# t0..5 → t0b.. → t0c.. (щупальца из трёх звеньев). Шарниры shell/lip/core/foam в нуле: игра колышет их вершины одним шейдером.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exch_lib as X
import mob_lib as ML
from mob_lib import *
TEX, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
reset('jelly', TEX); ML.DENS = 210; ML.SYR_A = .80; ML.EMI = .34; SYR.update(('honey', 'amber', 'burnt')); glv(ruby='#e4333c', rubl='#ff5a4c', rubd='#a8141e', pup='#16040a')
# непрозрачные двойники сиропа для щупалец и капель — те же плитки атласа
for k in ('honey', 'amber', 'burnt'): ATL['mat'][k + 'o'] = ATL['mat'][k]; X.PAL[k + 'o'] = (1, 1, 1, 0, .5)
ML.WARM.update(('honey', 'amber', 'burnt', 'dark', 'honeyo', 'ambero', 'burnto', 'foam', 'spike'))
X.GLOW.update(glow1=(1, .05, .06, 1), glow2=(1, .62, .12, 1))
C, S = math.cos, math.sin; EY = V((0, -.86, .40))        # центр глаза


DR = [(-64, .34, 11), (-38, .12, 9), (-12, .10, 8), (22, .16, 9), (50, .10, 8), (76, .38, 12), (106, .14, 9), (134, .34, 12), (162, .12, 9), (190, .40, 12), (218, .12, 9), (240, .28, 11), (266, .14, 9), (288, .10, 8)]   # потёки губы: азимут, длина, ширина
BUMP = [(62, .62, .16, 34, .26), (122, .34, .12, 30, .24), (176, .70, .20, 38, .30), (238, .42, .15, 34, .28), (-58, .80, .13, 30, .24), (20, .98, .10, 40, .2), (292, .16, .10, 24, .18), (150, .02, .08, 26, .16)]   # наплывы тела


def ad(x, y): return (x - y + 180) % 360 - 180
def wob(a): return 1 + .05 * S(2 * a + .7) + .03 * S(3 * a - 1.1)
def drop(a): return sum(L * math.exp(-(ad(math.degrees(a), z) / w) ** 2) for z, L, w in DR)
def bump(a, z): return sum(k * math.exp(-(ad(math.degrees(a), b) / sa) ** 2 - ((z - h) / sz) ** 2) for b, h, k, sa, sz in BUMP)


N = 24; PRO = [(.04, 1.20), (.30, 1.16), (.54, 1.06), (.74, .91), (.90, .71), (1.0, .49), (1.06, .27), (1.09, .08), (1.12, -.06), (1.20, -.15), (1.27, -.25), (1.25, -.37), (1.13, -.45), (.98, -.41), (.86, -.28)]
rn = random.Random(4); P = []
for i, (r, z) in enumerate(PRO):
    row = []
    for j in range(N):
        a = (j + (.5 if i % 2 else 0)) / N * math.tau; k = wob(a); q = r * k + (bump(a, z) if i > 0 else 0); lo = (0 if i < 8 else (.15, .55, .95, 1.1, .8, .4, 0)[i - 8]) * drop(a)
        row.append(V((S(a) * q + .02, -C(a) * q * .97 + (.06 * max(0, 1 - i / 5)), z + (bump(a, z) * .35 if i < 5 else 0) - lo + rn.uniform(-.025, .025) + .05 * S(a * 2 + 1) * (i > 7))) + V((rn.uniform(-.025, .025), rn.uniform(-.025, .025), 0)) * (i > 0))
    P.append(row)


def col(i, j):
    c = (P[i][j] + P[i][(j + 1) % N] + P[i + 1][j] + P[i + 1][(j + 1) % N]) / 4
    if c.y < -.4 and abs(c.x) < .56 and .14 < c.z < .74: return None      # окно глаза
    h = c.z + .13 * S(c.x * 5 + c.y * 3); return 'honey' if h > .80 else 'burnt' if h < .12 else 'amber'


part('shell', (0, 0, 0)); skin(P[:9], col, 'honey', None)
# дно: тёмная карамель, непрозрачная
part('core', (0, 0, 0))
gblob(lambda c, d: 'dark' if d.z < .55 else 'burnto', (0, .06, .30), (.80, .74, .62), 12, 7, lambda a, e: 1 + .06 * S(3 * a + 1), .05, 31)
bands([((0, 0, -.22), 1.06, 1.02), ((0, 0, -.08), .80, .78), ((0, .02, .16), .46, .44), ((0, .03, .30), .2, .2)], ['dark', 'dark', 'dark'], 14, .04, 33, (False, True))
# мембрана вокруг глаза: тёмная чаша до самого края окна
Q = []
for k, (rx, rz, y) in enumerate(((.90, .68, -.44), (.66, .50, -.78), (.46, .35, -.90), (.36, .28, -.80), (.20, .16, -.70))):
    Q.append([V((S(t) * rx * (1 + .05 * S(3 * t)), y + abs(S(t)) ** 2 * (.30 if k == 0 else .18 if k < 3 else .04), EY.z + .02 + C(t) * rz)) for t in [(i + .5 * (k % 2)) / 14 * math.tau for i in range(14)]])
skin(Q, lambda i, j: 'burnto' if i == 0 else 'dark', None, 'dark')
for x, y, z, r in ((.40, -.80, .70, .05), (.48, -.74, .62, .035), (-.50, -.74, .62, .06), (-.44, -.74, .12, .05), (.52, -.72, .18, .04), (-.58, -.68, .50, .03)): ball('honeyo', (x, y, z), r, 1)

# губа: тяжёлый валик складками, капли-сосульки, веки
part('lip', (0, 0, 0))
def lcol(i, j):
    c = sum((P[8 + i + a][(j + b) % N].z for a in (0, 1) for b in (0, 1))) / 4; return ('amber', 'honey', 'honey', 'amber', 'burnt', 'burnt')[i] if c > -.42 else ('amber', 'honey', 'amber', 'amber', 'burnt', 'burnt')[i]


skin(P[8:], lcol, None, None)
for i, (az, L, w) in enumerate(DR):      # капли на концах потёков
    a = math.radians(az); L = L * .9 + .08; k = wob(a); x, y, z = S(a) * 1.20 * k + .02, -C(a) * 1.17 * k, -.36 - drop(a) * .95; r = .035 + w * .0034
    worm(['honeyo', 'ambero', 'ambero', 'honeyo', 'ambero'], [(x, y, z + .10), (x, y, z), (x * 1.01, y * 1.01, z - L * .45), (x * 1.01, y * 1.01, z - L * .74), (x * 1.01, y * 1.01, z - L * .93), (x * 1.01, y * 1.01, z - L)], [r * 1.7, r * 1.15, r * .55, r * 1.05, r * .9, r * .2], 6, .05, i)
# веки: верхнее толще и нависает, нижнее ниже
lid = lambda t, rx, rz, y: V((S(t) * rx, y + S(t) ** 2 * .22, EY.z + .02 + C(t) * rz))
worm(['amber', 'honey', 'honey', 'honey', 'honey', 'honey', 'amber'], [lid(t, .62, .42, -.93) for t in [-1.75, -1.25, -.8, -.3, .2, .7, 1.2, 1.7]], [.07, .13, .155, .16, .165, .155, .13, .07], 6, .06, 2)
worm(['amber', 'amber', 'amber', 'burnt', 'amber', 'amber'], [lid(t, .60, .40, -.92) for t in [1.6, 2.05, 2.5, 3.14, 3.75, 4.2, 4.66]], [.07, .10, .115, .12, .115, .10, .07], 6, .06, 3)

part('eye', EY)
gblob(lambda c, d: 'rubl' if d.y < -.86 else 'ruby' if d.y < -.3 else 'rubd', EY, (.36, .28, .36), 10, 7, None, .02, 40)
part('pupil', EY + V((0, -.20, 0)), 'eye')
for s_ in (1, -1): hull('pup', [EY + V((s_ * x, -.28 * math.sqrt(max(0, 1 - (z / .36) ** 2 - (x / .36) ** 2)) - o, z)) for x, z in ((0, .30), (0, -.30), (.085, .06), (.085, -.06), (.05, .18), (.05, -.18), (0, 0), (0, .15), (0, -.15)) for o in (.022, -.03)], 0)
hull('foam', [EY + V((-.15 + a * .05, -.285, .16 + b * .045)) for a, b in ((-1, -.4), (.2, -1), (1, .2), (-.1, 1))] + [EY + V((-.15, -.16, .16))], 0)

# почка-выстрел: растёт на губе справа-спереди
part('bud', (-.42, -1.06, -.22))
gblob(lambda c, d: 'honeyo' if d.z > .4 else 'ambero', (-.44, -1.24, -.24), (.24, .26, .23), 9, 6, None, .05, 50)
gblob(lambda c, d: 'ruby', (-.44, -1.46, -.22), (.07, .05, .07), 6, 4, None, 0, 51)

part('foam', (0, 0, 0))
rn = random.Random(12)
for i in range(22):      # шапка пены на затылке, лежит на поверхности
    a = math.radians(rn.uniform(95, 265)) if i > 5 else rn.uniform(0, 6.28); t = rn.uniform(0, 1) if i > 5 else rn.uniform(0, .3); n = t * 4.2; k = int(n); f = n - k; r0, z0 = PRO[k]; r1, z1 = PRO[k + 1]; r, z = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f; q = r * wob(a) + bump(a, z) * .9; R = rn.uniform(.10, .19) * (1.1 - t * .35)
    ball('foam', (S(a) * q + .02, -C(a) * q * .97 + .05 * (1 - t), z + bump(a, z) * .3 + R * .25), R, 1, (1, 1, .92), (rn.uniform(0, 90), rn.uniform(0, 90), 0))

# проглоченное: гнутая крышка и кусок сахара
part('cap', (-.88, -.56, .56))
q = V((-.72, -.62, .30)).normalized(); o = V((-.82, -.59, .56)); u = q.cross(V((0, 0, 1))).normalized(); w = u.cross(q); ring = lambda r, h, n=14, t=0: [o + (u * C(i / n * math.tau) * 1.12 + w * S(i / n * math.tau) * .86) * (r + (t if i % 2 else 0)) + q * h for i in range(n)]
skin([ring(.17, -.05, 14, .02), ring(.185, .02, 14, .025), ring(.13, .075), ring(.11, .065)], lambda i, j: 'cap', 'cap', 'cap')
part('sugar', (.84, -.50, .22)); box('sug', (.85, -.55, .24), (.28, .28, .28), (28, 18, 34), bev=.025)

# щупальца: 6 тянучек из бусин, жало из жжёной карамели
for i, (az, L, w) in enumerate(((20, 1.0, 1.0), (78, 1.12, 1.1), (140, .96, .92), (196, 1.08, 1.05), (254, 1.14, 1.12), (318, .94, .95))):
    a = math.radians(az); d = V((S(a), -C(a), 0)); b = d * .62 + V((0, 0, -.12)); out = d * .22; q = V((0, 0, -1)); zs = [0, .50 * L, .94 * L, 1.46 * L]
    pt = lambda t: b + q * t + out * (max(0, t) / 1.2) ** 1.2; r = .155 * w; rnd_ = random.Random(i)
    for k, sfx in enumerate(('', 'b', 'c')):
        z0, z1 = zs[k], zs[k + 1]; nm = 't%d%s' % (i, sfx); part(nm, pt(z0), None if k == 0 else 't%d%s' % (i, ('', 'b')[k - 1])); rr = r * (1.0, .84, .68)[k]; m = (z0 + z1) / 2
        if k < 2:
            worm(['burnto', 'ambero', 'honeyo', 'ambero', 'ambero', 'burnto'], [pt(z0 - .03), pt(z0 + .05), pt(m - rr * .9), pt(m), pt(m + rr * .9), pt(z1 - .04), pt(z1 + .03)], [rr * .55, rr * .42, rr * .9, rr * 1.12, rr * .92, rr * .40, rr * .45], 7, .06, i * 3 + k)
            if k == 0: ball('burnto', pt(0), rr * .78, 1)
        else:
            worm(['ambero', 'honeyo', 'ambero'], [pt(z0 - .03), pt(z0 + .06), pt(z0 + .15), pt(z0 + .24)], [rr * .55, rr * 1.0, rr * .95, rr * .6], 7, .06, i * 3 + k)
            worm('spike', [pt(z0 + .20), pt(z0 + .26), pt(z1)], [rr * .70, rr * .74, rr * .06], 5, .08, i * 5 + k)
finish(os.path.join(OUT, 'jelly.glb'), OUT, (('34', 35, 12), ('front', 0, 2), ('side', 90, 4), ('back', 205, 14), ('top', 0, 80), ('bottom', 20, -60)), 700, 1.05)
