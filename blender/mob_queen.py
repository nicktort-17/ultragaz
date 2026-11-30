# Карамельная Царица, переработка. Лист — pipeline/queen/ref/sheet-03.png (лицо уже, чем на листе).
# Метры игры, лицо в −Y, левая сторона +X. Суставы как у старой модели: голова z 10.45, плечи x ±2.45 z 8.1, локоть −3, кисть −2.9, сердце z 6.9.
# Узлы: gown → ruf0..2, jel0..3; mantle; torso → heart, rage (кристаллы ярости), slvL/R; head → eyeA/eyeB, mouA/mouB, hair0..n, crown → rcr; armL/R → foreL/R → handL/R → f0..4.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exch_lib as X
import mob_lib as ML
from mob_lib import *
TEX, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
reset('queen', TEX); ML.DENS = 105; ML.EMI = .20; ML.SYR_A = 1; glv(eye='#fff6d8', hrt='#fff0c8', hr2='#ffc890', ruby='#e4333c', rubd='#a8141e', pup='#16040a', pink='#ff4f9a', pin2='#ff9ac4', pin3='#d02070')
ML.WARM.update(('honey', 'amber', 'deep', 'burnt', 'dark', 'sug', 'spike')); C, S = math.cos, math.sin; rn = random.Random(11)
def drp(p, L, r, k=0):      # капля-потёк
    x, y, z = p; worm(['amber', 'amber', 'honey', 'honey'], [(x, y, z + r), (x, y, z - L * .25), (x, y, z - L * .60), (x, y, z - L * .84), (x, y, z - L)], [r * 1.3, r * .62, r * .5, r * 1.02, r * .15], 6, .05, k)
def sheet(sec, N, colf, close=True):     # оболочка из сечений: sec(j) — замкнутый многоугольник, colf(i — сечение, j — сторона)
    R = [sec(j) for j in range(N + (0 if close else 1))]
    if close: R.append([p.copy() for p in R[0]])
    skin(R, colf, None if close else 'deep', None if close else 'deep')
PR = [(5.75, 1.10), (5.2, 1.35), (4.4, 1.95), (3.4, 2.72), (2.3, 3.62), (1.1, 4.55), (-.1, 5.45), (-1.4, 6.35)]
def rad(z):
    for (z0, r0), (z1, r1) in zip(PR, PR[1:]):
        if z1 <= z <= z0: return r0 + (r1 - r0) * (z0 - z) / (z0 - z1)
    return PR[0][1] if z > 5 else PR[-1][1]
def fold(a, z): k = max(0, min(1, (5.4 - z) / 5)); return 1 + k * (.065 * S(a * 9 + .4 * z) + .03 * S(a * 4 + 1.7))
def on(a, z, o=0.): r = rad(z) * fold(a, z) + o; return V((S(a) * r, -C(a) * r, z))
# ================= платье =================
part('gown', (0, 0, 0)); N = 40; ZS = [5.75, 5.2, 4.4, 3.4, 2.3, 1.1, .1, -.8, -1.5]
G = [[on((j + .5 * (i % 2)) / N * math.tau, z) + V((rn.uniform(-.05, .05), rn.uniform(-.05, .05), rn.uniform(-.1, .1))) * (0 < i < 8) for j in range(N)] for i, z in enumerate(ZS)]
skin(G, lambda i, j: 'dark' if S((j + .5) / N * math.tau * 9 + .4 * ZS[i]) < -.2 else 'burnt', 'deep', 'dark')
# верхняя юбка: накладные полотнища с янтарной кромкой, расходятся спереди
for k, (a0, a1, zb) in enumerate(((.28, 1.5, .7), (-1.5, -.28, .7), (1.30, 2.6, 1.0), (-2.6, -1.30, 1.0))):
    M_ = 12
    def sec(j):
        t = j / M_; a = a0 + (a1 - a0) * t; e = zb + .5 * S(t * 9 + k) + .25; zs = [5.55, 4.4, 3.2, 2.1, e + .55, e]; o_ = .06 * (k > 1); out = [on(a, z, .10 + .05 * n + o_) for n, z in enumerate(zs)]; return out + [on(a, e - .05, .02 + o_)] + [on(a, z, -.06 - o_) for z in (e + .4, 3.2, 5.5)]
    sheet(sec, M_, lambda i, j: ('deep', 'burnt' if i % 4 == 1 else 'deep', 'deep', 'deep', 'honey', 'honey')[j] if j < 6 else 'burnt', False)
    for q in (2, 5, 8, 10): t = q / M_; a = a0 + (a1 - a0) * t; e = zb + .5 * S(t * 9 + k) + .25; drp(on(a, e + .05, .16), rn.uniform(.5, 1.0), rn.uniform(.10, .16), q)
