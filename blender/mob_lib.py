# Библиотека моделей базовых врагов: примитивы exch_lib + рисованный атлас (mob_tex.py), светлые кромки на фасках, декали, AO.
# Узлы: part('head', pivot, parent, rot=(град.)). Часть с rot строится без поворота, поворот уходит в узел glTF (кольцо дрона).
# Координаты: Z вверх, перёд в -Y (в glTF станет +Z), s=+1 — левая сторона модели.
import bpy, bmesh, math, os, json, random
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
import exch_lib as X
from exch_lib import cyl, ball, torus, tube, loft, prism

ATL = {}; DENS = 300.0; T, FACE, EDGE = 512, 440, 64
LIT = 0.0; LDIR = (-.35, -.62, .70)   # LIT — доля нарисованного света (сверху-спереди) в цвете вершин
SYR_A = .74; EMI = 0.0      # EMI — доля собственного свечения (в игре добавляет шейдер)
SYR = set()      # краски, которые идут в полупрозрачный материал syr
WARM = set()     # краски с тёплой тенью (сироп, кожа): затенение уходит в красное
NOAO = set()     # части без затенения (рисунок лица)
SW = {}          # мелкие заливки: имя → (плитка, номер клетки 110 px)
ZONE = None      # функция имя части → (дальность затенения, низ, верх): несколько моделей в одном файле
GLV = {}         # светящиеся краски в цвете вершин (материал glowv): имя → (r,g,b) как на экране


def reset(name, tex):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    X.PAL.clear(); X.PARTS.clear(); X.MATS.clear(); X.CUR = None; SYR.clear(); GLV.clear(); WARM.clear(); SW.clear(); NOAO.clear()
    ATL.clear(); ATL.update(json.load(open(os.path.join(tex, name + '.json')))); ATL['name'] = name; ATL['dir'] = tex
    for k in ATL['mat']: X.PAL[k] = (1, 1, 1, 0, .5)


def glv(**kw):
    """объявить светящиеся краски (до первой детали): glv(teal='#00e6c8')"""
    for k, h in kw.items(): X.PAL[k] = (1, 1, 1, 0, .5); GLV[k] = tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def part(name, pivot=(0, 0, 0), parent=None, rot=None):
    if name not in X.PARTS:
        bm = bmesh.new(); bm.faces.layers.int.new('c'); bm.faces.layers.int.new('e'); bm.loops.layers.uv.new('UVMap')
        X.PARTS[name] = dict(bm=bm, pivot=V(pivot), parent=parent, rot=rot)
    X.CUR = X.PARTS[name]


def _merge(src, col, smooth=False):
    """col — краска или список красок (номер краски грани лежит в слое k)"""
    bm = X.CUR['bm']; L = bm.faces.layers.int['c']; E = bm.faces.layers.int['e']; cols = [col] if isinstance(col, str) else list(col); ids = X._ids(); cis = [ids.index(c) for c in cols]
    bmesh.ops.remove_doubles(src, verts=src.verts, dist=.0012); bmesh.ops.dissolve_degenerate(src, dist=.0012, edges=src.edges); bmesh.ops.recalc_face_normals(src, faces=src.faces)
    se = src.faces.layers.int.get('e'); sk = src.faces.layers.int.get('k')
    vm = {v: bm.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: nf = bm.faces.new([vm[v] for v in f.verts])
        except ValueError: continue
        nf[L] = cis[f[sk] if sk else 0]; nf.smooth = False; nf[E] = f[se] if se else 0
    src.free()


def _bevel(bm, w, seg=1):
    if w <= 0: return
    L = bm.faces.layers.int.get('e') or bm.faces.layers.int.new('e')
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(20)]
    r = bmesh.ops.bevel(bm, geom=es, offset=w, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
    for f in r['faces']: f[L] = 1


X._merge = _merge; X._bevel = _bevel


def bolts(col, pts, r=.04, d=(0, -1, 0), h=.04):
    """болты: корень уходит вглубь детали, чтобы головка не висела"""
    for p in pts: cyl(col, V(p) - V(d) * (h * 1.6 + r), V(p) + V(d) * h, r, r * .75, 6)


def box(col, c, size, rot=(0, 0, 0), bev=.03, taper=None): X.box(col, c, size, rot, bev, taper)


def hull(col, pts, bev=.03, at=(0, 0, 0), rot=(0, 0, 0), sx=0):
    """выпуклая бронеплита по точкам; sx=1 — зеркальная копия точек по X"""
    P = [V(p) for p in pts]
    if sx: P += [V((-p.x, p.y, p.z)) for p in P]
    bm = bmesh.new()
    for p in P: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts, edges=bm.edges); _bevel(bm, bev); X._xf(bm, at, rot); _merge(bm, col)


