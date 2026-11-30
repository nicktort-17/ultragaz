# Грязнулька (kind 'beach', взрослая, 28 лет). Лист — pipeline/beach/ref/sheet-01.png.
# Координаты в метрах: Z вверх, лицо в −Y, левая сторона +X; строится в масштабе K, в игре корень 1/K.
# Кости названы как суставы рига (hips, spine, neck, head, hairC, back, back2, lockL/R, lSh…rKn, пальцы lF0..lF4);
# позы GPOSE ложатся как раньше. Часть «body:имя» — мягкие веса w_<имя>, остальные части жёстко сидят на кости до «:».
# Лица — отдельные меши face_scared|happy|wink|blink (в игре виден один), всё остальное — один меш girl.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exch_lib as X
import mob_lib as ML
from mob_lib import *
TEX, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
reset('beach', TEX); ML.DENS = 200; ML.AOF = .62; WARM.update(('skn', 'sknd', 'hr', 'hrd', 'leo', 'foam')); glv(iris='#2f9c84')
C, S = math.cos, math.sin; K = 4.0; U = .05; rn = random.Random(4)
k3 = lambda p: V(p) * K
def W(col, pts, rad, n=6, **kw): worm(col, [k3(p) for p in pts], [r * K for r in rad] if isinstance(rad, (list, tuple)) else rad * K, n, **kw)
def H(col, pts, bev=.0, sx=0): hull(col, [k3(p) for p in pts], bev * K, sx=sx)
def SK(rings, colf, a=None, b=None, close=True): skin([[k3(p) for p in r] for r in rings], colf, a, b, close)
def T(c, R, r, n=14, m=5, rot=(0, 0, 0)): torus('gold', k3(c), R * K, r * K, n, m, rot)
def Bx(col, c, sz, rot=(0, 0, 0), bev=.004, taper=None): box(col, k3(c), k3(sz), rot, bev * K, taper)
def PT(n): part(n, (0, 0, 0))
def ring(z, rx, f, b, cx=0, cy=0, n=14, pw=1.0):
    """кольцо: f — вперёд (−Y), b — назад"""
    out = []
    for i in range(n):
        a = (i + .5) / n * math.tau; s, c = S(a), -C(a); out.append((cx + math.copysign(abs(s) ** pw, s) * rx, cy + c * (f if c < 0 else b), z))
    return out


# ---------------- скелет
J = {'hips': (None, (0, 0, .93 + U)), 'spine': ('hips', (0, 0, 1.02 + U)), 'neck': ('spine', (0, 0, 1.415 + U)), 'head': ('neck', (0, 0, 1.485 + U)), 'hairC': ('head', (0, 0, 1.58 + U)), 'back': ('hairC', (0, .10, 1.56 + U)), 'back2': ('back', (0, .13, 1.33 + U)), 'lockL': ('hairC', (.095, -.03, 1.56 + U)), 'lockR': ('hairC', (-.095, -.03, 1.56 + U))}
HX, SX = .09, .175
for s, n in ((1, 'l'), (-1, 'r')):
    J.update({n + 'Hip': ('hips', (s * HX, 0, .90 + U)), n + 'Kn': (n + 'Hip', (s * HX, 0, .49 + U)), n + 'Sh': ('spine', (s * SX, 0, 1.36 + U)), n + 'El': (n + 'Sh', (s * SX, 0, 1.08 + U)), n + 'Wr': (n + 'El', (s * SX, 0, .825 + U))})
    for k in range(4): J['%sF%d' % (n, k)] = (n + 'Wr', (s * SX + (k - 1.5) * .0175 * s, 0, .755 + U))
    J[n + 'F4'] = (n + 'Wr', (s * (SX + .0), -.028, .795 + U))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))


def w_torso(p):
    z = p.z - U; sp, nk = ss(.97, 1.07, z), ss(1.39, 1.46, z); w = {'hips': 1 - sp, 'spine': sp * (1 - nk), 'neck': sp * nk}
    lg = ss(.92, .84, z) * .55; sd = .5 + .5 * max(-1, min(1, p.x / .05)); return {'lHip': lg * sd, 'rHip': lg * (1 - sd), **{k: v * (1 - lg) for k, v in w.items()}}


def w_leg(p): n = 'l' if p.x > 0 else 'r'; z = p.z - U; k = ss(.55, .43, z); t = ss(.80, .96, z) * .8; return {n + 'Kn': k, n + 'Hip': (1 - k) * (1 - t), 'hips': (1 - k) * t}
def w_arm(p): n = 'l' if p.x > 0 else 'r'; z = p.z - U; e = ss(1.12, 1.04, z); t = ss(1.35, 1.40, z) * .6; return {n + 'El': e, n + 'Sh': (1 - e) * (1 - t), 'spine': (1 - e) * t}


