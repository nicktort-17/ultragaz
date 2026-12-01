# Пепсштейн «Последний акционер»: старик (HOST) и три машины (PH1 трон-паук, PH2 мех-костюм, PH3 паук-котёл).
# Лист — pipeline/pep/ref/sheet-03.png, контракт узлов — pipeline/pep/notes.md. Перёд −Y, верх Z, левая сторона +X.
# Старик — в метрах игры (рост 1.75), машины — в единицах фазы (игра умножает на PEP_SC: 1.3, 1.3, 1.12).
# Все четыре стоят в одном файле рядом (сдвиг OFF по X), атлас общий. Сборка: python blender/mob_build.py pep
import sys, os; R_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, R_)
import exch_lib as X
import mob_lib as ML
from mob_lib import *
TEX, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
reset('pep', TEX); ML.SYR_A = .17; C, S, PI, TAU = math.cos, math.sin, math.pi, math.tau; rn = random.Random(19)
SWN = ('blk', 'blud', 'bluk', 'hr1', 'hr2', 'shirt', 'shrd', 'dred', 'skind', 'tooth', 'hose', 'mouth', 'rub', 'white', 'cola', 'colr')
for i, n in enumerate(SWN): X.PAL[n] = (1, 1, 1, 0, .5); SW[n] = ('misc', i)
X.PAL['gls'] = (1, 1, 1, 0, .5); SW['gls'] = ('misc', 15); SYR.add('gls')
X.PAL['horn'] = (1, 1, 1, 0, .5); ATL['mat']['horn'] = ATL['mat']['ivo']; X.PAL['dkb'] = (1, 1, 1, 0, .5); SW['dkb'] = ('misc', 1)
glv(hot='#ff4a1e', amb='#ffb020', yel='#ffe48c', col='#b4580c', co2='#e08c1c', bub='#ffe0a0', eye='#ff9a14', lamp='#ff2c24', emb='#8c1408', wht='#fff6d8')
WARM.update(('skin', 'skind'))
OFF = dict(HOST=0, P1=30, P2=60, P3=100); DN = dict(HOST=300, P1=200, P2=150, P3=125); ZN = dict(HOST=(.40, -.62, 1.15), P1=(1.0, 0, 7), P2=(1.3, 0, 7.8), P3=(1.7, 0, 13))
def zone(name): x = X.PARTS[name]['pivot'].x; return ZN[min(OFF, key=lambda k: abs(OFF[k] - x))]
ML.ZONE = zone

_uv0 = ML._uv
def _uvz(f, ul, key, edge, rnd):          # плотность текстуры — своя у каждой зоны
    x = f.calc_center_median().x; z = min(OFF, key=lambda k: abs(OFF[k] - x)); ML.DENS = DN[z]; _uv0(f, ul, key, edge, rnd)
ML._uv = _uvz


# ---------- приёмы
def mir(s, P): return [(x * s, y, z) for x, y, z in P]
def HB(col, P, s=1, bev=.03): hull(col, mir(s, P), bev)
def empty(name, piv, par): part(name, piv, par)


def arc(a, b, c, n=7):
    """дуга Безье по трём точкам"""
    a, b, c = V(a), V(b), V(c); return [(a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t) for t in [i / (n - 1) for i in range(n)]]


def path(pts, step):
    pts = [V(p) for p in pts]; L = [0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    n = max(2, round(L[-1] / step)); out = []
    for k in range(n + 1):
        d = L[-1] * k / n; i = 0
        while i < len(pts) - 2 and L[i + 1] < d: i += 1
        t = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); out.append(pts[i].lerp(pts[i + 1], t))
    return out


def hose(pts, r, c0='hose', c1='dred', n=8):
    """гофрошланг: бочонки и перетяжки"""
    P = path(pts, r * 2.1); Q, R, K = [], [], []
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]
        for t, k, c in ((.06, .92, c0), (.30, 1.08, c0), (.70, 1.08, c0), (.94, .92, c1)): Q.append(P[i] + d * t); R.append(r * k); K.append(c)
    worm(K, Q, R, n)


def pipe(col, pts, r, n=8, joints='stl'):
    tube(col, pts, r, n)
    for p in pts[1:-1]: ball(joints, p, r * 1.25, 1)