for i in range(16): a = rn.uniform(0, 6.28); z = rn.uniform(.8, 4.4); ball('honey', on(a, z, .07), rn.uniform(.08, .2), 1)
for a, z in ((.9, .9), (-1.1, 1.2), (2.2, 1.4), (-2.4, .8), (0.2, .6)): cluster('sug', on(a, z, .0), (S(a), -C(a), .35), .42, .20, 4, int(a * 10) + 40)
# три волнистых оборки
for k, (zt, zb, r0, r1) in enumerate(((1.35, .30, 4.35, 5.35), (.45, -.55, 5.1, 6.0), (-.45, -1.45, 5.75, 6.65))):
    part('ruf%d' % k, (0, 0, zt), 'gown'); M_ = 64; w = 8 + k; wa = lambda a: S(a * w + k * 1.3); wb = lambda a: zb + .15 * wa(a) + .07 * S(a * 5 + k); rr = lambda a, q: (r0 + (r1 - r0) * q) * fold(a, zt + (zb - zt) * q) * (1 + .02 * q * wa(a)) + .10 + .24 * q
    def sec(j):
        a = j / M_ * math.tau; U = V((S(a), -C(a), 0)); e = wb(a); P = lambda q, z: U * rr(a, q) + V((0, 0, z)); return [P(-.06, zt), P(.10, zt + .10), P(.52, e + .56), P(.90, e + .22), P(1.02, e + .02), P(.96, e - .10), P(.80, e), P(.30, e + .30)]
    sheet(sec, M_, lambda i, j: ('deep', 'burnt', 'deep', 'honey', 'honey', 'amber', 'burnt', 'burnt')[j])
    for q in range(14): a = (q + .3 * k) / 14 * math.tau + .1; U = V((S(a), -C(a), 0)); drp(U * rr(a, .97) + V((0, 0, wb(a) + .04)), rn.uniform(.35, .85), rn.uniform(.09, .15), q)
# медузы, застывшие в платье: купол с красным глазом, потёки
for k, (a, z, R) in enumerate(((-.12, 2.05, .78), (.62, 3.35, .50), (-.78, 3.0, .46), (2.0, 2.4, .62))):
    c = on(a, z, .02); U = V((S(a), -C(a), .30)).normalized(); part('jel%d' % k, c, 'gown'); sd = V((C(a), S(a), 0)); up = sd.cross(U) * -1; up = up if up.z > 0 else -up
    gblob(lambda p, d: 'honey' if (p - c).z > R * .25 else 'amber', c, (R, R, R * .80), 12, 7, lambda az, e: 1 + .05 * S(az * 3), .03, 60 + k)
    for t in range(7): q = (t / 6 - .5) * 2.4; p = c + (U * C(q) * 1.0 + sd * S(q)) * R * .92 + V((0, 0, -R * .42)); drp(p, R * rn.uniform(.5, .9), R * .13, t)
    e = c + U * R * .80; E = lambda u, v, o: e + sd * u * R + up * v * R + U * o * R; n = 10
    ring = lambda rx, rz, o: [E(S(i / n * math.tau) * rx, C(i / n * math.tau) * rz, o) for i in range(n)]
    skin([ring(.58, .42, -.24), ring(.52, .37, .14), ring(.42, .28, .17), ring(.38, .24, .06)], lambda i, j: ('amber', 'honey', 'dark')[i], None, 'dark'); skin([ring(.36, .23, .04), ring(.28, .19, .15), ring(.12, .09, .21)], lambda i, j: 'ruby' if i else 'rubd', None, 'ruby'); hull('pup', [E(u, v, o) for u, v in ((0, .20), (0, -.20), (.05, .06), (-.05, .06), (.05, -.06), (-.05, -.06)) for o in (.12, .235)], 0)