def w_shorts(p): z = p.z - U; sd = .5 + .5 * max(-1, min(1, p.x / .03)); t = ss(.94, .82, z) * .85; return {'hips': 1 - t, 'lHip': t * sd, 'rHip': t * (1 - sd)}
def w_shirt(p): z = p.z - U; t = ss(1.0, 1.12, z); a = ss(.13, .19, abs(p.x)) * ss(1.12, 1.2, z) * .75; n = 'l' if p.x > 0 else 'r'; return {n + 'Sh': a, 'hips': (1 - t) * .5 * (1 - a), 'spine': (t + (1 - t) * .5) * (1 - a)}
def w_sleeve(p): n = 'l' if p.x > 0 else 'r'; return {n + 'Sh': .85, 'spine': .15}
def w_hair(p): z = p.z - U; b = ss(1.56, 1.40, z); c = ss(1.36, 1.22, z); return {'hairC': 1 - b, 'back': b * (1 - c), 'back2': b * c}
def w_lock(p): n = 'lockL' if p.x > 0 else 'lockR'; t = ss(1.60, 1.50, p.z - U); return {n: t, 'hairC': 1 - t}


# ---------------- торс
PT('body:torso'); Z = lambda z: z + U
TR = [(.845, .150, .095, .115), (.885, .168, .105, .132), (.93, .166, .102, .128), (.98, .143, .090, .098), (1.03, .112, .080, .076), (1.075, .100, .075, .070), (1.13, .108, .078, .075), (1.19, .126, .086, .082), (1.25, .138, .090, .088), (1.30, .146, .084, .088), (1.345, .150, .070, .080), (1.375, .122, .058, .068), (1.395, .078, .048, .056), (1.42, .052, .046, .050)]
SK([ring(Z(z), rx, f, b, n=16) for z, rx, f, b in TR] + [ring(Z(1.50), .046, .046, .046, cy=-.004, n=16), ring(Z(1.54), .046, .046, .046, cy=-.006, n=16)], lambda i, j: 'sknd' if i == 14 and j in (6, 7, 8, 9) else 'skn', 'skn', 'skn')
for s in (1, -1): H('skn', [(s * .012, -.048, Z(1.392)), (s * .10, -.066, Z(1.385)), (s * .10, -.052, Z(1.372)), (s * .02, -.056, Z(1.378)), (s * .10, -.03, Z(1.40))], 0)
# грудь и бандо: гранёные чаши одним телом с тканью, кольцо посередине
for s in (1, -1):
    c = V((s * .064, -.066, Z(1.262))); rg = []
    for dy, kx, kz in ((.05, 1.10, 1.06), (.0, 1.12, 1.10), (-.030, 1.0, 1.0), (-.052, .74, .74), (-.064, .34, .34)): rg.append([(c.x + S(a) * .064 * kx, c.y + dy, c.z - .004 * (1 - kx) + C(a) * .064 * kz) for a in [(i + .5) / 12 * math.tau for i in range(12)]])
    SK(rg, lambda i, j: 'skn' if j in (11, 0, 10, 1) and i < 2 else 'pnk2' if j in (5, 6) else 'pink', None, 'pink')
SK([ring(Z(1.222), .1365, .094, .094, n=16), ring(Z(1.226), .141, .099, .099, n=16), ring(Z(1.262), .148, .100, .100, n=16), ring(Z(1.288), .1495, .097, .097, n=16), ring(Z(1.293), .143, .086, .090, n=16)], lambda i, j: 'pnk2' if i in (0, 3) else 'pink')
for s in (1, -1): H('pnk2', [(s * .008, -.126, Z(1.268)), (s * .045, -.129, Z(1.278)), (s * .045, -.129, Z(1.246)), (s * .008, -.126, Z(1.254)), (s * .02, -.10, Z(1.262))], .001); W('pink', [(s * .085, -.102, Z(1.315)), (s * .10, -.085, Z(1.36)), (s * .088, -.02, Z(1.405)), (s * .05, .04, Z(1.43))], .0055, 5)
T((0, -.128, Z(1.261)), .016, .0055, 12, 6, (90, 0, 0))
H('sknd', [(0, -.0805, Z(1.052)), (.0035, -.0805, Z(1.060)), (0, -.0805, Z(1.070)), (-.0035, -.0805, Z(1.060)), (0, -.07, Z(1.06))], 0)
# ---------------- шорты, ремень-цепь, бахрома
PT('body:shorts')
SR = [(.838, .168, .108, .128), (.885, .184, .118, .143), (.93, .179, .114, .138), (.968, .158, .100, .114), (.972, .161, .103, .117), (.998, .149, .097, .103), (1.0, .141, .090, .096)]
SK([ring(Z(z), rx, f, b, n=18) for z, rx, f, b in SR], lambda i, j: 'dend' if i in (3, 4) else 'den', 'den')
for s in (1, -1):
    n_ = 12; LG = lambda z, k: [(s * .0875 + S((i + .5) / n_ * math.tau) * .096 * k, .006 - C((i + .5) / n_ * math.tau) * (.112 if C((i + .5) / n_ * math.tau) > 0 else .130) * k, Z(z)) for i in range(n_)]
    SK([LG(.90, .90), LG(.862, 1.0), LG(.826, 1.02), LG(.806, 1.035), LG(.806, .92)], lambda i, j: 'dend' if i in (2, 3) else 'den')
    for i in range(22): a = (i + rn.uniform(-.3, .3)) / 22 * math.tau; r = 1.04; x, y = s * .0875 + S(a) * .096 * r * .97, .006 - C(a) * (.112 if C(a) > 0 else .130) * r * .97; W('foam', [(x, y, Z(.812)), (x + rn.uniform(-.004, .004), y, Z(.800 - rn.uniform(.004, .022)))], [.0065, .0022], 4)
    H('dend', [(s * x, y, Z(z)) for x, y, z in ((.035, .141, .925), (.100, .124, .93), (.098, .128, .862), (.066, .143, .848), (.034, .144, .868), (.06, .11, .89))], .002)
    H('dend', [(s * x, y, Z(z)) for x, y, z in ((.075, -.106, .962), (.13, -.066, .962), (.140, -.066, .925), (.098, -.100, .935), (.10, -.06, .94))], .002); ball('gold', k3((s * .082, -.1075, Z(.957))), .004 * K, 1)
