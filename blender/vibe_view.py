# Вид уровня 2 с тем же светом, что в игре: сетка освещённости из dev/parts/vibe.json (копия ugBake из glow.js на numpy) + тот же пост.
#   blender -b <ug_mob>/l2kit.blend -P blender/vibe_view.py -- <папка вывода> [имена видов]
import bpy, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'l2_view.py'), encoding='utf8').read(); __file__ = os.path.join(HERE, 'l2_view.py')
VS, VID = os.environ.get('VIBE_SCENE'), os.environ.get('VIBE_ID', 'l2'); src = src.replace("('cop', 'tnk', 'tile', 'stl', 'grt', 'brk', 'cei', 'pit', 'crt', 'stp')", repr(['pit'] + sorted(f[:-4] for f in os.listdir(os.path.join(sys.argv[sys.argv.index('--') + 1], 'retro')) if f.endswith('.png') and f[:2] != 'r_' and f != 'sheet.png')))
if VS: src = src.replace("os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts', 'l2_map.json')", repr(VS))      # другая сцена: json с теми же полями
exec(src.split("for x, y, z, c, i, d in S['lights']")[0]); C = json.load(open(os.path.join(HERE, '..', 'dev', 'parts', 'vibe.json'), encoding='utf8'))[VID]
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
for o in [o for o in col.objects if o.name.startswith('B_') or o.name.startswith('tank')]: bpy.data.objects.remove(o)
mb = S['mapB']; B = [mb[0] - 2, mb[1] + 2, *C['y'], mb[2] - 2, mb[3] + 2]; W = np.array([B[1] - B[0], B[3] - B[2], B[5] - B[4]], float); OG = np.array([B[0], B[2], B[4]], float)
for c in (2, 2.5, 3, 3.5, 4, 5):
    if np.prod(np.ceil(W / c) + 1) <= 130000: break
N = (np.ceil(W / c) + 1).astype(int); on = np.ceil(W).astype(int); O = np.zeros(on, bool); O2 = np.zeros(on, bool)
t = S['tank']; TB = []
for i in range(96):
    a = (i + .5) / 96 * math.tau; segs = [(0, t['h'])]
    for cc, y0, y1 in t['gaps']:
        if abs((a - cc + math.pi) % math.tau - math.pi) < 3.1 / t['r']: segs = [(0, y0), (y1, t['h'])]
    for y0, y1 in segs: TB.append([t['x'] + math.sin(a) * (t['r'] + .4), y0, t['z'] + math.cos(a) * (t['r'] + .4), 1, y1 - y0, 1, 'x'])
for b in S['boxes'] + TB:
    lo = np.array([b[0] - b[3] / 2, b[1], b[2] - b[5] / 2]) - OG; hi = np.array([b[0] + b[3] / 2, b[1] + b[4], b[2] + b[5] / 2]) - OG; i = np.floor(lo + .3).astype(int); j = np.floor(hi - .3).astype(int); m = j < i; i[m] = j[m] = np.floor((lo + hi) / 2)[m].astype(int); i = np.maximum(i, 0); j = np.minimum(j, on - 1)
    if (j >= i).all():
        O[i[0]:j[0] + 1, i[1]:j[1] + 1, i[2]:j[2] + 1] = 1
        if b[6] not in ('cei', 'ceil', 'exceil', 'salceil'): O2[i[0]:j[0] + 1, i[1]:j[1] + 1, i[2]:j[2] + 1] = 1


def occ(P, Q=None): k = np.floor(P - OG).astype(int); ok = ((k >= 0) & (k < on)).all(-1); r = np.zeros(P.shape[:-1], bool); kk = k[ok]; r[ok] = (O if Q is None else Q)[kk[:, 0], kk[:, 1], kk[:, 2]]; return r
def clear(P, T):
    d = T - P; L = np.linalg.norm(d, axis=1); r = np.ones(len(P), bool); n = np.floor((L - 1.1) / .9).astype(int)
    for i in range(1, max(n.max(initial=0), 0) + 1): k = np.where(r & (i <= n))[0]; r[k] = ~occ(P[k] + d[k] * (((.55 + (i - .5) * .9) / L[k])[:, None]))
    return r