def rock(col, c, size, seed, rot=(0, 0, 0), bev=.03, cut=.24):
    """глыба: коробка со случайно срезанными углами"""
    r = random.Random(seed); P = []
    for i in range(8):
        s = [1 if i >> k & 1 else -1 for k in range(3)]; q = r.uniform(.35, 1) * cut
        for k in range(3): P.append([s[j] * size[j] / 2 * ((1 - 2 * q * r.uniform(.7, 1.1)) if j == k else 1) for j in range(3)])
    hull(col, P, bev, c, rot)


def crystal(col, base, d, L, r, seed=0, n=6):
    """гранёный кристалл: призма с остриём"""
    rn = random.Random(seed); b = V(base); d = V(d).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix(); bm = bmesh.new(); R = []
    for z, k in ((-r, .80), (L * .62, 1.0)):
        R.append([bm.verts.new(b + q @ V((math.cos(i / n * math.tau + seed) * r * k * rn.uniform(.85, 1.1), math.sin(i / n * math.tau + seed) * r * k * rn.uniform(.85, 1.1), z))) for i in range(n)])
    t = bm.verts.new(b + q @ V((r * rn.uniform(-.3, .3), r * rn.uniform(-.3, .3), L)))
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((R[0][i], R[0][j], R[1][j], R[1][i])); bm.faces.new((R[1][i], R[1][j], t))
    bm.faces.new(R[0][::-1]); _merge(bm, col)


def cluster(col, c, d, L, r, n, seed, spread=.6):
    L *= 1.42; r *= .82
    rn = random.Random(seed); d = V(d).normalized()
    for i in range(n):
        o = V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1))); o -= d * o.dot(d); k = 1 if i == 0 else rn.uniform(.45, .85)
        crystal(col, V(c) + (o * r * 1.6 if i else V()) - d * r * .6, d + (o * spread if i else V()), L * k, r * (1 if i == 0 else rn.uniform(.6, .85)), seed + i)


def drip(col, x, y, z, w, L, d=.10):
    """застывший потёк: широкий верх, сужение, тяжёлая капля"""
    hull(col, [(x + s * w, y + e, z) for s in (-1, 1) for e in (0, d)] + [(x + s * w * .55, y + e, z - L * .42) for s in (-1, 1) for e in (-.03, d)] + [(x + s * w * .95, y + .02, z - .06) for s in (-1, 1)], .018)
    hull(col, [(x + s * w * k, y - .03 + e * d * q, z - L * t) for s in (-1, 1) for e in (0, 1) for k, t, q in ((.50, .30, 1), (.46, .74, 1), (.50, .86, .9), (.22, 1.0, .7))], .016)


def skin(rings, colf, cap0=None, cap1=None, close=True):
    """поверхность по кольцам точек; colf(i, j) — краска грани между кольцами i и i+1 (None — дыра); cap0/cap1 — краска крышек"""
    bm = bmesh.new(); K = bm.faces.layers.int.new('k'); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0]); cols = []

    def idx(c):
        if c not in cols: cols.append(c)
        return cols.index(c)
    for i in range(len(R) - 1):
        for j in range(n if close else n - 1):
            c = colf(i, j)
            if c: bm.faces.new((R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]))[K] = idx(c)
    if cap0: bm.faces.new(R[0][::-1])[K] = idx(cap0)
    if cap1: bm.faces.new(R[-1])[K] = idx(cap1)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); _merge(bm, cols)