Bx('dend', (0, -.112, Z(.925)), (.022, .012, .09), (4, 0, 0), .002); cyl('gold', k3((0, -.098, Z(.986))), k3((0, -.112, Z(.986))), .009 * K, .008 * K, 8)
for a in (.55, -.55, 1.5, -1.5, 2.5, -2.5): x, y = S(a) * .158, -C(a) * (.104 if C(a) > 0 else .115); Bx('dend', (x, y, Z(.985)), (.014, .014, .038), (0, 0, math.degrees(a)), .002)
chain('gold', [k3((S(a) * .176, -C(a) * (.120 if C(a) > 0 else .134), Z(.968 - .020 * max(0, C(a)) ** 2))) for a in [i / 28 * math.tau for i in range(29)]], .020 * K, .0068 * K)
W('gold', [(.06, -.116, Z(.955)), (.075, -.122, Z(.915)), (.09, -.118, Z(.885)), (.115, -.104, Z(.905)), (.135, -.088, Z(.955))], .0045, 5)
# татуировка-крышка на боку
PT('spine:tat'); tc = V((-.098, -.076, Z(1.018)))
# ---------------- ноги и босоножки
PT('body:leg')
for s in (1, -1):
    LR = [(.90, .070, .080, .100, 0, .004), (.84, .084, .094, .110, 0, .004), (.77, .087, .098, .104, .002, .0), (.68, .078, .090, .088, .003, -.004), (.58, .058, .070, .066, .001, -.004), (.53, .052, .064, .054, .001, -.004), (.49, .050, .066, .050, 0, -.002), (.45, .047, .054, .054, 0, .002), (.40, .057, .048, .074, .005, .008), (.34, .058, .046, .078, .005, .010), (.27, .046, .041, .060, .002, .010), (.19, .034, .036, .040, 0, .010), (.12, .029, .034, .034, 0, .010), (.085, .030, .036, .036, 0, .010)]
    SK([ring(Z(z), rx, f, b, s * (HX + dx), dy, 10) for z, rx, f, b, dx, dy in LR], lambda i, j: 'sknd' if i in (6, 7) and j in (4, 5) else 'skn', 'skn', 'skn')
    H('skn', [(s * HX + x, y, Z(z)) for x, y, z in ((-.022, -.062, .515), (.022, -.062, .515), (-.026, -.067, .49), (.026, -.067, .49), (0, -.071, .50), (-.016, -.06, .462), (.016, -.06, .462), (0, -.03, .49))], 0)
for s, n in ((1, 'l'), (-1, 'r')):
    PT(n + 'Kn:foot'); x0 = s * HX; bz = Z(.03)
    H('skn', [(x0 + x, y, z) for x, y, z in ((-.026, .046, bz), (.026, .046, bz), (-.028, .040, bz + .05), (.028, .040, bz + .05), (-.028, -.02, bz + .075), (.028, -.02, bz + .075), (-.034, -.12, bz + .022), (.036, -.11, bz + .022), (-.036, -.13, bz - .012), (.038, -.12, bz - .012), (-.02, -.05, bz + .058), (.022, -.05, bz + .056), (0, .056, bz + .02))], .004)
    for k in range(5): tx = x0 + s * (-.028 + k * .0145); ty = -.134 - (.012 - .006 * k if k else .016); r = .0105 if k == 0 else .0078; W('skn', [(tx, -.11, bz + .004), (tx, ty, bz - .003), (tx, ty - .008, bz - .007)], [r, r, r * .6], 6); H('pink', [(tx + a * r * .6, ty - b, bz + .0035 - b * .4) for a in (1, -1) for b in (.001, .009)] + [(tx, ty - .004, bz - .001)], 0)
    H('plas', [(x0 + x, y, z) for x, y, z in ((-.042, -.158, 0), (.044, -.148, 0), (-.034, .050, 0), (.034, .050, 0), (-.030, .066, 0), (.030, .066, 0), (-.044, -.158, bz - .046), (.046, -.148, bz - .046), (-.036, .062, bz - .03), (.036, .062, bz - .03))], .005)
    H('pink', [(x0 + x, y, z) for x, y, z in ((-.044, -.164, bz - .044), (.046, -.152, bz - .044), (-.036, .064, bz - .026), (.036, .064, bz - .026), (-.044, -.164, bz - .012), (.046, -.152, bz - .012), (-.036, .064, bz + .002), (.036, .064, bz + .002))], .003)
    for k, (y, zt) in enumerate(((-.105, .030), (-.078, .044))): W('plas', [(x0 - .041, y + .012, bz - .016), (x0 - .038, y + .004, bz + zt * .55), (x0 - .014, y, bz + zt + .010), (x0 + .016, y, bz + zt + .010), (x0 + .040, y + .004, bz + zt * .5), (x0 + .043, y + .012, bz - .016)], .0085, 5)
    SK([ring(bz + z, rx, ry, ry, x0, .010, 12) for z, rx, ry in ((.072, .034, .040), (.074, .038, .044), (.094, .037, .043), (.096, .032, .038))], lambda i, j: 'plas'); Bx('gold', (x0 + s * .039, .004, bz + .084), (.008, .02, .024), (0, 0, 0), .002)
    for sg in (1, -1): W('plas', [(x0 + sg * .030, .046, bz - .01), (x0 + sg * .034, .034, bz + .04), (x0 + sg * .034, .018, bz + .08)], .006, 5)