g = np.stack(np.meshgrid(*[np.arange(n) for n in N], indexing='ij'), -1).reshape(-1, 3); P = OG + g * c; solid = occ(P); E = np.zeros((len(P), 3)); D = np.zeros((len(P), 4)); A = np.zeros(len(P)); fr = np.where(~solid)[0]
DR = [np.array(d) / math.sqrt(sum(map(abs, d))) for d in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)] if sum(map(abs, d)) in (1, 3)]
for d in DR:
    q = np.full(len(fr), .6); alive = np.ones(len(fr), bool)
    for _ in range(8): k = np.where(alive & (q < 7))[0]; h = occ(P[fr[k]] + d * q[k][:, None]); alive[k[h]] = 0; q[k[~h]] += .95
    A[fr] += np.minimum(1, q / 7)
A = np.minimum(1, A / len(DR) * 1.22); LS = []
for x, y, z, cc, i, d in S['lights'] + [[x, H - 3.6, z, cl, .45, L * 2 + 8] for x, H, z, L, cl in S['hang']]:
    h = '#%06x' % cc
    for Z in C['z']:
        if Z.get('c') and Z['b'][0] < x < Z['b'][1] and Z['b'][2] < z < Z['b'][3]:
            a = rgb(h)
            if not any(np.abs(rgb(k) - a).sum() < .35 for k in C.get('keep', [])) and a[0] >= a[2]: h = a + (rgb(Z['c']) - a) * .85
            break
    LS.append([x, y, z, h if not isinstance(h, str) else rgb(h), i, d, 0, 0, 0])
LS += [[*l[:3], rgb(l[3]), *l[4:]] for l in C['L']]
LS += [[x + math.sin(q) * .8, y + .1, z + math.cos(q) * .8, rgb('#ffa83c'), .34, 8, 0, 0, 0] for x, y, z, q in S.get('ports', [])]
for p in S['props']:
    if p[0] in C.get('props', {}): q = C['props'][p[0]]; LS.append([p[1] + math.sin(p[4]) * q[3], p[2] + q[4], p[3] + math.cos(p[4]) * q[3], rgb(q[0]), q[1], q[2], q[5] if len(q) > 5 else 0, 0, q[6] if len(q) > 6 else 0])
for p in S['pools'] if C.get('pools') else []: r = p['r']; LS.append([(r[0] + r[1]) / 2, p['lo'] + .5, (r[2] + r[3]) / 2, rgb(C['pools'][0]), C['pools'][1], C['pools'][2], max(0, (r[1] - r[0]) / 2 - 1.5), 0, max(0, (r[3] - r[2]) / 2 - 1.5)])
for lx, ly, lz, cl, li, R, hx, hy, hz in LS:
    ce = np.array([lx, ly, lz], float); he = np.array([hx, hy, hz], float); near = np.clip(P[fr], ce - he, ce + he); d = near - P[fr]; L = np.linalg.norm(d, axis=1); k = np.where((L < R) & (L > 1e-3))[0]
    if not len(k): continue
    k = k[clear(P[fr[k]], near[k])]; f = (1 - L[k] / R) ** 1.45 * li * C['gk']; w = f * (cl @ np.array([.3, .59, .11]) + .05); q = fr[k]; E[q] += cl * f[:, None]; D[q, :3] += d[k] * (w / np.maximum(L[k], .3))[:, None]; D[q, 3] += w