def bands(rings, cols, n=12, jit=0.0, seed=1, caps=(True, True), phase=.5, sq=0.0):
    """гранёное тело по кольцам: rings = [(центр, rx, ry[, наклон X°])], cols — краска пояса (строка) или список по столбцам"""
    rn = random.Random(seed); P = []
    for c, rx, ry, *t in rings:
        row = []
        for i in range(n):
            a = (i + phase) / n * math.tau; x, y = math.cos(a), math.sin(a); k = 1 / max(abs(x), abs(y)); k = 1 + (k - 1) * sq; q = k * (1 + rn.uniform(-jit, jit)); p = V((x * rx * q, y * ry * q, rn.uniform(-jit, jit) * min(rx, ry) * .6))
            if t: p = Matrix.Rotation(math.radians(t[0]), 3, 'X') @ p
            row.append(V(c) + p)
        P.append(row)

    def C(i, j):
        c = cols[min(i, len(cols) - 1)]; return c if c is None or isinstance(c, str) else c[j % len(c)]
    skin(P, C, (C(0, 0) or C(0, 1)) if caps[0] else None, C(len(rings) - 2, 0) if caps[1] else None)


def worm(col, pts, rad, n=6, jit=0.0, seed=3, twist=0.0):
    """труба переменной толщины: rad — радиус или список; col — строка или список красок по звеньям"""
    rn = random.Random(seed); pts = [V(p) for p in pts]; P = []; s0 = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if s0 is None: s0 = d.cross(V((0, 0, 1))); s0 = s0 if s0.length > .05 else d.cross(V((1, 0, 0)))
        s = (s0 - d * s0.dot(d)).normalized(); s0 = s; u = s.cross(d); r = rad[i] if isinstance(rad, (list, tuple)) else rad
        P.append([p + (s * math.cos(a) + u * math.sin(a)) * r * (1 + rn.uniform(-jit, jit)) for a in [(j / n + twist * i) * math.tau for j in range(n)]])
    cl = [col] * len(pts) if isinstance(col, str) else col
    skin(P, lambda i, j: cl[min(i, len(cl) - 1)], cl[0], cl[-1])


def gblob(colf, c, size, n=12, m=7, f=None, jit=.04, seed=5):
    """сгусток: гранёный шар с искажением f(азимут, подъём) → множитель; colf(точка, направление) — краска грани или None"""
    rn = random.Random(seed); P = []; D = []
    for i in range(m + 1):
        e = math.pi / 2 - i / m * math.pi; row, dr = [], []
        for j in range(n):
            a = (j + (.5 if i % 2 else 0)) / n * math.tau; d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); k = (f(a, e) if f else 1) * (1 + (rn.uniform(-jit, jit) if 0 < i < m else 0))
            row.append(V(c) + V((d.x * size[0], d.y * size[1], d.z * size[2])) * k); dr.append(d)
        if i in (0, m): row = [row[0].copy() for _ in row]
        P.append(row); D.append(dr)
    skin(P, lambda i, j: colf((P[i][j] + P[i][(j + 1) % n] + P[i + 1][j] + P[i + 1][(j + 1) % n]) / 4, (D[i][j] + D[i + 1][(j + 1) % n]).normalized()))


def petal(col, pts, w, th, under=None, up=(0, 0, 1)):
    """лепесток вдоль ломаной: w — ширины, th — толщины; up — сторона спинки; under — краска изнанки"""
    pts = [V(p) for p in pts]; P = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); s = d.cross(V(up)); s = s.normalized() if s.length > .05 else V((1, 0, 0)); u = s.cross(d); h, t = w[i] / 2, th[i]
        P.append([p + s * h, p + s * h * .42 + u * t, p - s * h * .42 + u * t, p - s * h, p - s * h * .4 - u * t * .4, p + s * h * .4 - u * t * .4])
    skin(P, lambda i, j: (under or col) if j in (3, 4, 5) else col, col, col)


def shift(name, d):
    """сдвинуть готовую часть вместе с шарниром"""
    P = X.PARTS[name]; bmesh.ops.translate(P['bm'], verts=P['bm'].verts, vec=V(d)); P['pivot'] = P['pivot'] + V(d)