# ---------------- руки
PT('body:arm')
for s in (1, -1):
    AR = [(1.385, .022, .024, -.030), (1.372, .042, .042, -.020), (1.335, .048, .048, -.008), (1.28, .042, .046, 0), (1.21, .037, .042, .0), (1.14, .034, .037, .0), (1.08, .031, .033, .0), (1.03, .034, .035, .001), (.98, .033, .033, .001), (.91, .026, .026, 0), (.85, .021, .021, 0), (.82, .020, .020, 0)]
    SK([ring(Z(z), rx, ry, ry, s * (SX + dx), 0, 9) for z, rx, ry, dx in AR], lambda i, j: 'skn', 'skn', 'skn')
for s, n in ((1, 'l'), (-1, 'r')):
    PT(n + 'El:gold')
    for z, r, t in ((.862, .034, 8), (.880, .035, -6), (.899, .037, 5)): T((s * SX, 0, Z(z)), r, .0062, 12, 5, (t, t * .6, 0))
    PT(n + 'Wr:palm'); x0 = s * SX; H('skn', [(x0 + x * s, y, Z(z)) for x, y, z in ((-.016, -.018, .825), (.016, -.018, .825), (-.016, .018, .825), (.016, .018, .825), (-.036, -.012, .795), (.036, -.012, .795), (-.036, .013, .795), (.036, .013, .795), (-.037, -.011, .752), (.036, -.011, .754), (-.036, .010, .752), (.036, .010, .754))], .004)
    for k in range(4):
        PT('%sF%d:f' % (n, k)); p = V(J['%sF%d' % (n, k)][1]); L = (.070, .080, .077, .062)[k]
        W('skn', [p + V((0, 0, .012)), p + V((0, 0, -L * .5)), p + V((0, 0, -L))], [.0100, .0088, .0062], 6); W('pink', [p + V((0, .003, -L * .80)), p + V((0, .0045, -L - .006)), p + V((0, .003, -L - .030))], [.0052, .0056, .0014], 5)
    PT(n + 'F4:f'); p = V(J[n + 'F4'][1]); q = V((-s * .012, -.018, -.030)); W('skn', [p + V((0, .012, .012)), p + q * .5 + V((0, 0, -.006)), p + q * 1.15], [.0125, .0108, .0074], 6); W('pink', [p + q, p + q * 1.45, p + q * 2.0], [.005, .0055, .0014], 5)
# ---------------- рубашка: спущена с плеч, полы по бокам и сзади
PT('body:shirt'); n_ = 18
def shr(z, rx, b, f, gap):
    out = []
    for i in range(n_ + 1): a = gap + (math.tau - 2 * gap) * i / n_; out.append((S(a) * rx, -C(a) * (f if C(a) > 0 else b) + (.004 if i % 2 else -.004), Z(z) + .006 * S(a * 5)))
    return out
for th in (0, 1):
    off = -.006 * th; SK([shr(1.315, .205 + off, .125 + off, .06 + off, 1.28), shr(1.27, .208 + off, .128 + off, .075 + off, 1.18), shr(1.20, .186 + off, .126 + off, .10 + off, 1.02), shr(1.12, .170 + off, .124 + off, .115 + off, .86), shr(1.04, .182 + off, .140 + off, .125 + off, .84), shr(.955, .204 + off, .168 + off, .13 + off, .92)], lambda i, j: 'leo', close=False)