for Z in C['z']: q = fr[(P[fr, 0] >= Z['b'][0]) & (P[fr, 0] <= Z['b'][1]) & (P[fr, 2] >= Z['b'][2]) & (P[fr, 2] <= Z['b'][3])]; f = Z['ai'] * (.3 + .7 * A[q]); E[q] += rgb(Z['amb']) * f[:, None]; D[q, 3] += f * .3
V_ = np.concatenate([E, D, A[:, None]], 1).reshape(*N, 8); so = solid.reshape(*N)
for _ in range(2):
    s0 = so.copy(); acc = np.zeros_like(V_); cnt = np.zeros(tuple(N))
    for ax in range(3):
        for sh in (1, -1): m = ~np.roll(s0, sh, ax); acc += np.roll(V_, sh, ax) * m[..., None]; cnt += m
    k = s0 & (cnt > 0); V_[k] = acc[k] / cnt[k][:, None]; so[k] = 0
V_[..., 3:6] /= np.maximum(V_[..., 6:7], 1e-4); V_[..., :3] = np.minimum(V_[..., :3], 2.6); print('свет', LS.__len__(), 'ламп, сетка', N, 'среднее', E[fr].mean(0))
SUN = np.array(S.get('sun', [8, 40, 6.]), float); SUN /= np.linalg.norm(SUN); sh = rgb(C['sh']) * .85; HM = [rgb(C['hemi'][0]), rgb(C['hemi'][1])]


def lit(p, n):
    g = np.clip((p + n * c * .6 - OG) / c, 0, N - 1.001); i = np.floor(g).astype(int); f = g - i; v = 0
    for a in range(8): o_ = np.array([a & 1, a >> 1 & 1, a >> 2]); w = np.prod(np.where(o_, f, 1 - f), 1); k = np.minimum(i + o_, N - 1); v = v + V_[k[:, 0], k[:, 1], k[:, 2]] * w[:, None]
    d = v[:, 3:6]; l = np.linalg.norm(d, axis=1); k = (n * d).sum(1) / np.maximum(l, .01); l = np.minimum(1, l); e = v[:, :3] * (.8 * (1 - l) + l * (.16 + 1.1 * np.maximum(0, k * .62 + .38)))[:, None]; e = e / (1 + .34 * e.max(1, keepdims=True)); ao = v[:, 7]; ao = ao * ao * (3 - 2 * ao); hk = (n[:, 1] * .5 + .5)[:, None]
    hemi = (HM[1] * (1 - hk) + HM[0] * hk) * C['hemi'][2]; am = 1 + C['ao'] * ((sh[None] * (1 - ao[:, None]) + ao[:, None]) - 1); s = np.maximum(0, n @ SUN); k = np.where(s > 0)[0]
    for t_ in np.arange(1.2, 34 if S.get('sun') else 16, 1): k = k[~occ(p[k] + n[k] * .4 + SUN * t_, O2)]
    m = np.zeros(len(p)); m[k] = 1; return np.clip(e + hemi * am + rgb(C['sun'][0]) * C['sun'][1] * (s * m)[:, None], 0, 4)