# ================= мантия =================
part('mantle', (0, .6, 8.3), None); M_ = 22
def msec(j):
    t = j / M_; a = math.radians(96 + 168 * t); U = V((S(a), -C(a), 0)); L = -.4 + .9 * abs(t - .5) * 2 + .30 * S(t * 16); W = lambda q: 1 + .10 * q * S(t * math.tau * 4.5)
    rows = [(8.75, 1.35, 1.0), (8.1, 1.75, 1.0), (6.9, 1.85, 1.0), (5.4, 2.05, 1.0), (3.9, 3.0, 1.0), (2.3, 4.2, 1.0), (L + .7, 5.15, 1), (L, 5.75, 1)]; out = []
    for i, (z, r, _) in enumerate(rows): out.append(V((U.x * r * W(i / 7), U.y * r * (.75 if i < 3 else .9 if i < 4 else 1) * W(i / 7), z)))
    inn = [p - U * (.30 if i else .2) + V((0, 0, .12 if i == 7 else 0)) for i, p in list(enumerate(out))[::-1] if i in (7, 5, 3, 1, 0)]; return out + inn
sheet(msec, M_, lambda i, j: ('amber', 'deep', 'deep', 'burnt' if i % 5 < 2 else 'deep', 'deep', 'amber' if i % 4 else 'deep', 'honey', 'honey')[j] if j < 8 else 'burnt', False)
for j in range(1, M_, 2): p = msec(j)[7]; drp(p - V((p.x, p.y, 0)).normalized() * .12 + V((0, 0, .06)), rn.uniform(.5, 1.0), rn.uniform(.11, .17), j)
for j, i, L in ((4, 3, 1.4), (9, 2, 1.8), (13, 3, 1.5), (18, 2, 1.3), (7, 4, 1.2), (15, 4, 1.4)): p = msec(j)[i]; U = V((p.x, p.y, 0)).normalized(); q = msec(j)[i + 1]; d = (q - p).normalized(); worm(['amber', 'honey', 'amber', 'honey'], [p - U * .1, p + U * .05 + d * .3, p + U * .06 + d * L * .6, p + U * .10 + d * L * .85, p + U * .02 + d * L], [.24, .17, .12, .20, .06], 6, .05, j)
# ================= торс =================
part('torso', (0, 0, 5.6)); bands([((0, 0, 5.2), 1.30, 1.10), ((0, 0, 5.55), 1.12, .92), ((0, -.02, 6.0), 1.14, .90), ((0, -.10, 6.7), 1.42, 1.06), ((0, -.14, 7.35), 1.72, 1.16), ((0, -.08, 7.95), 1.95, 1.06), ((0, 0, 8.45), 1.62, .90), ((0, .03, 8.8), .92, .74), ((0, .02, 9.1), .58, .56), ((0, 0, 9.5), .50, .50), ((0, 0, 9.85), .52, .52)], ['burnt', 'amber', 'amber', 'honey', 'amber', 'amber', 'honey', 'amber', 'burnt', 'burnt'], 16, .025, 5)
bands([((0, 0, 5.32), 1.22, 1.02), ((0, 0, 5.38), 1.34, 1.12), ((0, 0, 5.70), 1.26, 1.04), ((0, 0, 5.76), 1.14, .93)], ['gold'] * 3, 16, 0, caps=(False, False))
for a in (-.9, -.3, .3, .9): drp((S(a) * 1.62, -C(a) * 1.12 - .06, 7.35 - abs(a) * .1), rn.uniform(.6, 1.0), .12, 3)
# вырез-воротник из потёков
for i in range(18): a = i / 18 * math.tau; worm(['honey', 'amber'], [(S(a) * .72, -C(a) * .66, 9.02), (S(a) * 1.15, -C(a) * .86 - .05, 8.74), (S(a) * 1.52, -C(a) * 1.0 - .08, 8.38 - .12 * (i % 3))], [.18, .22, .12], 6, .05, i)
# окно сердца
HC_ = V((0, -1.24, 6.9)); RG = lambda r, y, n=18: [V((S(i / n * math.tau) * r, y, 6.9 + C(i / n * math.tau) * r)) for i in range(n)]
skin([RG(1.05, -.80), RG(1.10, -1.22), RG(1.0, -1.42), RG(.84, -1.46), RG(.70, -1.36), RG(.66, -1.12)], lambda i, j: ('burnt', 'deep', 'amber' if j % 3 else 'honey', 'deep', 'dark')[i], None, 'dark')
for i, (a, L) in enumerate(((2.6, .5), (3.0, .9), (3.4, 1.2), (3.8, .6))): drp((S(a) * 1.0, -1.34, 6.9 + C(a) * 1.0 + .1), L, .13, i)
part('heart', (0, -1.30, 6.9), 'torso')
for s in (1, -1): hull('hrt', [(0, -1.16, 6.36), (0, -1.46, 6.50), (0, -1.60, 6.92), (0, -1.44, 7.12), (s * .22, -1.56, 7.06), (s * .34, -1.44, 7.30), (s * .52, -1.36, 7.12), (s * .54, -1.34, 6.88), (s * .30, -1.46, 6.62), (s * .3, -1.2, 6.9), (0, -1.18, 7.0)], 0); hull('hr2', [(s * .10, -1.585, 6.96), (s * .24, -1.57, 7.06), (s * .36, -1.50, 7.02), (s * .20, -1.565, 6.82), (s * .22, -1.45, 6.95)], 0)
# рукава-фонарики: наплыв, сахар, потёки
for nm, s in (('L', 1), ('R', -1)):
    part('slv' + nm, (s * 2.2, 0, 8.1), 'torso'); c = V((s * 2.25, 0, 8.02)); gblob(lambda p, d: 'honey' if d.z > .35 else 'burnt' if d.z < -.45 else 'amber', c, (1.02, .98, .86), 14, 8, lambda a, e: 1 + .05 * S(a * 5) * C(e), .03, 20)
    for i in range(11): a = i / 11 * math.tau; drp((c.x + S(a) * .92, c.y - C(a) * .88, 7.74 - .06 * (i % 2)), rn.uniform(.5, 1.15), rn.uniform(.12, .18), i)
    for i, (dx, dy, dz, L) in enumerate(((.15, -.25, .74, .55), (.55, .05, .62, .5), (-.25, .05, .80, .42), (.15, .40, .66, .45), (.48, -.52, .45, .4), (-.15, -.55, .58, .38))): cluster('sug', c + V((s * dx, dy, dz)), (s * dx * .7, dy * .7, 1), L, .23, 4, 30 + i, .9)