for th in (shr(1.315, .205, .125, .06, 1.28),): W('leo', th, .0085, 5)
W('leo', shr(.955, .203, .166, .13, .92), .006, 5)
for a, zs in ((1, 0), (-1, 1)): W('leo', [shr(z, rx, b, f, g)[0 if a > 0 else -1] for z, rx, b, f, g in ((1.315, .205, .125, .06, 1.28), (1.27, .208, .128, .075, 1.18), (1.20, .186, .126, .10, 1.02), (1.12, .170, .124, .115, .86), (1.04, .182, .140, .125, .84), (.955, .204, .168, .13, .92))], .0065, 5)
PT('body:sleeve')
for s in (1, -1):
    SK([ring(Z(z), rx, ry, ry, s * (SX + dx), 0, 12) for z, rx, ry, dx in ((1.29, .050, .054, -.004), (1.298, .060, .064, -.002), (1.25, .066, .068, .004), (1.18, .070, .070, .006), (1.145, .074, .073, .006), (1.135, .078, .077, .006), (1.118, .076, .075, .006), (1.115, .052, .054, .004))], lambda i, j: 'sknd' if i == 6 else 'leo')
# ---------------- голова
HZ = Z(1.585); PT('head:skull'); NH = 20
PROF = [(.135, .030, .035, .030), (.122, .060, .075, .02), (.095, .083, .100, .012), (.055, .093, .108, .008), (.020, .0945, .108, .004), (-.012, .0925, .105, .0), (-.040, .087, .100, -.006), (-.066, .076, .090, -.014), (-.090, .059, .078, -.022), (-.110, .040, .062, -.030), (-.121, .022, .042, -.038)]
HR = []
for dz, rx, ry, oy in PROF:
    row = []
    for i in range(NH):
        a = (i + .5) / NH * math.tau; x = S(a) * rx; y = -C(a) * ry + oy
        if C(a) > .2: y -= .006 * math.exp(-((abs(x) - .056) / .022) ** 2 - ((dz + .028) / .022) ** 2); y += .007 * math.exp(-((abs(x) - .040) / .022) ** 2 - ((dz - .004) / .018) ** 2); y -= .004 * math.exp(-(x / .03) ** 2 - ((dz + .064) / .02) ** 2)
        row.append((x, y, HZ + dz))
    HR.append(row)
SK(HR[::-1], lambda i, j: 'skn', 'skn', 'skn')
bmh = X.CUR['bm']; bmh.normal_update(); FB = BVHTree.FromBMesh(bmh)
H('skn', [(x, y, HZ + z) for x, y, z in ((-.007, -.104, .020), (.007, -.104, .020), (0, -.114, -.004), (-.006, -.124, -.030), (.006, -.124, -.030), (-.015, -.105, -.036), (.015, -.105, -.036), (0, -.112, -.041), (0, -.08, 0))], .001)
for s in (1, -1):
    H('skn', [(s * x, y, HZ + z) for x, y, z in ((.090, -.006, .020), (.104, .004, .026), (.108, .014, .010), (.098, .004, -.030), (.090, .0, -.028), (.10, -.006, .0), (.086, .02, 0))], .002)
    T((s * .106, -.034, HZ - .066), .036, .0078, 14, 6, (0, 90, -38 * s))


def face(col, pts, lay=1, mir=0):
    """плоский рисунок на лице: точки (x, dz) сверху вниз на поверхность головы"""
    for s in ((1, -1) if mir else (1,)):
        t = bmesh.new(); t.faces.new([t.verts.new((s * x, 0, z)) for x, z in pts]); bmesh.ops.triangulate(t, faces=t.faces); bmesh.ops.subdivide_edges(t, edges=t.edges, cuts=2, use_grid_fill=True)
        bm = X.CUR['bm']; L = bm.faces.layers.int['c']; id_ = X._ids().index(col); m = {}
        for v in t.verts:
            h = FB.ray_cast(V((v.co.x, -1, HZ + v.co.z)) * K, V((0, 1, 0))); p = h[0] if h[0] else V((v.co.x, -.05, HZ + v.co.z)) * K; m[v] = bm.verts.new(p + V((0, -1, 0)) * (.0009 + .0008 * lay) * K)
        for f in t.faces:
            q = [m[v] for v in f.verts]; a, b, c = q[0].co, q[1].co, q[2].co
            if (b - a).cross(c - a).y > 0: q = q[::-1]
            bm.faces.new(q)[L] = id_
        t.free()


def band(col, pts, w, lay=2, mir=0):
    """штрих переменной ширины"""
    n = len(pts); A, B = [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; d = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); A.append((x - d.y * w[i], z + d.x * w[i])); B.append((x + d.y * w[i], z - d.x * w[i]))
    for i in range(n - 1): face(col, [A[i], A[i + 1], B[i + 1], B[i]], lay, mir)


def ngon(cx, cz, r, rz=None, n=8): return [(cx + S(i / n * math.tau) * r, cz + C(i / n * math.tau) * (rz or r)) for i in range(n)]