def chain(col, pts, R=.07, r=.022):
    """цепь из звеньев вдоль ломаной"""
    pts = [V(p) for p in pts]; seg = [(a, b) for a, b in zip(pts, pts[1:])]; step = R * 1.55; k = 0; rest = 0.0
    for a, b in seg:
        L = (b - a).length; d = (b - a) / L; t = rest
        while t < L:
            q = d.to_track_quat('X', 'Z').to_euler(); bm = bmesh.new(); M = Matrix.Translation(a + d * t) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2 * (k % 2), 4, 'X'); ring = []
            for i in range(8):
                A = i / 8 * math.tau; ring.append([bm.verts.new(M @ V(((R * 1.25 + r * math.cos(u)) * math.cos(A), (R * .85 + r * math.cos(u)) * math.sin(A), r * math.sin(u)))) for u in [j / 4 * math.tau for j in range(4)]])
            for i in range(8):
                for j in range(4): bm.faces.new((ring[i][j], ring[(i + 1) % 8][j], ring[(i + 1) % 8][(j + 1) % 4], ring[i][(j + 1) % 4]))
            _merge(bm, col); t += step; k += 1
        rest = t - L


def decal(name, o, d, w, up=(0, 0, 1), off=.005, roll=0):
    """декаль: луч из o по d в текущую часть, прямоугольник лежит на найденной грани"""
    x, y, pw, ph = ATL['dec'][name]; h = w * ph / pw; bm = X.CUR['bm']; bm.normal_update(); bv = BVHTree.FromBMesh(bm); hit = bv.ray_cast(V(o), V(d).normalized())
    if hit[0] is None: print('!! декаль мимо', name); return
    n = hit[1] if hit[1].dot(V(d)) < 0 else -hit[1]; u = V(up); rt = u.cross(n).normalized(); up2 = n.cross(rt)
    if roll: M = Matrix.Rotation(math.radians(roll), 3, n); rt = M @ rt; up2 = M @ up2
    place(name, hit[0] + n * off, rt * w / 2, up2 * h / 2)