def em(name, img=None, k=1.0):
    """излучение = текстура × цвет вершин × свет, потом туман по расстоянию до камеры"""
    m = bpy.data.materials.new(name); m.use_nodes = True; T_ = m.node_tree; T_.nodes.clear(); L = T_.links.new; N_ = T_.nodes.new; o = N_('ShaderNodeOutputMaterial'); e = N_('ShaderNodeEmission'); a = N_('ShaderNodeAttribute'); a.attribute_name = 'lit'; x = a.outputs[0]
    def mul(p, q): z = N_('ShaderNodeMix'); z.data_type = 'RGBA'; z.blend_type = 'MULTIPLY'; z.clamp_result = False; z.inputs[0].default_value = 1; L(p, z.inputs[6]); L(q, z.inputs[7]); return z.outputs[2]
    if img: ti = N_('ShaderNodeTexImage'); ti.image = img; ti.interpolation = 'Closest'; x = mul(x, ti.outputs[0])
    f = N_('ShaderNodeCameraData'); mr = N_('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value, mr.inputs[2].default_value = C['fog'][1:]; L(f.outputs['View Distance'], mr.inputs[0]); z = N_('ShaderNodeMix'); z.data_type = 'RGBA'; z.clamp_result = False; L(mr.outputs[0], z.inputs[0]); L(x, z.inputs[6]); z.inputs[7].default_value = (*rgb(C['fog'][0]), 1); L(z.outputs[2], e.inputs[0]); e.inputs[1].default_value = k; L(e.outputs[0], o.inputs[0]); return m
def setlit(me, cols): at = me.color_attributes.get('lit') or me.color_attributes.new('lit', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.concatenate([cols, np.ones((len(cols), 1))], 1).astype(np.float32).ravel())
IMG = {k: next(n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE') for k, m in T.items() if k != 'hz'}
for im in IMG.values(): im.colorspace_settings.name = 'Non-Color'
Q = collections.defaultdict(lambda: [[], [], []])


def face(k, o, u, v, n, lo=None, hi=None, s=4):
    nu, nv = max(1, round(np.linalg.norm(u))), max(1, round(np.linalg.norm(v))); a, b = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); a, b = a.ravel(), b.ravel(); q = np.stack([o + u * ((a + x) / nu)[:, None] + v * ((b + y) / nv)[:, None] for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); Q[k][0].append(q.reshape(-1, 3)); Q[k][1].append(np.tile(n, (len(a) * 4, 1)))
    p = q.reshape(-1, 3); a_, b_ = (2, 1) if abs(n[0]) > .5 else (0, 2) if abs(n[1]) > .5 else (0, 1); fu = n[0] > 0 or n[2] < 0; fv = n[1] > 0; U_ = (hi[a_] - p[:, a_]) if fu else (p[:, a_] - lo[a_]); V__ = (hi[b_] - p[:, b_]) if fv else (p[:, b_] - lo[b_]); su, sv = (s, s) if s else (hi[a_] - lo[a_], hi[b_] - lo[b_]); Q[k][2].append(np.stack([U_ / su, V__ / sv], 1))      # развёртка как у wbox
for b in S['boxes'] + S['deco']:
    if not b[6]: continue
    ce = np.array([b[0], b[1] + b[4] / 2, b[2]]); h = np.array([b[3], b[4], b[5]]) / 2
    for ax in range(3):
        for s in (-1, 1): n = np.zeros(3); n[ax] = s; u, v = np.zeros(3), np.zeros(3); u[(ax + 1) % 3] = 2 * h[(ax + 1) % 3]; v[(ax + 2) % 3] = 2 * h[(ax + 2) % 3]; face(b[6], ce + n * h - u / 2 - v / 2, u, v, n, ce - h, ce + h, b[8] if len(b) > 8 else 4)
for i in range(72):
    a0, a1 = i / 72 * math.tau, (i + 1) / 72 * math.tau; am = (a0 + a1) / 2; segs = [(0, t['h'])]
    for cc, y0, y1 in t['gaps']:
        if abs((am - cc + math.pi) % math.tau - math.pi) < 3.1 / t['r']: segs = [(0, y0), (y1, t['h'])]
    for y0, y1 in segs:
        pt = lambda a, y: np.array([t['x'] + math.sin(a) * t['r'], y, t['z'] + math.cos(a) * t['r']]); ny = max(1, round((y1 - y0) / 1.5))
        for j in range(ny): ya, yb = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny; Q['tnk'][0].append(np.array([pt(a0, ya), pt(a1, ya), pt(a1, yb), pt(a0, yb)])); Q['tnk'][1].append(np.tile([-math.sin(am), 0, -math.cos(am)], (4, 1))); Q['tnk'][2].append(np.array([[a0 * t['r'], ya], [a1 * t['r'], ya], [a1 * t['r'], yb], [a0 * t['r'], yb]]) / 4)
for k, (a, b, u) in Q.items():
    p, n, u = np.concatenate(a), np.concatenate(b), np.concatenate(u); me = bpy.data.meshes.new('Q_' + k); nq = len(p) // 4; me.vertices.add(len(p)); me.vertices.foreach_set('co', (p * [1, -1, 1] if False else np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)).astype(np.float32).ravel()); me.loops.add(len(p)); me.loops.foreach_set('vertex_index', np.arange(len(p), dtype=np.int32)); me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, len(p), 4, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', u.astype(np.float32).ravel()); L_ = lit(p, n); FL = dict(hz=(.95, .62, .06), redp=(.83, .08, .16), neon=(1, .16, .23), gold=(.86, .62, .24), bulb=(1, .86, .56)); L_ = np.ones_like(L_) if k in ('neon', 'bulb') else L_; L_ = L_ * np.array(FL[k]) if k in FL else L_ * rgb(k[5:]) if k[:5] == 'FLAT:' else L_; setlit(me, L_); me.materials.append(em('E_' + k, IMG.get(k) or (None if k in FL or k[:5] == 'FLAT:' else IMG['stl']))); col.objects.link(bpy.data.objects.new('Q_' + k, me))
def addmesh(nm, p, n, u, f, mt, tint=None, full=0):
    me = bpy.data.meshes.new(nm); me.from_pydata([(a, -c_, b_) for a, b_, c_ in p], [], f); vi = np.array([i for q in f for i in q]); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(u, np.float32)[vi].ravel()); L_ = np.ones((len(p), 3)) if full else lit(np.array(p, float), np.array(n, float)); L_ = L_ * (rgb(tint) if tint else 1); setlit(me, L_[vi]); me.materials.append(mt); col.objects.link(bpy.data.objects.new(nm, me))
EM = {}
def emt(t, alpha=0):
    if t[:5] == 'FLAT:' and (t, alpha) not in EM: EM[t, alpha] = em('C_flat')
    if (t, alpha) not in EM:
        m = EM[t, alpha] = em('C_' + t, IMG[t])
        if alpha: T_ = m.node_tree; o_ = next(x for x in T_.nodes if x.type == 'OUTPUT_MATERIAL'); e_ = next(x for x in T_.nodes if x.type == 'EMISSION'); ti = next(x for x in T_.nodes if x.type == 'TEX_IMAGE'); mx = T_.nodes.new('ShaderNodeMixShader'); tr = T_.nodes.new('ShaderNodeBsdfTransparent'); T_.links.new(ti.outputs[1], mx.inputs[0]); T_.links.new(tr.outputs[0], mx.inputs[1]); T_.links.new(e_.outputs[0], mx.inputs[2]); T_.links.new(mx.outputs[0], o_.inputs[0])
    return EM[t, alpha]
COLA_ = None
for x, y, z, r0, r1, h, ax, t_, ru, rv, tint, cap in S.get('cyl', []):      # r0 — верх, r1 — низ, как у CylinderGeometry
    n_ = 24 if max(r0, r1) < 2 else 40; m_ = max(1, round(h / 1.2)); P_, N_, U_, F_ = [], [], [], []
    for j in range(m_ + 1):
        for i in range(n_ + 1): a = i / n_ * math.tau; rr = r0 + (r1 - r0) * j / m_; v = (math.sin(a) * rr, h / 2 - h * j / m_, math.cos(a) * rr); k = (math.sin(a), 0, math.cos(a)); ro = (lambda q: q) if ax == 'y' else (lambda q: (q[0], -q[2], q[1])) if ax == 'z' else (lambda q: (-q[1], q[0], q[2])); v, k = ro(v), ro(k); P_.append((v[0] + x, v[1] + y, v[2] + z)); N_.append(k); U_.append((i / n_ * ru, (1 - j / m_) * rv))
    F_ = [(j * (n_ + 1) + i, (j + 1) * (n_ + 1) + i, (j + 1) * (n_ + 1) + i + 1, j * (n_ + 1) + i + 1) for j in range(m_) for i in range(n_)]
    if t_ == 'COLA': COLA_ = COLA_ or em('COLA_'); addmesh('cy', P_, N_, U_, F_, COLA_, '#8c2c0c')
    else: addmesh('cy', P_, N_, U_, F_, emt(t_), t_[5:] if t_[:5] == 'FLAT:' else tint)
for q in S.get('quad', []):
    x, y, z, w_, h_, ry, t_, full, flat = q[:9]; ru, rv = (q[9], q[10]) if len(q) > 10 else (1, 1); md = q[11] if len(q) > 11 else ''; nu, nv = min(60, max(1, round(w_))), min(60, max(1, round(h_))); s_, c_ = math.sin(ry), math.cos(ry); P_, N_, U_ = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1): a, b_ = (i / nu - .5) * w_, (j / nv - .5) * h_; P_.append((x + c_ * a, y + b_, z - s_ * a) if not flat else (x + a, y, z - b_) if flat > 0 else (x + a, y, z + b_)); N_.append((s_, 0, c_) if not flat else (0, flat, 0)); U_.append((i / nu * ru + (q[12] if len(q) > 12 else 0), j / nv * rv + (q[13] if len(q) > 13 else 0)))
    F_ = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    if md == 'disc': F_ = [f for f in F_ if math.hypot(sum(P_[k][0] for k in f) / 4 - x, sum(P_[k][2] for k in f) / 4 - z) < w_ / 2]
    addmesh('qd', P_, N_, U_, F_, emt(t_, md == 'alpha'), t_[5:] if t_[:5] == 'FLAT:' else None, full)
KM = {}
for o in [o for o in col.objects if o.name.startswith('p')]:
    me = o.data
    if not me.materials or o.name.startswith('pool'): continue
    me = me.copy(); nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); M_ = np.array(o.matrix_basis); p = (co.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3])[vi]; nn = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nn); nn = nn.reshape(-1, 3) @ np.linalg.inv(M_[:3, :3]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-6)[:, None]; y = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); L_ = lit(y(p), y(nn)); vc = [a for a in me.color_attributes if a.name != 'lit']; ml = [m.name if m else '' for m in me.materials]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); gl = np.repeat(np.array([x.lower().startswith('glow') for x in ml])[mi], lt); L_[gl] = 1.25
    if vc:
        a = vc[0]; k = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', k); k = k.reshape(-1, 4)[:, :3]; k = k[vi] if a.domain == 'POINT' else k; L_ = L_ * np.where(gl[:, None], k, k)
    setlit(me, L_)
    for i, m in enumerate(list(me.materials)):
        if m and m.name not in KM: ti = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]; KM[m.name] = em('K_' + m.name, ti[0] if ti and not m.name.lower().startswith('glow') else None); [setattr(x.colorspace_settings, 'name', 'Non-Color') for x in ti[:1]]
        me.materials[i] = KM.get(m.name) if m else None
    o.data = me