part('rage', (0, 0, 8.3), 'torso')      # кристаллы ярости: в игре вырастают из плеч
for s in (1, -1):
    for i, (dx, dy, L, r, tx, ty) in enumerate(((1.9, .05, 2.6, .30, .35, .1), (2.45, -.1, 2.1, .27, .7, -.12), (2.95, .1, 1.5, .24, 1.1, .1), (1.5, .3, 1.6, .22, .1, .35), (2.3, .5, 1.5, .22, .5, .6), (2.1, -.55, 1.3, .2, .4, -.5))): crystal(('pink', 'pin2', 'pin3')[i % 3], (s * dx, dy, 8.35 - abs(dx - 2) * .25), (s * tx, ty, 1), L, r, i + 3)
# ================= голова: узкая маска =================
HZ = 10.62; part('head', (0, 0, 10.45)); Nh = 18
PROF = [(1.22, .30, .42, 0), (1.05, .54, .66, 0), (.75, .68, .80, 0), (.40, .72, .86, -.01), (.10, .71, .86, -.02), (-.18, .67, .82, -.03), (-.45, .58, .76, -.05), (-.72, .46, .66, -.09), (-.94, .32, .50, -.15), (-1.06, .17, .30, -.22)]
HR = []
for (z, rx, ry, oy) in PROF:
    row = []
    for i in range(Nh):
        a = i / Nh * math.tau; x, y = S(a) * rx, -C(a) * ry + oy
        if C(a) > .3:
            y -= .10 * math.exp(-(x / .16) ** 2 - ((z + .22) / .34) ** 2); y += .16 * math.exp(-((abs(x) - .32) / .18) ** 2 - ((z - .10) / .16) ** 2); y -= .07 * math.exp(-((abs(x) - .42) / .16) ** 2 - ((z + .20) / .16) ** 2)
        row.append(V((x, y, HZ + z)))
    HR.append(row)
