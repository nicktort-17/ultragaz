# Синяя рука-кулак от первого лица: те же суставы, что у процедурной (fist → hand → пальцы по 3 фаланги, большой по 2).
# Каждая часть строится вокруг своего сустава в масштабе K и стоит отдельно, чтобы тени частей не мешали друг другу; в игре 1/K.
# Узлы: arm (предплечье), hand, s0..s2 (фаланги), t0, t1 (большой палец). Координаты игры: x вправо, y вверх (тыл кисти), −z вперёд.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exch_lib as X
import mob_lib as ML
from mob_lib import *
TEX, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
reset('hero', TEX); ML.DENS = 260; glv(cyan='#7ff0ff', cola='#e8761a', colb='#ffb03c'); K = 20.0; OFF = V(); C, S = math.cos, math.sin
def P(n, i):
    global OFF
    OFF = V((i * 30.0, 0, 0)); part(n, OFF)
def G(p): return V((p[0], -p[2], p[1])) * K + OFF
def H(col, pts, bev=.0016): hull(col, [G(p) for p in pts], bev * K)
def CY(col, a, b, r, r1=None, n=12): cyl(col, G(a), G(b), r * K, r1 and r1 * K, n)
def BL(col, c, r, sub=2): ball(col, G(c), r * K, sub)
def WM(col, pts, rad, n=8): worm(col, [G(p) for p in pts], [r * K for r in rad] if isinstance(rad, (list, tuple)) else rad * K, n)
def bolt(c, d, r=.0022): d = V((d[0], -d[2], d[1])); cyl('chr', G(c) - d * .03, G(c) + d * .03, r * K, r * K * .75, 6)
def oct_(z, w, h, q=.30): return [(x * w * a, y * h * b, z) for x in (-1, 1) for y in (-1, 1) for a, b in ((1, q), (q, 1))]
# ---- предплечье
P('arm', 0)
WM(['blk', 'blk', 'chr', 'blk'], [(0, 0, -.115), (0, 0, -.06), (0, 0, .02), (0, 0, .30), (0, 0, .36)], [.034, .042, .046, .046, .04], 12)
H('blu', oct_(-.030, .048, .046) + oct_(.030, .064, .060) + oct_(.150, .066, .060) + oct_(.200, .056, .054), .003)
H('blud', oct_(.206, .060, .057) + oct_(.226, .060, .057), .002); H('blu', oct_(.232, .060, .057) + oct_(.34, .062, .058), .003); H('chr', oct_(-.046, .047, .045) + oct_(-.034, .051, .049), .0015); H('blk', oct_(-.058, .040, .038) + oct_(-.046, .042, .040), .001)
H('ice', [(x * .030, .0605 + e, z) for x in (-1, 1) for z, e in ((.045, -.001), (.14, -.001), (.05, .003), (.135, .003))], .001); H('blk', [(x * .014, .0605 + e, z) for x in (-1, 1) for z, e in ((.058, 0), (.126, 0), (.058, .0045), (.126, .0045))], .0006); H('cyan', [(x * .0075, .062 + e, z) for x in (-1, 1) for z, e in ((.066, 0), (.118, 0), (.067, .0045), (.117, .0045))], 0)
for s in (-1, 1):
    H('ice', [(s * (.0655 + e), y, z) for e in (-.001, .0025) for y in (-.014, .014) for z in (.05, .135)], .001); CY('chr', (s * .047, -.0375, -.02), (s * .047, -.0375, .20), .007); CY('blk', (s * .047, -.0375, .05), (s * .047, -.0375, .16), .0105); bolt((s * .0415, .0385, .045), (s, 1, 0)); bolt((s * .0415, .0385, .135), (s, 1, 0))