def place(name, c, rt, up, uv=None):
    x, y, pw, ph = ATL['dec'][name]; S = ATL['size']; bm = X.CUR['bm']; L = bm.faces.layers.int['c']; ul = bm.loops.layers.uv['UVMap']; c, rt, up = V(c), V(rt), V(up)
    f = bm.faces.new([bm.verts.new(c + rt * a + up * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f[L] = -1
    for l, (a, b) in zip(f.loops, ((0, 1), (1, 1), (1, 0), (0, 0))): l[ul].uv = ((x + a * pw) / S, 1 - (y + b * ph) / S)


def _img(p, nonc):
    im = bpy.data.images.load(p); im.name = os.path.basename(p)[:-4]
    if nonc: im.colorspace_settings.name = 'Non-Color'
    im.pack(); return im


def _mats():
    n, D = ATL['name'], ATL['dir']; col = _img(os.path.join(D, n + '_c.png'), False); mr = _img(os.path.join(D, n + '_mr.png'), True)
    for nm in ('pal', 'decal'):
        m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); c = nt.nodes.new('ShaderNodeTexImage'); c.image = col; c.interpolation = 'Closest'
        ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        nt.links.new(c.outputs[0], mx.inputs[6]); nt.links.new(ca.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        if nm == 'pal':
            o = nt.nodes.new('ShaderNodeTexImage'); o.image = mr; o.interpolation = 'Closest'; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic'])
        else:
            g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; nt.links.new(c.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .55; b.inputs['Metallic'].default_value = 0
        X.MATS[nm] = m
    if SYR:
        m = X.MATS['pal'].copy(); m.name = 'syr'; X.MATS['syr'] = m; next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = SYR_A
    if GLV:
        m = bpy.data.materials.new('glowv'); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'; nt.links.new(ca.outputs[0], b.inputs['Base Color']); X.MATS['glowv'] = m
    for g in ('glow1', 'glow2'):
        k = bpy.data.materials.new(g); k.use_nodes = True; next(x for x in k.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = X.GLOW.get(g, (1, 1, 1, 1)); X.MATS[g] = k


def _uv(f, ul, key, edge, rnd):
    """развёртка грани: проекция на её плоскость, плотность DENS пикс/м, случайный сдвиг внутри плитки"""
    if key in SW:
        t, c = SW[key]; ox, oy = ATL['mat'][t]
        for i, l in enumerate(f.loops): l[ul].uv = ((ox + c % 4 * 110 + 55 + 30 * math.cos(i * 2.1)) / ATL['size'], 1 - (oy + c // 4 * 110 + 55 + 30 * math.sin(i * 2.1)) / ATL['size'])
        return
    S = ATL['size']; ox, oy = ATL['mat'][key]; n = f.normal; up = V((0, 0, 1)) if abs(n.z) < .9 else V((0, 1, 0))
    if edge:  # полоска кромки: U вдоль самой длинной стороны
        e = max(f.edges, key=lambda e: e.calc_length()); u = (e.verts[1].co - e.verts[0].co).normalized(); v = n.cross(u)
    else: u = up.cross(n).normalized(); v = n.cross(u)
    P = [(l.vert.co.dot(u) * DENS, -l.vert.co.dot(v) * DENS) for l in f.loops]; x0, y0 = min(p[0] for p in P), min(p[1] for p in P); w, h = max(p[0] for p in P) - x0, max(p[1] for p in P) - y0
    W, H = T - 16, (EDGE if edge else FACE) - 16; k = min(1, W / max(w, 1), H / max(h, 1)) if not edge else 1; kx, ky = (min(1, W / max(w, 1)), min(1, H / max(h, 1))) if edge else (k, k)
    sx, sy = 8 + rnd.random() * (W - w * kx), 8 + rnd.random() * (H - h * ky)
    if key == 'haz' and not edge: sy = 8 + (H - h * ky) / 2
    for l, (a, b) in zip(f.loops, P): l[ul].uv = ((ox + sx + (a - x0) * kx) / S, 1 - (oy + (FACE + 8 if edge else 0) + sy + (b - y0) * ky) / S)


def preview():
    """для рендера: светящиеся вершины — как на экране (в игре цвет вершин выводится без пересчёта)"""
    for k in ('pal', 'syr'):
        m = bpy.data.materials.get(k)
        if m and EMI: nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); mx = next(x for x in nt.nodes if x.type == 'MIX'); nt.links.new(mx.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = EMI
    m = bpy.data.materials.get('glowv')
    if m and 'gm' not in m.node_tree.nodes:
        nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); ca = next(x for x in nt.nodes if x.type == 'VERTEX_COLOR'); g = nt.nodes.new('ShaderNodeGamma'); g.name = 'gm'; g.inputs[1].default_value = 2.2
        nt.links.new(ca.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.05
        for l in list(b.inputs['Base Color'].links): nt.links.remove(l)
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)


def finish(out, rdir=None, views=(('34', 35, 12), ('front', 0, 4), ('side', 90, 4), ('back', 205, 14)), size=700, zoom=1.12, aoD=.8):
    for n in X.PARTS: pass
    _mats(); ids = X._ids(); np = len(X.PAL); objs = {}; allv, allf = [], []; rnd = random.Random(7)
    W = {}
    for k, P in X.PARTS.items():
        W[k] = (W[P['parent']] if P['parent'] else Matrix()) @ Matrix.Translation(P['pivot']) @ Euler([math.radians(a) for a in (P['rot'] or (0, 0, 0))]).to_matrix().to_4x4() @ Matrix.Translation(-P['pivot'])
        L = P['bm'].faces.layers.int['c']; o = len(allv); P['bm'].verts.index_update(); allv += [W[k] @ v.co for v in P['bm'].verts]; allf += [[v.index + o for v in f.verts] for f in P['bm'].faces if f[L] >= 0 and not (SYR_A < 1 and f[L] < np and X._ids()[f[L]] in SYR)]
    bvh = BVHTree.FromPolygons(allv, allf); dirs = []
    while len(dirs) < 22:
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    zmin, zmax = min(v.z for v in allv), max(v.z for v in allv); order = ('pal', 'decal', 'glow1', 'glow2', 'syr', 'glowv')
    for name, P in X.PARTS.items():
        bm = P['bm']; L = bm.faces.layers.int['c']; E = bm.faces.layers.int['e']; ul = bm.loops.layers.uv['UVMap']; bm.normal_update(); cl = bm.loops.layers.float_color.new('Col')
        if ZONE: aoD, zmin, zmax = ZONE(name)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4 and f[L] >= np])
        for f in bm.faces:
            ci = f[L]; dec = ci < 0; gl = ci >= np; kn = None if dec or gl else ids[ci]; f.material_index = 1 if dec else 2 + ci - np if gl else 5 if kn in GLV else 4 if kn in SYR else 0; nn = (W[name].to_3x3() @ f.normal).normalized()
            if gl:
                for i, l in enumerate(f.loops): l[ul].uv = (.5 + .4 * math.cos(i * 2.1), .5 + .4 * math.sin(i * 2.1))
            elif kn in GLV:
                for i, l in enumerate(f.loops): l[ul].uv = (.5 + .4 * math.cos(i * 2.1), .5 + .4 * math.sin(i * 2.1))
            elif not dec: _uv(f, ul, ids[ci], f[E], rnd)
            tone = rnd.uniform(.93, 1.04); ctr = f.calc_center_median()
            for l in f.loops:
                k = 1.0
                if not gl and name not in NOAO:
                    p = W[name] @ (l.vert.co + (ctr - l.vert.co) * .05) + nn * .014; ao = 0
                    for d in dirs:
                        h = bvh.ray_cast(p, d if d.dot(nn) > 0 else -d, aoD)
                        if h[0] is not None: ao += 1 - h[3] / aoD
                    k = max(globals().get('AOF', .14), 1 - ao / len(dirs) * 1.1) * (.84 + .16 * ((W[name] @ l.vert.co).z - zmin) / max(.01, zmax - zmin)) * (1 if dec else tone)
                    if LIT: k *= 1 - LIT * (.5 - .5 * nn.dot(V(LDIR).normalized()))
                l[cl] = (k ** .55, k, k ** 1.35, 1) if kn in WARM else (k, k, k, 1)
                if kn in GLV: t = (tone - .985) * 2.4 + 1; l[cl] = (*[min(1, v * t) for v in GLV[kn]], 1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bad = [f for f in bm.faces if f.calc_area() < 1e-8]; bmesh.ops.delete(bm, geom=bad, context='FACES_ONLY') if bad else None
        me = bpy.data.meshes.new(name); bmesh.ops.translate(bm, verts=bm.verts, vec=-P['pivot']); bm.to_mesh(me)
        for a in ('c', 'e'):
            if a in me.attributes: me.attributes.remove(me.attributes[a])
        used = sorted({p.material_index for p in me.polygons}); idx = [used.index(p.material_index) for p in me.polygons]
        for i in used: me.materials.append(X.MATS[order[i]])
        me.polygons.foreach_set('material_index', idx)
        me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0; ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); objs[name] = ob
    for name, P in X.PARTS.items():
        ob = objs[name]; pa = P['parent']; ob.location = P['pivot'] - (X.PARTS[pa]['pivot'] if pa else V())
        if P['rot']: ob.rotation_euler = [math.radians(a) for a in P['rot']]
        if pa: ob.parent = objs[pa]; ob.matrix_parent_inverse.identity()
    bpy.context.view_layer.update(); tri = {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in objs.items()}
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False)
    if ZONE: zmin, zmax = min(v.z for v in allv), max(v.z for v in allv)
    print('RESULT', os.path.basename(out), 'tris', sum(tri.values()), 'z', round(zmin, 3), round(zmax, 3), 'x', round(min(v.x for v in allv), 2), round(max(v.x for v in allv), 2), 'y', round(min(v.y for v in allv), 2), round(max(v.y for v in allv), 2), tri, 'КБ', os.path.getsize(out) // 1024)
    bpy.ops.wm.save_as_mainfile(filepath=out[:-4] + '.blend')
    if not rdir: return objs
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; preview()
    for g in ('glow1', 'glow2'):
        bb = next(x for x in X.MATS[g].node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); bb.inputs['Emission Color'].default_value = X.GLOW.get(g, (1, 1, 1, 1)); bb.inputs['Emission Strength'].default_value = 1.4; bb.inputs['Base Color'].default_value = (0, 0, 0, 1)
    sc.render.resolution_x = sc.render.resolution_y = size; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .21, .25, 1); bg.inputs[1].default_value = .9; sc.world = w
    for e, en, col in (((50, 0, 30), 3.0, (1, .95, .88)), ((70, 0, -120), 1.8, (.6, .75, 1)), ((25, 0, 170), 1.0, (1, .85, .75))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = col; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
    lo_, hi_ = [V([f(v[i] for v in allv) for i in range(3)]) for f in (min, max)]; c = (lo_ + hi_) / 2; R = max(hi_ - lo_) * zoom
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = R; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    for nm, az, el in views:
        a, e = math.radians(az), math.radians(el); cam.location = c + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R * 2; cd.clip_end = R * 6
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(rdir, os.path.basename(out)[:-4] + '_' + nm + '.png'); bpy.ops.render.render(write_still=True)
    return objs