skin(HR[::-1], lambda i, j: 'honey' if j in (0, 17, 1, 16) and i > 2 else 'amber', 'amber', 'deep')
# брови-надбровья, нос, скулы, подбородок
for s in (1, -1):
    hull('honey', [(s * x, y, HZ + z) for x, y, z in ((.04, -.90, .22), (.06, -.93, .31), (.30, -.88, .36), (.56, -.66, .47), (.54, -.64, .37), (.28, -.86, .25), (.3, -.6, .34), (.06, -.7, .28))], .012); hull('amber', [(s * x, y, HZ + z) for x, y, z in ((.30, -.80, -.14), (.50, -.66, -.06), (.58, -.52, -.12), (.46, -.62, -.38), (.28, -.74, -.40), (.40, -.40, -.2))], .012)
hull('honey', [(x, y, HZ + z) for x, y, z in ((-.055, -.92, .24), (.055, -.92, .24), (0, -1.0, .10), (-.05, -.98, -.16), (.05, -.98, -.16), (0, -1.10, -.22), (-.13, -.90, -.28), (.13, -.90, -.28), (0, -1.0, -.31), (0, -.7, -.1))], .010)
hull('honey', [(x, y, HZ + z) for x, y, z in ((-.16, -.72, -.80), (.16, -.72, -.80), (-.12, -.74, -.98), (.12, -.74, -.98), (0, -.80, -.92), (0, -.66, -1.14), (-.1, -.5, -1.02), (.1, -.5, -1.02))], .012)
for x, L, r in ((-.17, .55, .065), (.02, .75, .075), (.19, .45, .06)): drp((x, -.66, HZ - 1.0), L, r, 3)
part('eyeA', (0, -.82, HZ + .10), 'head')
for s in (1, -1): hull('eye', [(s * x, y, HZ + z) for x, y, z in ((.10, -.86, .06), (.20, -.85, .155), (.38, -.79, .20), (.54, -.68, .24), (.42, -.75, .08), (.24, -.83, .02), (.32, -.6, .11))], 0)
part('eyeB', (0, -.82, HZ + .10), 'head')
for s in (1, -1): hull('eye', [(s * x, y, HZ + z) for x, y, z in ((.06, -.88, .07), (.14, -.88, .16), (.36, -.82, .25), (.60, -.66, .36), (.50, -.74, .10), (.26, -.85, -.03), (.32, -.6, .12))], 0)
part('mouA', (0, -.88, HZ - .52), 'head')
for q, zc, h in ((1, -.49, .045), (-1, -.585, .05)): hull('burnt' if q > 0 else 'deep', [(s * x, y, HZ + zc + z) for s in (1, -1) for x, y, z in ((0, -.90, q * h * .8), (.08, -.89, q * h), (.22, -.79, -q * .02 - .012), (0, -.89, -q * .045), (.12, -.86, -q * .04), (0, -.7, 0))], .006)
part('mouB', (0, -.85, HZ - .62), 'head'); ov = lambda rx, rz, y, n=14: [V((S(i / n * math.tau) * rx, y + .10 * abs(S(i / n * math.tau)) ** 2 * (1 if rx > .3 else 0), HZ - .68 + C(i / n * math.tau) * rz * (1.0 if C(i / n * math.tau) > 0 else 1.18))) for i in range(n)]
skin([ov(.50, .52, -.46), ov(.52, .56, -.84), ov(.46, .52, -.98), ov(.39, .46, -.93), ov(.28, .36, -.62)], lambda i, j: ('amber', 'honey', 'amber', 'dark')[i], None, 'dark')
for i in range(10): a = (i + .5) / 10 * math.tau; u, v = S(a) * .43, C(a) * (.49 if C(a) > 0 else .58); p = V((u, -.95 + .06 * abs(S(a)), HZ - .68 + v)); worm('sug', [p, p + V((-u * .18, -.06, -v * .18)), p + V((-u * .48, -.02, -v * (.50 if C(a) ** 2 > .4 else .30)))], [.095, .075, .008], 5, 0, i)
for i, (x, L) in enumerate(((-.26, .5), (.08, .7), (.28, .4))): drp((x, -.88, HZ - 1.24 + abs(x) * .55), L, .06, i)
# причёска: чёлка-шапка и тяжёлые пряди, каждая — узел
part('hair', (0, 0, HZ + .8), 'head'); gblob(lambda p, d: None if d.z < -.05 else 'amber', (0, .10, HZ + .55), (.92, .96, .82), 16, 8, None, .02, 9)
for s in (1, -1): petal('honey', [(s * .06, -.78, HZ + 1.16), (s * .40, -.86, HZ + .86), (s * .72, -.62, HZ + .48), (s * .86, -.46, HZ + .16)], [.34, .42, .40, .22], [.10, .13, .12, .06], 'burnt', (s * .6, -.8, .5))
ST = []
for s in (1, -1):
    for k, (a, sp, zl, w) in enumerate(((64, 1.18, -.98, .46), (84, 1.34, -1.06, .50), (106, 1.36, -1.04, .50), (128, 1.28, -1.0, .50), (150, 1.20, -1.02, .48))): ST.append((s * math.radians(a), sp, zl, w))