def spike(col, a, b, r, n=4, rot=0.):
    a, b = V(a), V(b); d = (b - a).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix(); bm = bmesh.new()
    R = [bm.verts.new(a + q @ V((C(rot + i / n * TAU) * r, S(rot + i / n * TAU) * r, 0))) for i in range(n)]; t = bm.verts.new(b)
    for i in range(n): bm.faces.new((R[i], R[(i + 1) % n], t))
    bm.faces.new(R[::-1]); ML._merge(bm, col)


def ring(col, c, ax, r0, r1, h, n=16, seg=None):
    """кольцо-труба: ось ax, внутренний и внешний радиус, толщина h; seg — (a0, a1) дуга"""
    q = V(ax).to_track_quat('Z', 'Y').to_matrix(); c = V(c); a0, a1 = seg or (0, TAU); m = n if seg is None else n + 1; rows = []
    for i in range(m):
        a = a0 + (a1 - a0) * i / n; u = V((C(a), S(a), 0)); rows.append([c + q @ (u * r + V((0, 0, z))) for r, z in ((r0, -h / 2), (r1, -h / 2), (r1, h / 2), (r0, h / 2))])
    if seg is None: rows.append([p.copy() for p in rows[0]])
    skin(rows, lambda i, j: col, None if seg is None else col, None if seg is None else col)


def drum(col, a, b, r, n=14, rim=None, rr=1.08, w=.12):
    """бочка с ободами"""
    cyl(col, a, b, r, r, n); a, b = V(a), V(b); d = b - a
    if rim:
        for t in (0, 1): p = a + d * t; u = d.normalized() * (w / 2); cyl(rim, p - u, p + u, r * rr, r * rr, n)


def tank(c, r, h, n=10, fill=.6, cap='stl', up=(0, 0, 1)):
    """стеклянная колба с колой: c — низ; пузырьки — светящиеся кубики"""
    c = V(c); u = V(up).normalized(); ov = r * .12; cyl('gls', c + u * ov, c + u * (h - ov), r, r, n); cyl('col', c + u * ov * .5, c + u * h * fill, r * .86, r * .86, n); cyl('co2', c + u * h * fill, c + u * (h * fill + r * .08), r * .86, r * .86, n)
    for t, k in ((0, 1.16), (1, 1.16)): p = c + u * h * t; cyl(cap, p - u * r * .22, p + u * r * .22, r * k, r * k, n)
    for a in range(4): an = a * PI / 2 + PI / 4; q = u.to_track_quat('Z', 'Y').to_matrix() @ V((C(an), S(an), 0)) * r * 1.06; cyl(cap, c + q, c + q + u * h, r * .07, r * .07, 4)
    for i in range(7): an = rn.uniform(0, TAU); q = u.to_track_quat('Z', 'Y').to_matrix() @ V((C(an), S(an), 0)) * r * .86; s = r * rn.uniform(.10, .18); box('bub', c + q + u * h * rn.uniform(.12, fill + .1), (s, s, s), bev=0)


def bolt6(c, d, r, col='stl'): bolts(col, [c], r, d, r * .7)


def grille(c, w, h, n, d=.12, frame='ivo', bars='drk', y=-1):
    """топка: рамка, раскалённое нутро, прутья; лицом в y·Y"""
    x, yy, z = c; t = w * .10; box('emb', (x, yy + y * -.02, z), (w, d, h), bev=0)
    for i in range(n): k = -w / 2 + w * (i + .5) / n; box('hot' if i % 2 else 'amb', (x + k, yy + y * d * .45, z), (w / n * .62, d * .3, h * .96), bev=0); box('yel', (x + k, yy + y * d * .58, z), (w / n * .24, d * .12, h * .8), bev=0)
    for i in range(n + 1): k = -w / 2 + w * i / n; box(bars, (x + k, yy + y * d * .75, z), (w / n * .24, d * .4, h * 1.02), bev=0)
    for q in (1, -1): box(frame, (x + q * (w / 2 + t / 2), yy + y * d * .5, z), (t, d * 1.5, h + t * 2), bev=t * .2); box(frame, (x, yy + y * d * .5, z + q * (h / 2 + t / 2)), (w + t * .5, d * 1.5, t), bev=t * .2)