def eye(s, wide=0):
    k = 1.22 if wide else 1; m = lambda P: [(s * (.037 + (x - .037) * 1.10), z * 1.2 + .001) for x, z in P]; E = [(.015, .000), (.023, .011 * k), (.036, .015 * k), (.049, .013 * k), (.061, .010), (.052, -.005 * k), (.036, -.010 * k), (.023, -.007 * k)]
    face('pnk2', m([(.014, .003), (.022, .017 * k), (.038, .024 * k), (.056, .021 * k), (.070, .018), (.061, .010), (.036, .012)]), 1); face('wht', m(E), 2); face('iris', m(ngon(.037, .003, .0105, .0115)), 3); face('blk', m(ngon(.037, .003, .0048 if not wide else .0040, .0056)), 4); face('wht', m(ngon(.0335, .0085, .0030, n=5)), 5)
    band('blk', m([(.013, .000), (.023, .0125 * k), (.037, .0175 * k), (.051, .0155 * k), (.064, .0135), (.074, .0215)]), [.0012, .0026, .0034, .0036, .0034, .0004], 4); band('blk', m([(.058, .006), (.050, -.0055 * k), (.037, -.0105 * k)]), [.0016, .0010, .0005], 3)
    for x, z in ((.046, .021 * k), (.054, .020 * k), (.061, .019)): band('blk', m([(x, z - .004), (x + .006, z + .0055)]), [.0016, .0003], 5)


def shut(s, happy=0):
    m = lambda P: [(s * (.037 + (x - .037) * 1.10), z * 1.2 + .001) for x, z in P]; q = 1 if happy else -1
    if not happy: face('pnk2', m([(.014, .002), (.024, .014), (.040, .020), (.056, .016), (.066, .006), (.050, -.005), (.036, -.0075), (.022, -.004)]), 1)
    band('blk', m([(.014, .000), (.025, q * .007), (.038, q * .009), (.051, q * .006), (.063, .002), (.073, .008)] if not happy else [(.015, -.002), (.025, .008), (.038, .011), (.051, .007), (.063, -.002), (.072, .002)]), [.0010, .0024, .0032, .0034, .0032, .0004], 3)
    for x, z, dz in ((.046, -.008, -.007), (.054, -.006, -.006), (.061, -.001, -.005)) if not happy else ((.050, .008, .008), (.057, .004, .008), (.064, .0, .007)): band('blk', m([(x, z), (x + .006, z + dz)]), [.0016, .0003], 4)


def brow(s, dz=0, tilt=0): band('hrr', [(s * x, z + dz + tilt * (.045 - x)) for x, z in ((.014, .030), (.030, .0375), (.048, .041), (.070, .034))], [.0040, .0046, .0040, .0010], 2)


def lips(kind):
    z0 = -.068
    if kind in ('calm', 'smirk'):
        r = .006 if kind == 'smirk' else 0; face('lip', [(-.027, z0), (-.010, z0 + .0095), (0, z0 + .0065), (.010, z0 + .0095 + r * .3), (.028, z0 + r), (.008, z0 - .001), (-.008, z0 - .0015)], 2); face('lip', [(-.027, z0 - .0005), (-.008, z0 - .003), (.008, z0 - .0025), (.028, z0 + r - .0005), (.012, z0 - .0125), (0, z0 - .0150), (-.012, z0 - .0130)], 2); face('pink', [(-.009, z0 - .007), (.005, z0 - .0065), (.003, z0 - .0095), (-.006, z0 - .0095)], 3)
    else:
        w, t, b = (.034, .010, .030) if kind == 'laugh' else (.022, .016, .020); O = [(-w, z0 + (.010 if kind == 'laugh' else 0)), (-w * .6, z0 + t), (0, z0 + t * .85), (w * .6, z0 + t), (w, z0 + (.010 if kind == 'laugh' else 0)), (w * .72, z0 - b * .62), (w * .3, z0 - b), (-w * .3, z0 - b), (-w * .72, z0 - b * .62)]; I = [(x * .80, z0 - .002 + (z - z0 + .002) * .76) for x, z in O]
        face('lip', O, 2); face('blk', I, 3); face('wht', [(x * .95, z) for x, z in I[:5]] + [(w * .60, z0 + t * .2), (-w * .60, z0 + t * .2)], 4); face('lip', [(-w * .42, z0 - b * .52), (0, z0 - b * .36), (w * .42, z0 - b * .52), (w * .2, z0 - b * .74), (-w * .2, z0 - b * .74)], 4)


def base():
    face('blk', ngon(-.030, -.052, .0030, n=6), 2)
    for s in (1, -1): face('sknd', [(s * x, z) for x, z in ((.006, -.0405), (.012, -.0395), (.011, -.0425))], 2); face('lip', [(s * x, z) for x, z in ((.058, -.016), (.070, -.012), (.066, -.028), (.052, -.034))], 1) if 0 else None


for n, f in (('scared', lambda: (eye(1, 1), eye(-1, 1), brow(1, .012, .42), brow(-1, .012, .42), lips('open'))), ('happy', lambda: (shut(1, 1), shut(-1, 1), brow(1, .008), brow(-1, .008), lips('laugh'))), ('wink', lambda: (eye(1), shut(-1), brow(1, .008, -.15), brow(-1, -.005, -.2), lips('smirk'))), ('blink', lambda: (shut(1), shut(-1), brow(1, .002), brow(-1, .002), lips('calm')))):
    PT('face:' + n); base(); f()