for k, (a, sp, zl, w) in enumerate(ST + [(math.pi, 1.16, -1.05, .52)]):
    U = V((S(a), -C(a), 0)); T_ = V((C(a), S(a), 0)); part('hair%d' % k, U * .78 + V((0, .08, HZ + .55)), 'head'); P = [U * .60 + V((0, .08, HZ + .95)), U * .92 + V((0, .08, HZ + .50)), U * 1.04 + V((0, .08, HZ)), U * sp + V((0, .10, HZ - .55)), U * (sp + .06) + V((0, .10, HZ + zl))]; petal('honey' if k % 2 else 'amber', P, [.30, w, w * 1.06, w * 1.02, w * .80], [.10, .16, .18, .17, .10], 'burnt', U)
    drp(P[-1] - U * .04 + V((0, 0, .08)), rn.uniform(.4, .9), .10, k); drp(P[-1] + T_ * w * .24 - U * .05 + V((0, 0, .12)), rn.uniform(.25, .5), .07, k + 5)
part('hairB', (0, .9, HZ - .2), 'head')      # длинные струи сзади
for i in range(7): x = (i - 3) * .24; worm(['amber', 'honey', 'amber', 'honey'], [(x, .88, HZ + .2), (x * 1.1, 1.14, HZ - .6), (x * 1.15, 1.22, HZ - 1.4), (x * 1.1, 1.26, HZ - 1.9 - .5 * ((i * 5) % 3)), (x * 1.1, 1.24, HZ - 2.2 - .5 * ((i * 5) % 3))], [.16, .14, .10, .15, .03], 6, .05, i)
# веер за головой и корона
part('fan', (0, .45, HZ + .7), 'head')
for i in range(11):
    t = (i - 5) / 5; a = t * 1.45; d = V((S(a), .22, C(a) * .92 + .10)); b = V((S(a) * .35, .48, HZ + .55)); L = 1.55 + .12 * C(a); petal('deep' if i % 2 else 'burnt', [b, b + d * L * .4, b + d * L * .78, b + d * L], [.26, .50, .42, .10], [.06, .08, .06, .03], 'burnt', (0, -1, .1)); ball('gold', b + d * (L + .02), .115, 1)
part('crown', (0, .02, HZ + 1.0), 'head'); bands([((0, .02, HZ + .86), .86, .86), ((0, .02, HZ + .88), .93, .93), ((0, .02, HZ + 1.16), .96, .96), ((0, .02, HZ + 1.20), .88, .88)], ['gold'] * 3, 16, 0, caps=(False, False)); skin([[V((S(i / 16 * math.tau) * .88, .02 - C(i / 16 * math.tau) * .88, HZ + 1.20)) for i in range(16)], [V((S(i / 16 * math.tau) * .80, .02 - C(i / 16 * math.tau) * .80, HZ + 1.02)) for i in range(16)]], lambda i, j: 'gold', None, 'burnt')
for i in range(9):
    a = i / 9 * math.tau; U = V((S(a), -C(a), 0)); h = .95 if i == 0 else .72 if i % 2 else .56; b = U * .92 + V((0, .02, HZ + 1.10)); T_ = V((C(a), S(a), 0)); hull('gold', [b + T_ * q + U * o for q in (-.20, .20) for o in (-.06, .05)] + [b + U * .12 + T_ * q + V((0, 0, h)) for q in (-.035, .035)] + [b + U * .05 + V((0, 0, h * .9))], .012); ball('gold', b + U * .13 + V((0, 0, h + .05)), .085, 1); c = U * .955 + V((0, .02, HZ + 1.02)); hull('pink' if i % 2 == 0 else 'pin3', [c + T_ * (p * .08) + V((0, 0, q * .10)) + U * o for p, q, o in ((0, 1.2, 0), (1, 0, 0), (-1, 0, 0), (0, -1.2, 0), (.5, .3, .055), (-.5, .3, .055), (0, -.5, .055), (0, 0, -.08))], 0)