for m, cl in ((SYR, (.92, .42, .05)), (FALL, (.98, .55, .12))): T_ = m.node_tree; b = next(x for x in T_.nodes if x.type == 'BSDF_PRINCIPLED'); e = T_.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*cl, 1); T_.links.new(e.outputs[0], next(x for x in T_.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
w = bpy.data.worlds.new('w'); sc.world = w; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (*rgb(C['bg']), 1); 
if S.get('sky'):      # небо: [[высота −1..1, цвет], ...]
    nt = w.node_tree; tc_ = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cr_ = nt.nodes.new('ShaderNodeValToRGB'); mr_ = nt.nodes.new('ShaderNodeMapRange'); mr_.inputs[1].default_value = -.2; mr_.inputs[2].default_value = 1; nt.links.new(tc_.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], mr_.inputs[0]); nt.links.new(mr_.outputs[0], cr_.inputs[0]); nt.links.new(cr_.outputs[0], bg.inputs[0]); E_ = cr_.color_ramp.elements
    while len(E_) < len(S['sky']): E_.new(.5)
    for e_, (h_, c_) in zip(E_, S['sky']): e_.position = (h_ + .2) / 1.2
    for e_, (h_, c_) in zip(sorted(E_, key=lambda q: q.position), S['sky']): e_.color = (*rgb(c_), 1)
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Raw'; sc.render.resolution_x, sc.render.resolution_y = 1120, 630; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
exec("cd = " + src.split("\ncd = ")[1].split('\nfor n, (a, b) in VW')[0]); G_ = C['g']
if S.get('views'): VW = {k: tuple(map(tuple, v)) for k, v in S['views'].items()}


def blur(a, r):
    for ax in (0, 1):
        k = np.exp(-np.linspace(-2, 2, 2 * r + 1) ** 2); k /= k.sum(); a = np.stack([np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, 'edge'), k, 'valid'), ax, a[..., i]) for i in range(3)], -1)
    return a