# ---------------- волосы
PT('hairC:cap'); NC = 20; CP = [(.188, .012, .014, .02), (.182, .040, .048, .02), (.158, .075, .085, .018), (.130, .104, .118, .016), (.090, .116, .128, .016), (.045, .120, .130, .022), (.0, .121, .128, .030), (-.045, .118, .122, .036), (-.085, .108, .112, .040)]
SK([[(S(a) * rx * .96 * (1 + .03 * S(a * 7 + i)), -C(a) * ry + oy, HZ + dz) for a in [(j + .5) / NC * math.tau for j in range(NC)]] for i, (dz, rx, ry, oy) in enumerate(CP)], lambda i, j: None if i >= 3 and (j < 5 or j > 14) and not (i == 3 and j in (4, 15)) else 'hrr' if j in (0, 19) or i == 0 else ('hr', 'hrd', 'hr')[(j + i) % 3], 'hrr')
# пробор и боковые волны
def wave(c0, d, L, amp, n, ph, out):
    """волнистая прядь: c0 — корень, d — куда свисает, amp — размах волны, out — наружу"""
    c0, d, out = V(c0), V(d), V(out); sd = d.cross(out).normalized(); return [c0 + d * L * t + out * (amp * .8 * S(t * 12 + ph)) * min(1, t * 3) + sd * (amp * C(t * 12 + ph)) * min(1, t * 3) for t in [k / (n - 1) for k in range(n)]]


for s in (1, -1):
    W(['hrr', 'hr', 'hr', 'hrd', 'hr'], [(s * .004, -.066, HZ + .160), (s * .052, -.100, HZ + .146), (s * .100, -.086, HZ + .100), (s * .124, -.052, HZ + .040), (s * .120, -.026, HZ - .02)], [.016, .036, .040, .036, .012], 7, jit=.05, seed=3)
    W(['hrr', 'hrd', 'hr', 'hr'], [(s * .012, -.02, HZ + .172), (s * .078, -.04, HZ + .152), (s * .126, -.01, HZ + .085), (s * .140, .02, HZ), (s * .130, .035, HZ - .07)], [.026, .046, .048, .044, .02], 7, jit=.05, seed=8)
W(['hrr', 'hr', 'hr'], [(.006, -.070, HZ + .160), (.040, -.112, HZ + .128), (.082, -.104, HZ + .078), (.100, -.086, HZ + .030)], [.010, .022, .018, .003], 6, seed=2)
for i in range(11):
    a = math.pi + (i - 5) / 5 * 1.5; q = (S(a), -C(a)); W([('hrr', 'hrd', 'hr')[0 if t == 0 else 1 + (i + t) % 2] for t in range(5)], [(q[0] * .010, .012 + q[1] * .010, HZ + .190), (q[0] * .058, .016 + q[1] * .062, HZ + .176), (q[0] * .100, .018 + q[1] * .100, HZ + .128), (q[0] * .124, .022 + q[1] * .118, HZ + .070), (q[0] * .124, .030 + q[1] * .122, HZ - .02)], [.008, .024, .036, .040, .024], 6, jit=.05, seed=70 + i)
PT('body:lock')
for s in (1, -1):
    for k, (x, y, L, r) in enumerate(((.124, -.020, .37, .032), (.142, .010, .43, .040))): P_ = wave((s * x, y, HZ + .03), (s * .10, -.10, -1), L, .020, 9, k * 2.2 + (0 if s > 0 else 1.2), (s * .7, -.7, 0)); W([('hr', 'hr', 'hrd')[(q + k) % 3] for q in range(9)], P_, [r * .5, r * .9, r, r * 1.06, r, r * .98, r * .84, r * .56, .003], 7, jit=.07, seed=k + 5, twist=.09 * s)
PT('body:hair')
for i in range(13):
    a = math.pi + (i - 6) / 6 * 1.42; ux, uy = S(a), -C(a); L = (.50 if i % 2 == 0 else .40) - .012 * abs(i - 6); W([('hr', 'hr', 'hrd')[(i + q) % 3] for q in range(10)], wave((ux * .096, .022 + uy * .098, HZ + .06), (ux * .24, uy * .20, -1), L, .030, 10, i * 1.9, (ux, uy, 0)), [.016, .040, .048, .050, .050, .048, .044, .036, .022, .003], 7, jit=.07, seed=i, twist=.07 * (1 if i % 2 else -1))
for i in range(6):
    a = math.pi + (i - 2.5) / 2.5 * 1.0; ux, uy = S(a), -C(a); W([('hr', 'hrd', 'hr')[(i + q) % 3] for q in range(9)], wave((ux * .10, .03 + uy * .120, HZ + .05), (ux * .30, uy * .30, -1), .31 + .05 * (i % 2), .032, 9, i * 2.3 + 1, (ux, uy, 0)), [.012, .034, .040, .042, .040, .038, .030, .020, .003], 6, jit=.08, seed=40 + i, twist=-.08)