for z in (.045, .135): bolt((0, -.0605, z), (0, -1, 0), .003)
# баллон-банка и трубка с колой
CY('chr', (.072, .038, .075), (.072, .038, .085), .022); CY('blud', (.072, .038, .085), (.072, .038, .185), .024); CY('chr', (.072, .038, .185), (.072, .038, .195), .022); CY('gold', (.072, .038, .105), (.072, .038, .112), .0248); H('blk', [(x, y, z) for x in (.05, .072) for y in (.02, .04) for z in (.12, .15)], .001)
WM(['gold', 'cola', 'colb', 'cola', 'gold'], [(.072, .038, .078), (.072, .040, .05), (.060, .046, .015), (.046, .040, -.012), (.036, .030, -.026), (.030, .022, -.036)], [.009, .0062, .0062, .0062, .0062, .009], 8)
# ---- кисть (в игре ×1.75)
P('hand', 1)
BL('chr', (0, 0, .004), .030); WM(['blk', 'blk'], [(0, 0, .02), (0, 0, 0), (0, 0, -.03)], [.022, .026, .030], 10)
H('blud', [(x, y, z) for x, z in ((-.046, -.018), (.046, -.018), (-.052, -.05), (.052, -.05), (-.048, -.088), (.048, -.088)) for y in (-.018, .012)], .002)
H('blu', [(-.040, .014, -.014), (.040, .014, -.014), (-.050, .012, -.046), (.050, .012, -.046), (-.046, .012, -.086), (.046, .012, -.086), (-.034, .026, -.022), (.034, .026, -.022), (-.038, .029, -.05), (.038, .029, -.05), (-.036, .025, -.080), (.036, .025, -.080)], .0018)
H('ice', [(x * .022, .0275 + e, z) for x in (-1, 1) for z, e in ((-.034, -.001), (-.064, 0), (-.036, .002), (-.062, .0028))], .0006); H('cyan', [(x * .006, .029 + e, z) for x in (-1, 1) for z, e in ((-.040, 0), (-.058, 0), (-.041, .0030), (-.057, .0032))], 0)
for f in range(4): x = -.036 + f * .024; BL('chr', (x, .006, -.092), .0115); H('blud', [(x + a * .009, y, z) for a in (-1, 1) for y, z in ((.016, -.084), (.020, -.090), (.016, -.100), (.006, -.084))], .0008)
H('blk', [(x, -.0165 - e, z) for x in (-.036, .036) for z in (-.026, -.080) for e in (0, .0035)], .001); H('blk', [(x, -.016 - e, z) for x in (-.048, -.028) for z in (-.016, -.044) for e in (0, .007)], .0012)
for s in (-1, 1): bolt((s * .040, .0185, -.030), (s * .5, 1, 0), .0018)
BL('blk', (-.052, -.006, -.030), .0145)
# ---- фаланги: L — длина, w — ширина
for i, (L, w) in enumerate(((.034, .0105), (.026, .0098), (.022, .0090))):
    P('s%d' % i, 2 + i); CY('chr', (-w * 1.08, 0, 0), (w * 1.08, 0, 0), .0082, n=10); H('blud', [(x * w * .80, y, z) for x in (-1, 1) for y, z in ((.0066, -.003), (-.0066, -.003), (.0062, -L + .002), (-.0062, -L + .002))], .0008)
    H('blu', [(x * w, y, z) for x in (-1, 1) for y, z in ((.004, -.006), (-.004, -.006), (.004, -L + .004), (-.004, -L + .004))] + [(x * w * .72, .0095, z) for x in (-1, 1) for z in (-.009, -L + .006)], .0008)
    if i < 2: H('ice', [(x * w * .42, .0092 + e, z) for x in (-1, 1) for z, e in ((-.012, 0), (-L + .009, 0), (-.013, .0012), (-L + .010, .0012))], .0003)
    else: H('blu', [(x * w * .8, y, z) for x in (-1, 1) for y, z in ((.006, -L + .004), (-.006, -L + .004), (.003, -L - .006), (-.005, -L - .005))], .0012); H('blk', [(x * w * .6, -.0066 - e, z) for x in (-1, 1) for z in (-.006, -L + .001) for e in (0, .0018)], .0005)
for i in range(2):
    P('t%d' % i, 5 + i); L = .030; w = .0112; CY('chr', (-w * 1.05, 0, 0), (w * 1.05, 0, 0), .0092, n=10); H('blud', [(x * w * .8, y, z) for x in (-1, 1) for y, z in ((.007, -.003), (-.007, -.003), (.0066, -L + .002), (-.0066, -L + .002))], .0008); H('blu', [(x * w, y, z) for x in (-1, 1) for y, z in ((.004, -.006), (-.004, -.006), (.004, -L + .004), (-.004, -L + .004))] + [(x * w * .7, .010, z) for x in (-1, 1) for z in (-.009, -L + .006)], .0009)
    if i: H('blu', [(x * w * .8, y, z) for x in (-1, 1) for y, z in ((.0066, -L + .004), (-.006, -L + .004), (.003, -L - .006), (-.004, -L - .005))], .0012)
finish(os.path.join(OUT, 'fist.glb'), None, aoD=1.2)
# ---- лист: рука собрана из частей, кулак сжат наполовину
sc = bpy.context.scene; ML.preview(); O = bpy.data.objects; M4 = Matrix; T = lambda p: Matrix.Translation(V((p[0], -p[2], p[1])) * K); RX = lambda a: Matrix.Rotation(a, 4, 'X'); RZ = lambda a: Matrix.Rotation(a, 4, 'Z'); SC = lambda k: Matrix.Scale(k, 4)
def put(src, M): o = O[src].copy(); sc.collection.objects.link(o); o.matrix_world = M; return o
for cu, ox in ((.12, 0), (1.0, 8)):
    B = Matrix.Translation((ox, 0, 0)); put('arm', B); hd = B @ T((0, 0, -.13)) @ SC(1.75); put('hand', hd)
    for f in range(4):
        M = hd @ T((-.036 + f * .024, .004, -.094)); L = (.034, .026, .022)
        for k in range(3): M = M @ RX(-cu * (1.45, 1.6, 1.25)[k] * (1 - f * .03)); put('s%d' % k, M); M = M @ T((0, 0, -L[k]))
    M = hd @ T((-.056, -.006, -.03)) @ RX(-cu * .5) @ RZ(.7 - cu * .5); put('t0', M); M = M @ T((0, 0, -.03)) @ RX(-cu * .9); put('t1', M)
for n in ('arm', 'hand', 's0', 's1', 's2', 't0', 't1'): O[n].hide_render = True
w_ = bpy.data.worlds.new('w'); bg = next(x for x in w_.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .21, .25, 1); bg.inputs[1].default_value = .9; sc.world = w_
for e, en in (((50, 0, 30), 3.0), ((70, 0, -120), 1.8), ((25, 0, 170), 1.0)): li = bpy.data.lights.new('s', 'SUN'); li.energy = en; lo = bpy.data.objects.new('s', li); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 700; cd.clip_end = 200; cd.ortho_scale = 15
for nm, az, el in (('34', 150, 35), ('front', 200, 20), ('side', 180, 75), ('back', 180, -50)): c = V((4, 0, 0)); a, e = math.radians(az), math.radians(el); cam.location = c + V((S(a) * C(e), -C(a) * C(e), S(e))) * 60; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(OUT, 'fist_%s.png' % nm); bpy.ops.render.render(write_still=True)