def post(f, out):
    im = bpy.data.images.load(f); w_, h_ = im.size; c_ = np.empty(w_ * h_ * 4, np.float32); im.pixels.foreach_get(c_); c_ = np.clip(c_.reshape(h_, w_, 4)[::-1, :, :3], 0, 1); v = c_.max(2) * .6 + c_ @ np.array([.299, .587, .114]) * .4; th = C.get('bl', [.36, .45, .96])[2]; k = np.clip((v - th) / .01, 0, 1)[..., None]; s_ = (c_ * k)[::2, ::2]; bl = sum(blur(s_, r) for r in (3, 8, 18, 36)) / 4 * C.get('bl', [.36, .45, .96])[0] * 2.0; c_ = np.minimum(1, c_ + np.repeat(np.repeat(bl, 2, 0), 2, 1)[:h_, :w_])
    c_ = c_ * G_['exp']; lu = np.array([.299, .587, .114]); l = (c_ @ lu)[..., None]; mx, mn = c_.max(2, keepdims=True), c_.min(2, keepdims=True); c_ = np.maximum(0, l + (c_ - l) * (G_['sat'] + G_['vib'] * (1 - (mx - mn) / np.maximum(mx, .02)))); c_ = c_ + (c_ * c_ * (3 - 2 * np.minimum(c_, 1)) - c_) * G_['con'] * (c_ <= 1); l = np.clip(c_ @ lu, 0, 1)[..., None]; c_ = c_ + np.array(G_['sh']) * (1 - l) ** 2; c_ = c_ * (1 + (np.array(G_['hi']) - 1) * l) * np.array([1.02, 1, .98]); Y, X = np.mgrid[0:h_, 0:w_]; d = np.hypot(X / w_ - .5, Y / h_ - .5); k = np.clip((d - .35) / .5, 0, 1); c_ = c_ * (1 - G_['vig'] * k * k * (3 - 2 * k))[..., None]; by = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47, (h_ // 4 + 1, w_ // 4 + 1))[:h_, :w_, None]; c_ = np.clip(np.floor(c_ * 48 + .5 + by * .9) / 48, 0, 1)
    o_ = bpy.data.images.new('o', w_, h_); o_.colorspace_settings.name = 'Non-Color'; o_.pixels.foreach_set(np.concatenate([c_[::-1], np.ones((h_, w_, 1))], 2).astype(np.float32).ravel()); o_.filepath_raw = out; o_.file_format = 'PNG'; o_.save()


for n, (a, b) in VW.items():
    if WANT and n not in WANT: continue
    cam.location = G(*a); cam.rotation_euler = (G(*b) - G(*a)).to_track_quat('-Z', 'Y').to_euler(); f = os.path.join(OUT, 'vb_%s.exr' % n); sc.render.filepath = f; bpy.ops.render.render(write_still=True); post(f, os.path.join(OUT, 'vb_%s.png' % n))
print('RESULT', len(KM))