# очки на макушке
PT('hairC:glass')
for s in (1, -1):
    c = V((s * .050, -.136, HZ + .150)); u, v = V((1, 0, 0)), V((0, .50, .86)); w = u.cross(v); F = lambda k, d: [tuple(c + u * x * k * s + v * z * k + w * d) for x, z in ((-.034, -.021), (.034, -.024), (.046, .012), (.038, .027), (-.030, .025), (-.040, .004))]
    SK([F(.74, -.006), F(.74, .008), F(1.04, .010), F(1.08, .0), F(1.0, -.008)], lambda i, j: 'pink' if i else 'pnk2', 'pnk2', 'pnk2'); H('blk', F(.76, .003) + F(.7, .0), 0); H('plas', [tuple(c + u * x + v * z + w * .0065) for x, z in ((-.018, .008), (-.006, .014), (-.013, -.012), (-.020, -.012))], 0)
    W('pink', [c + u * s * .040 + v * .012, (s * .128, -.06, HZ + .142), (s * .146, .03, HZ + .110)], .0068, 5)
Bx('pink', (0, -.141, HZ + .156), (.028, .012, .013), (-28, 0, 0), .002)
# пена: комья на волосах, плече, бедре
def foam(c, r, n, seed, d=(0, 0, 0)):
    q = random.Random(seed)
    for i in range(n): k = 1 if i == 0 else q.uniform(.35, .75); gblob(lambda p, e: 'foam', k3(V(c) + V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-.8, .6))) * r * (1.0 if i else 0)), [r * k * K] * 3, 8, 5, seed=seed + i, jit=.10)


PT('hairC:foam'); foam((.085, .0, HZ + .185), .040, 7, 1); foam((.145, -.012, HZ + .085), .032, 6, 2); foam((.150, -.03, HZ + .02), .018, 3, 3)
PT('lSh:foam'); foam((SX + .010, -.014, Z(1.375)), .032, 7, 9); foam((SX + .030, -.040, Z(1.335)), .017, 4, 10)
PT('lHip:foam'); foam((HX + .080, -.036, Z(.775)), .020, 5, 12); foam((HX + .078, -.046, Z(.735)), .012, 3, 13)
# татуировка: рисунок на боку
PT('body:torso'); tb = X.CUR['bm']; tb.normal_update(); TB = BVHTree.FromBMesh(tb)
def tat(R0, R1, teeth):
    L = tb.faces.layers.int['c']; n = 24; P = []
    for r0, zig in ((R0, 0), (R1, teeth)):
        row = []
        for i in range(n): r = r0 + (zig if i % 2 else 0); a = i / n * math.tau; o = V((.092 + S(a) * r * .72, -.30, Z(1.022) + C(a) * r)) * K; h = TB.ray_cast(o, V((-.10, 1, 0)).normalized()); row.append(tb.verts.new((h[0] if h[0] else o) + V((.4, -.9, 0)) * .0022 * K))
        P.append(row)
    for i in range(n):
        q = [P[0][i], P[0][(i + 1) % n], P[1][(i + 1) % n], P[1][i]]
        if (q[1].co - q[0].co).cross(q[2].co - q[0].co).y > 0: q = q[::-1]
        tb.faces.new(q)[L] = X._ids().index('sknd')
tat(.020, .025, .004); tat(.0, .009, .0)
X.PARTS.pop('spine:tat', None)

# ================= сборка: один скелет, один меш + четыре лица
out = os.path.join(OUT, 'beach.glb'); hide = [n for n in X.PARTS if n.startswith('face:') and n != 'face:wink']; objs = finish(out, None, aoD=.10 * K)
bpy.ops.object.select_all(action='DESELECT'); ad = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', ad); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, (pa, p) in J.items():
    b = ad.edit_bones.new(n); b.head = k3(p); b.tail = k3(V(p) + V((0, 0, .04))); b.parent = ad.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT'); WF = {k[2:]: v for k, v in globals().items() if k.startswith('w_')}
for n, o in objs.items():
    kind, sub = n.split(':'); vg = {b: o.vertex_groups.new(name=b) for b in J}
    for v in o.data.vertices:
        w = WF[sub](o.matrix_world @ v.co / K) if kind == 'body' else {'head' if kind == 'face' else kind: 1}; t = sum(w.values())
        for b, x in sorted(w.items(), key=lambda q: -q[1])[:4]:
            if x / t > .004: vg[b].add([v.index], x / t, 'REPLACE')
ms = [o for n, o in objs.items() if not n.startswith('face:')]
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); girl = ms[0]; girl.name = girl.data.name = 'girl'; GS = [girl]
for n, o in objs.items():
    if n.startswith('face:'): o.name = o.data.name = 'face_' + n[5:]; GS.append(o)
for o in GS: o.parent = arm; md = o.modifiers.new('a', 'ARMATURE'); md.object = arm
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_skins=True, export_animations=False, export_rest_position_armature=True)
print('RESULT skinned', len(J), 'костей', sum(len(p.vertices) - 2 for o in GS for p in o.data.polygons), 'треугольников', os.path.getsize(out) // 1024, 'КБ'); bpy.ops.wm.save_as_mainfile(filepath=out[:-4] + '.blend')