c = V((0, -.94, HZ + 1.24)); hull('pink', [c + V((p, o, q)) for p, q, o in ((0, .26, 0), (.13, 0, 0), (-.13, 0, 0), (0, -.24, 0), (.06, .05, -.09), (-.06, .05, -.09), (0, -.09, -.09), (0, 0, .12))], 0)
part('rcr', (0, .02, HZ + 1.1), 'crown')
for i, (a, L, r) in enumerate(((0, 1.5, .17), (.6, 1.2, .15), (-.6, 1.2, .15), (1.25, 1.0, .14), (-1.25, 1.0, .14), (2.2, .9, .14), (-2.2, .9, .14))): U = V((S(a), -C(a), 0)); crystal(('pink', 'pin2', 'pin3')[i % 3], U * .62 + V((0, .02, HZ + 1.0)), U * .22 + V((0, 0, 1)), L, r, i + 20)
# ================= руки =================
for nm, s in (('L', 1), ('R', -1)):
    sh, el, hd = V((s * 2.45, 0, 8.1)), V((s * 2.45, 0, 5.1)), V((s * 2.45, 0, 2.2)); part('arm' + nm, sh); ball('amber', sh, .60, 2); worm(['amber', 'burnt', 'amber', 'amber', 'burnt', 'amber'], [sh + V((0, 0, .1)), sh + V((0, 0, -.5)), sh + V((0, 0, -1.1)), sh + V((s * .04, 0, -1.8)), sh + V((s * .02, 0, -2.5)), el], [.52, .56, .52, .50, .52, .46], 10, .05, 4)
    for i, z in enumerate((-1.0, -1.7, -2.2)): drp(sh + V((rn.uniform(-.2, .2), .25 * (1 if i % 2 else -1), z - .25)), rn.uniform(.5, .9), .11, i)
    part('fore' + nm, el, 'arm' + nm); ball('honey', el, .54, 2); worm(['amber', 'honey', 'amber', 'honey', 'amber', 'burnt'], [el + V((0, 0, .05)), el + V((0, 0, -.5)), el + V((s * .06, 0, -1.2)), el + V((s * .06, 0, -1.9)), el + V((0, 0, -2.5)), hd + V((0, 0, .05))], [.46, .76, .98, .94, .74, .58], 10, .05, 6)
    for k in range(5): a = k / 5 * math.tau + .4; U = V((S(a), -C(a), 0)); drp(el + U * .84 + V((s * .05, 0, -1.55 - .25 * (k % 2))), rn.uniform(.6, 1.1), .13, k)
    cluster('sug', el + V((s * .80, -.18, -.9)), (s, -.2, .4), .40, .18, 4, 70); worm(['gold', 'gold', 'gold'], [hd + V((0, 0, .62)), hd + V((0, 0, .58)), hd + V((0, 0, .36)), hd + V((0, 0, .32))], [.62, .74, .70, .56], 12)
    part('hand' + nm, hd, 'fore' + nm); ball('amber', hd, .46, 2); hull('amber', [hd + V((s * x, y, z)) for x, y, z in ((-.30, -.30, .05), (.28, -.28, .05), (-.28, .30, .05), (.26, .30, .05), (-.22, -.62, -.95), (.24, -.60, -.95), (-.24, .58, -.98), (.22, .60, -.95), (.40, -.42, -.55), (.40, .42, -.55), (-.34, -.40, -.5), (-.34, .42, -.5))], .06); hull('honey', [hd + V((s * x, y, z)) for x, y, z in ((.30, -.24, -.02), (.30, .24, -.02), (.46, -.36, -.50), (.46, .36, -.50), (.34, -.42, -.88), (.34, .44, -.88), (.1, 0, -.5))], .04)
    for i in range(4):
        y = -.46 + i * .31; b = hd + V((s * .02, y, -.90)); L = (1.45, 1.75, 1.7, 1.35)[i]; part('f%d%s' % (i, nm), b, 'hand' + nm); P = [b + V((0, 0, .12)), b + V((s * .10, y * .10, -.10)), b + V((s * .16, y * .22, -L * .34)), b + V((s * .12, y * .32, -L * .52)), b + V((s * .0, y * .40, -L * .72))]; worm(['amber', 'honey', 'amber', 'honey'], P, [.18, .22, .19, .20, .145], 7, .05, i); worm(['burnt', 'spike', 'spike'], [P[-1] + V((s * .015, 0, .14)), P[-1] + V((0, 0, .02)), P[-1] + V((-s * .06, 0, -.26)), P[-1] + V((-s * .24, 0, -.62))], [.15, .155, .11, .008], 6, .04, i)
    b = hd + V((-s * .05, -.45, -.35)); part('f4' + nm, b, 'hand' + nm); P = [b + V((0, .12, .08)), b + V((-s * .05, -.16, -.15)), b + V((-s * .16, -.36, -.50)), b + V((-s * .30, -.40, -.85))]; worm(['amber', 'honey', 'amber'], P, [.20, .22, .19, .14], 7, .05, 8); worm(['burnt', 'spike', 'spike'], [P[-1] + V((s * .04, 0, .12)), P[-1], P[-1] + V((-s * .10, .02, -.22)), P[-1] + V((-s * .26, .06, -.48))], [.145, .15, .10, .008], 6, .04, 9)