def piston(a, b, r, body='red', rod='stl', k=.55):
    a, b = V(a), V(b); m = a.lerp(b, k); cyl(body, a, m, r, r, 8); cyl('drk', m - (b - a).normalized() * r * .3, m + (b - a).normalized() * r * .3, r * 1.18, r * 1.18, 8); cyl(rod, m, b, r * .55, r * .55, 8)


def ik(h, dy, Lu, Ll):
    """как pepIK2 в игре: наклон бедра и сгиб колена (рад)"""
    D = min(Lu + Ll - .001, math.hypot(h, dy)); fu, fv = h, dy; a = (Lu * Lu - Ll * Ll + D * D) / (2 * D); hh = math.sqrt(max(0, Lu * Lu - a * a)); nx, ny = -fv / D, fu / D
    if ny < 0: nx, ny = -nx, -ny
    kx, ky = a * fu / D + hh * nx, a * fv / D + hh * ny; p = math.atan2(ky, kx); return p, p - math.atan2(fv - ky, fu - kx) - PI / 2


for f in ('host', '1', '2', '3'):
    before = set(X.PARTS); fn = os.path.join(R_, 'mob_pep_%s.py' % f)
    if not os.path.exists(fn): continue
    exec(compile(open(fn, encoding='utf8').read(), fn, 'exec')); z = 'HOST' if f == 'host' else 'P' + f
    for k in X.PARTS:
        if k not in before: shift(k, (OFF[z], 0, 0))

def declash(name, eps=.0012):
    """совпавшие грани одного направления у разных островов: меньший остров отодвигается по нормали"""
    from mathutils.geometry import intersect_point_tri_2d, intersect_line_line_2d
    bm = X.PARTS[name]['bm']; L = bm.faces.layers.int['c']; isl = {}; n = 0; size = []
    for f in bm.faces:
        if f in isl: continue
        st = [f]; isl[f] = n; c = 0
        while st:
            g = st.pop(); c += 1
            for e in g.edges:
                for h in e.link_faces:
                    if h not in isl: isl[h] = n; st.append(h)
        size.append(c); n += 1
    bm.normal_update(); G = {}; k = {'HOST': .0035, 'P1': .006, 'P2': .007, 'P3': .009}[min(OFF, key=lambda z: abs(OFF[z] - X.PARTS[name]['pivot'].x))]
    for f in bm.faces:
        if f[L] < 0 or f.calc_area() < 1e-6: continue
        q = f.normal; d = q.dot(f.verts[0].co); key = (round(q.x * 4 + .13), round(q.y * 4 + .13), round(q.z * 4 + .13))
        for dd in (int(math.floor(d / .004)), int(math.floor(d / .004)) + 1): G.setdefault((key, dd), []).append((f, d))
    mv = {}
    for L_ in G.values():
        for i in range(len(L_)):
            for j in range(i + 1, len(L_)):
                (a, da), (b, db) = L_[i], L_[j]
                if isl[a] == isl[b] or abs(da - db) > eps or a.normal.dot(b.normal) < .9995: continue
                q = a.normal; u = q.orthogonal().normalized(); w = q.cross(u); A = [(v.co.dot(u), v.co.dot(w)) for v in a.verts]; B = [(v.co.dot(u), v.co.dot(w)) for v in b.verts]
                if max(x for x, _ in A) < min(x for x, _ in B) + 1e-4 or max(x for x, _ in B) < min(x for x, _ in A) + 1e-4 or max(y for _, y in A) < min(y for _, y in B) + 1e-4 or max(y for _, y in B) < min(y for _, y in A) + 1e-4: continue
                t = isl[a] if size[isl[a]] <= size[isl[b]] else isl[b]; mv.setdefault(t, {})[tuple(round(c, 2) for c in q)] = q.copy()
    if mv:
        by = {}
        for f, i in isl.items():
            if i in mv: by.setdefault(i, set()).update(f.verts)
        for i, qs in mv.items():
            d = V()
            for q in qs.values(): d += q * k * (1 + .13 * (i % 7))
            for v in by[i]: v.co += d
    return len(mv)


for k_ in X.PARTS:
    for _ in range(3):
        if not declash(k_): break
finish(os.path.join(OUT, 'pep.glb'), None)