def grow(names, c, k):      # увеличить ветку вокруг точки
    M4 = Matrix.Translation(V(c)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-V(c))
    for n, Pn in X.PARTS.items():
        if names(n): bmesh.ops.transform(Pn['bm'], matrix=M4, verts=Pn['bm'].verts); Pn['pivot'] = M4 @ Pn['pivot']
grow(lambda n: n in ('head', 'eyeA', 'eyeB', 'mouA', 'mouB', 'fan', 'crown', 'rcr') or n.startswith('hair'), (0, 0, 9.7), 1.16)
for nm, sx in (('L', 2.45), ('R', -2.45)): grow(lambda n: n == 'hand' + nm or (n[0] == 'f' and len(n) == 3 and n[1].isdigit() and n[2] == nm), (sx, 0, 2.25), 1.42); grow(lambda n: n == 'fore' + nm, (sx, 0, 5.1), 1.0)
finish(os.path.join(OUT, 'queen.glb'), None, aoD=3.2)
# ---- рендер: спокойная и в ярости, руки разведены
sc = bpy.context.scene; ML.preview(); O = bpy.data.objects; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 900
w_ = bpy.data.worlds.new('w'); bg = next(x for x in w_.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .19, .22, 1); bg.inputs[1].default_value = .9; sc.world = w_
for e, en, col in (((50, 0, 30), 3.0, (1, .95, .88)), ((70, 0, -120), 1.8, (.75, .75, 1)), ((25, 0, 170), 1.0, (1, .85, .75))):
    li = bpy.data.lights.new('s', 'SUN'); li.energy = en; li.color = col; lo = bpy.data.objects.new('s', li); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 400
def shot(nm, az, el, c, sz): c = V(c); a, e = math.radians(az), math.radians(el); cam.location = c + V((S(a) * C(e), -C(a) * C(e), S(e))) * 60; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.ortho_scale = sz; sc.render.filepath = os.path.join(OUT, 'queen_%s.png' % nm); bpy.ops.render.render(write_still=True)
def pose(rage):
    for n in ('eyeA', 'mouA'): O[n].hide_render = rage
    for n in ('eyeB', 'mouB', 'rage', 'rcr'): O[n].hide_render = not rage
    for n, s in (('L', 1), ('R', -1)): O['arm' + n].rotation_euler = (-.10 if not rage else -.5, -s * (.42 if not rage else .75), 0); O['fore' + n].rotation_euler = (-.30 if not rage else -.75, s * .22, 0); O['hand' + n].rotation_euler = (.0, s * .1, 0)
pose(False); M_ = (0, 0, 5.7)
for nm, az in (('34', 35), ('front', 0), ('side', 90), ('back', 205)): shot(nm, az, 5, M_, 17.2)
shot('head', 14, 4, (0, 0, 10.8), 5.8); shot('hand', 40, 8, (3.6, -.6, 2.2), 6.4); pose(True); shot('rage', 14, 4, (0, 0, 10.2), 6.6); shot('rage2', 22, 5, M_, 17.2)
