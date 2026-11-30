# Вид острова без игры: сцена и свет — vibe_view.py (карта dev/parts/l4_map.json через l4_scene.py), рельеф — высоты из l4_gen.py,
# вода — настоящие шейдеры из dev/parts/isle_water.js через модуль gpu.
#   VIBE_ID=l4 VIBE_SCENE=<ug_mob>/l4_scene.json blender -b <ug_mob>/l4kit.blend -P blender/isle_view.py -- <папка вывода> [виды];  SEA_T — время
import bpy, gpu, os, re, sys
gpu.init(); HERE0 = os.path.dirname(os.path.abspath(__file__)); VSRC = open(os.path.join(HERE0, 'vibe_view.py'), encoding='utf8').read(); __file__ = os.path.join(HERE0, 'vibe_view.py')
exec(VSRC.split("\nfor n, (a, b) in VW.items():")[0])
from gpu_extras.batch import batch_for_shader
PARTS = os.path.join(HERE0, '..', 'dev', 'parts'); sys.path.insert(0, PARTS); import l4_gen as LG
JS = open(os.path.join(PARTS, 'isle_water.js'), encoding='utf8').read(); TM = float(os.environ.get('SEA_T', '3')); W_, H_ = sc.render.resolution_x, sc.render.resolution_y; M2 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

# ================= рельеф =================
TG = LG.TG; HG = LG.HG; i0, i1, j0, j1 = [int(v) for v in ((-66 - TG['x0']) / TG['c'], (66 - TG['x0']) / TG['c'], (-196 - TG['z0']) / TG['c'], (64 - TG['z0']) / TG['c'])]
X_, Z_ = np.meshgrid(TG['x0'] + np.arange(i0, i1) * TG['c'], TG['z0'] + np.arange(j0, j1) * TG['c']); Y_ = HG[j0:j1, i0:i1]; AO_ = np.zeros_like(Y_)
for a in range(8):
    mx = np.zeros_like(Y_)
    for r in (1, 3, 7, 13): ii = np.clip(np.arange(i0, i1) + round(math.cos(a * .785) * r), 0, TG['nx'] - 1); jj = np.clip(np.arange(j0, j1) + round(math.sin(a * .785) * r), 0, TG['nz'] - 1); mx = np.maximum(mx, (HG[np.ix_(jj, ii)] - Y_) / (r * TG['c']))
    AO_ += np.minimum(1, mx) * .9
AO_ = 1 - np.minimum(.55, AO_ / 8)
def weights(x, z, h):
    d = np.where(LG.poly_d(x, z, LG.COAST, True)[1], LG.poly_d(x, z, LG.COAST, True)[0], -LG.poly_d(x, z, LG.COAST, True)[0]); ss = LG.ss; s = ((h < 1.9) & ((z > -5) | (d < 10))).astype(float); j = ((z < -5) & (z > -50) & (np.abs(x) < 22)).astype(float); g = (z <= -48).astype(float); k = (np.abs(x) > 17) & (z < -3) & (z > -50) & (h > 2.5); j = np.where(k, .6, j); rk = np.where((z > -8) & (z < 4) & (h > 2.2), .6, 0); rk = np.where(k, .4, rk)
    g = np.where((h > 2.2) & (z > -8) & (j == 0), np.maximum(g, .7), g); p = np.where((z < -5) & (z > -50) & (np.abs(x) < 16), ss(2.2, .9, np.abs(x - LG.jPath(z))) * ss(-7, -10, z) * ss(-47, -43, z), 0); p = np.where(LG.creekD(x, z) < 2.6, 0, p); p = np.where(LG.rmask(x, z, -3.4, 3.4, -9.5, 1.5, 1) > .5, np.maximum(p, .8), p); t = s + g + j + p; t = np.where(t == 0, 1, t); return np.stack([s / t, g / t, j / t, p / t], -1), rk
WT, RK = weights(X_, Z_, Y_); nx_, nz_ = X_.shape[1], X_.shape[0]; I0 = (np.arange(nz_ - 1)[:, None] * nx_ + np.arange(nx_ - 1)[None]).ravel(); A_, B_, C_, D_ = I0, I0 + 1, I0 + nx_, I0 + nx_ + 1; YF = Y_.ravel(); alt = np.abs(YF[A_] - YF[D_]) < np.abs(YF[B_] - YF[C_])
T1 = np.where(alt[:, None], np.stack([A_, C_, D_], 1), np.stack([A_, C_, B_], 1)); T2 = np.where(alt[:, None], np.stack([A_, D_, B_], 1), np.stack([B_, C_, D_], 1)); TR = np.concatenate([T1, T2]); TR = TR[(YF[TR] > -7.4).any(1)]; PV = np.stack([X_.ravel(), YF, Z_.ravel()], 1); P_ = PV[TR]; N_ = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); NV = np.repeat(N_, 3, 0); PF = P_.reshape(-1, 3)
L_ = lit(PF, NV) * AO_.ravel()[TR.ravel()][:, None]; me = bpy.data.meshes.new('TERR'); n_ = len(PF); me.vertices.add(n_); me.vertices.foreach_set('co', np.stack([PF[:, 0], -PF[:, 2], PF[:, 1]], 1).astype(np.float32).ravel()); me.loops.add(n_); me.loops.foreach_set('vertex_index', np.arange(n_, dtype=np.int32)); me.polygons.add(n_ // 3); me.polygons.foreach_set('loop_start', np.arange(0, n_, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(n_ // 3, 3, np.int32)); me.update()
setlit(me, L_); wt = me.color_attributes.new('wt', 'FLOAT_COLOR', 'CORNER'); wt.data.foreach_set('color', WT.reshape(-1, 4)[TR.ravel()].astype(np.float32).ravel()); rk = np.clip(np.interp(1 - NV[:, 1], [.22, .5], [0, 1]) + RK.ravel()[TR.ravel()] * np.interp(1 - NV[:, 1], [.06, .2], [0, 1]), 0, 1); wr = me.color_attributes.new('wr', 'FLOAT_COLOR', 'CORNER'); dep = np.clip((LG.SEA - PF[:, 1]) / 4, 0, 1); wr.data.foreach_set('color', np.stack([rk, np.interp(PF[:, 1], [LG.SEA + .05, LG.SEA + .75], [1, 0]), dep, np.ones(n_)], 1).astype(np.float32).ravel())
for k in ('sand', 'grass', 'jungle', 'path', 'rock'):
    if k not in IMG: IMG[k] = bpy.data.images.load(os.path.join(OUT, 'retro', k + '.png')); IMG[k].colorspace_settings.name = 'Non-Color'
tm = em('terr', IMG['sand']); nt = tm.node_tree; ti = next(x for x in nt.nodes if x.type == 'TEX_IMAGE'); dst = ti.outputs[0].links[0].to_socket; nt.links.remove(ti.outputs[0].links[0]); geo = nt.nodes.new('ShaderNodeNewGeometry'); Nw = nt.nodes.new
def mth(op, a, b=None):
    m = Nw('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def vmul(s, op='SCALE', src=None): m = Nw('ShaderNodeVectorMath'); m.operation = op; nt.links.new(src or geo.outputs['Position'], m.inputs[0]); s is not None and setattr(m.inputs['Scale'], 'default_value', s); return m.outputs[0]
snap = vmul(.125, src=vmul(None, 'FLOOR', src=vmul(8))); noi = []
for k in range(5): q = Nw('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = .9 if k else .5; q.inputs['Detail'].default_value = 2; o_ = Nw('ShaderNodeVectorMath'); o_.operation = 'ADD'; o_.inputs[1].default_value = (k * 7.3, k * 3.1, 0); nt.links.new(snap, o_.inputs[0]); nt.links.new(o_.outputs[0], q.inputs['Vector']); noi.append(mth('SUBTRACT', q.outputs[0], .5))
def mixc(f, a, b): m = Nw('ShaderNodeMix'); m.data_type = 'RGBA'; m.clamp_result = False; nt.links.new(f, m.inputs[0]); nt.links.new(a, m.inputs[6]); nt.links.new(b, m.inputs[7]); return m.outputs[2]
def texn(k, box=0): t = Nw('ShaderNodeTexImage'); t.image = IMG[k]; t.interpolation = 'Closest'; nt.links.new(vmul(.125), t.inputs[0]); t.projection = 'BOX' if box else 'FLAT'; return t.outputs[0]
at = Nw('ShaderNodeAttribute'); at.attribute_name = 'wt'; sp = Nw('ShaderNodeSeparateColor'); nt.links.new(at.outputs[0], sp.inputs[0]); c0 = texn('sand'); s0 = mth('ADD', sp.outputs[0], mth('MULTIPLY', noi[1], .8))
for k, w_ in (('grass', sp.outputs[1]), ('jungle', sp.outputs[2]), ('path', at.outputs['Alpha'])): s1 = mth('ADD', mth('MULTIPLY', w_, 2.4) if k == 'path' else w_, mth('MULTIPLY', noi[2 if k == 'grass' else 3], .8)); c0 = mixc(mth('GREATER_THAN', s1, s0), c0, texn(k)); s0 = mth('MAXIMUM', s0, s1)
ar = Nw('ShaderNodeAttribute'); ar.attribute_name = 'wr'; sr = Nw('ShaderNodeSeparateColor'); nt.links.new(ar.outputs[0], sr.inputs[0]); c0 = mixc(mth('GREATER_THAN', mth('ADD', sr.outputs[0], mth('MULTIPLY', noi[4], .7)), .5), c0, texn('rock', 1))
def cmul(c, f, t): k = Nw('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[6].default_value = (1, 1, 1, 1); k.inputs[7].default_value = (*t, 1); nt.links.new(f, k.inputs[0]); m = Nw('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; nt.links.new(c, m.inputs[6]); nt.links.new(k.outputs[2], m.inputs[7]); return m.outputs[2]
c0 = cmul(c0, sp.outputs[0], (.74, .70, .68)); c0 = cmul(c0, mth('GREATER_THAN', mth('ADD', sr.outputs[1], mth('MULTIPLY', noi[0], .5)), .55), (.80, .72, .66)); c0 = cmul(c0, sr.outputs[2], (.35, .62, .70)); nt.links.new(c0, dst); me.materials.append(tm); col.objects.link(bpy.data.objects.new('TERR', me)); print('рельеф', n_ // 3)

# ================= вода =================
g_ = lambda n: re.search(r'const %s=`(.*?)`;' % n, JS, re.S).group(1); GL = g_('ISLE_GLSL'); m_ = re.search(r'const SEA4_FS=`(.*?)`\+ISLE_GLSL\+`(.*?)`;', JS, re.S); SFS = m_.group(1) + GL + m_.group(2); m_ = re.search(r'const IW_FS=`(.*?)`\+ISLE_GLSL\+`(.*?)`;', JS, re.S); IFS = m_.group(1) + GL + m_.group(2); m_ = re.search(r'const ISKY_FS=`(.*?)`\+ISLE_GLSL\+`(.*?)`;', JS, re.S); KFS = m_.group(1) + GL + m_.group(2); SW = eval(re.search(r'const SEA4_W=(\[\[.*?\]\]);', JS).group(1)); v3 = lambda q: 'vec3(%f,%f,%f)' % tuple(q)
DP = np.clip((LG.SEA - HG + .6) / 9, 0, 1)
def tex(a, flt=0): h, w = a.shape[:2]; t = gpu.types.GPUTexture((w, h), format='RGBA32F', data=gpu.types.Buffer('FLOAT', w * h * 4, np.ascontiguousarray(a, np.float32).ravel())); flt and t.filter_mode(True); return t
U_ = np.linspace(-1, 1, 401); G1 = np.sign(U_) * np.abs(U_) ** 1.6 * 340; GX, GZ = np.meshgrid(G1, G1 - 20); IX = np.arange(400 * 401).reshape(400, 401)[:, :-1].ravel(); TRI = np.concatenate([np.stack([IX, IX + 401, IX + 1], 1), np.stack([IX + 1, IX + 401, IX + 402], 1)]).astype(np.int32)
def seam(t):
    d = np.interp(np.clip((GZ - TG['z0']) / TG['c'], 0, TG['nz'] - 1), np.arange(TG['nz']), np.arange(TG['nz'])); ii = np.clip(np.round((GX - TG['x0']) / TG['c']).astype(int), 0, TG['nx'] - 1); jj = np.clip(np.round(d).astype(int), 0, TG['nz'] - 1); damp = np.clip(DP[jj, ii] * 4, .15, 1); h = hx = hz = 0
    for dx, dz, a, l, s, ph in SW: k = 6.2832 / l; q = (dx * GX + dz * GZ) * k + t * s + ph; h = h + a * np.sin(q); hx = hx + a * k * np.cos(q) * dx; hz = hz + a * k * np.cos(q) * dz
    h, hx, hz = h * damp, hx * damp, hz * damp; n = np.stack([-hx, np.ones_like(hx), -hz], -1); return np.stack([GX, LG.SEA + h, GZ], -1).reshape(-1, 3), (n / np.linalg.norm(n, axis=-1, keepdims=True)).reshape(-1, 3), h.ravel()
def mkshader(fs, cam_p, t, sea, k=0, d=0, b=(0, 0, 0, 0)):
    i = gpu.types.GPUShaderCreateInfo(); f = gpu.types.GPUStageInterfaceInfo('wat%d' % sea); f.smooth('VEC3', 'vW'); f.smooth('VEC3', 'vN') if sea else f.smooth('VEC2', 'vU'); sea and f.smooth('FLOAT', 'vH'); i.sampler(0, 'FLOAT_2D', 'sDist'); sea and i.sampler(1, 'FLOAT_2D', 'uDep'); i.push_constant('MAT4', 'VP'); i.vertex_in(0, 'VEC3', 'position'); i.vertex_in(1, 'VEC3', 'norm') if sea else i.vertex_in(1, 'VEC2', 'uv'); sea and i.vertex_in(2, 'FLOAT', 'hh'); i.vertex_out(f); i.fragment_out(0, 'VEC4', 'fragC')
    i.vertex_source('void main(){vW=position;%sgl_Position=VP*vec4(position,1.);}' % ('vN=norm;vH=hh;' if sea else 'vU=uv;')); body = re.sub(r'(uniform|varying)[^;]+;', '', fs).replace('void main(){', 'void main(){if(distance(vW,cameraPosition)>texelFetch(sDist,ivec2(gl_FragCoord.xy),0).r+.03)discard;', 1)
    i.fragment_source('#define texture2D texture\n#define gl_FragColor fragC\nconst vec3 cameraPosition=%s,uSun=%s,uFog=%s;const float uFn=%f,uFf=%f,uT=%f,uK=%f,uD=%f;const vec4 uB=vec4(%f,%f,%f,%f),uTG=vec4(%f,%f,%f,%f);\n' % (v3(cam_p), v3(S['sun']), v3(rgb(C['fog'][0])), *C['fog'][1:], t, k, d, *b, TG['x0'], TG['z0'], (TG['nx'] - 1) * TG['c'], (TG['nz'] - 1) * TG['c']) + body); return gpu.shader.create_from_info(i)
def grid(f, nu, nv): P, U = [], []; [(P.append(f(i / nu, j / nv)[0]), U.append(f(i / nu, j / nv)[1])) for j in range(nv + 1) for i in range(nu + 1)]; a = np.arange(nv * (nu + 1)).reshape(nv, nu + 1)[:, :-1].ravel(); return np.array(P, np.float32), np.array(U, np.float32), np.concatenate([np.stack([a, a + nu + 1, a + 1], 1), np.stack([a + 1, a + nu + 1, a + nu + 2], 1)]).astype(np.int32)
WM = []; CL = LG.CREEK; pts = [(CL[i][0] + (CL[i + 1][0] - CL[i][0]) * k / 8, CL[i][1] + (CL[i + 1][1] - CL[i][1]) * k / 8) for i in range(len(CL) - 1) for k in range(8)] + [tuple(CL[-1])]; P, U, acc = [], [], 0
for i, (x, z) in enumerate(pts):
    a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; tx, tz = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, tz); w = 2.9 if i < 4 else 1.9; acc += math.dist(pts[i], pts[i - 1]) if i else 0; P += [(x - tz / L * w, .42, z + tx / L * w), (x + tz / L * w, .42, z - tx / L * w)]; U += [(0, acc), (1, acc)]
WM.append((np.array(P, np.float32), np.array(U, np.float32), np.array([q for i in range(len(pts) - 1) for q in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 1, 2 * i + 2, 2 * i + 3))], np.int32), 1, 0, (0, 0, 0, 0)))
def fallm(w, x, z, a, h=10.15, y0=.35):
    def f(u, v): k = 1 - v; zz = (1 - k) ** 2 * .9 - .3 - (.9 * (k - .93) / .07 if k > .93 else 0); lx = (u - .5) * w; c, s = math.cos(math.pi / 2 + a), math.sin(math.pi / 2 + a); return (x + lx * c + zz * s, y0 + h * k, z - lx * s + zz * c), (u * w, v * h)
    return (*grid(f, 6, 14), 2, h, (0, 0, 0, 0))
WM += [fallm(3.6, -15.6, -21, 0), fallm(2.4, -15.3, -20.65, .15)]
def disc(x, z, r, y): return (*grid(lambda u, v: ((x + math.cos(u * 6.2832) * r * v, y, z + math.sin(u * 6.2832) * r * v), (u, v)), 32, 3), 0, r, (x, z, 0, 0))
def curt(x, y, z, r0, r1, h): return (*grid(lambda u, v: ((x + math.sin(u * 6.2832) * (r0 + (r1 - r0) * v), y + h * (1 - v), z + math.cos(u * 6.2832) * (r0 + (r1 - r0) * v)), (u * 6.283 * (r0 + r1) / 2, v * h)), 28, 4), 2, h, (0, 0, 0, 0))
for p in S['ponds']:
    if p[0] == 'pool': WM.append((*grid(lambda u, v: ((p[1] + (p[2] - p[1]) * u, p[5], p[3] + (p[4] - p[3]) * v), (u, v)), 1, 1), 0, 0, tuple(p[1:5])))
    else: x, z, r, y = p[1:5]; WM += [disc(x, z, r, y), disc(x, z, 1.6, y + 1.8), curt(x, y, z, 1.72, 1.9, 1.82), curt(x, y + 1.82, z, .66, .8, .66)]
DM = bpy.data.materials.new('dist'); DM.use_nodes = True; nd = DM.node_tree; nd.nodes.clear(); cd_ = nd.nodes.new('ShaderNodeCameraData'); e_ = nd.nodes.new('ShaderNodeEmission'); o_ = nd.nodes.new('ShaderNodeOutputMaterial'); nd.links.new(cd_.outputs['View Distance'], e_.inputs[0]); nd.links.new(e_.outputs[0], o_.inputs[0])
def px(f): im = bpy.data.images.load(f); a = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H_, W_, 4)


def shot(n, a, b):
    cam.location = G(*a); cam.rotation_euler = (G(*b) - G(*a)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); f1, f2 = os.path.join(OUT, 'iv_c.exr'), os.path.join(OUT, 'iv_d.exr'); ri = sc.render.image_settings; ri.color_depth = '16'; sc.render.filepath = f1; bpy.ops.render.render(write_still=True); sc.view_layers[0].material_override = DM; sc.render.film_transparent = True; ri.color_mode = 'RGBA'; ri.color_depth = '32'; sc.render.filepath = f2; bpy.ops.render.render(write_still=True); sc.view_layers[0].material_override = None; sc.render.film_transparent = False
    ci = px(f1); dd = px(f2); al = dd[..., 3:4]; di = np.where(al < .5, 900, dd[..., :1] / np.maximum(al, .5)); TC, TD, TP = tex(np.clip(ci, 0, 4)), tex(np.repeat(di, 4, 2)), tex(np.repeat(DP[..., None], 4, 2), 1); VP = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=W_, y=H_) @ cam.matrix_world.inverted() @ M2; off = gpu.types.GPUOffScreen(W_, H_, format='RGBA16F')
    with off.bind():
        fb = gpu.state.active_framebuffer_get(); fb.clear(color=(0, 0, 0, 1), depth=1.0); i = gpu.types.GPUShaderCreateInfo(); i.sampler(0, 'FLOAT_2D', 'im'); i.vertex_in(0, 'VEC2', 'pos'); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){gl_Position=vec4(pos,0.,1.);}'); i.fragment_source('void main(){fragC=vec4(texelFetch(im,ivec2(gl_FragCoord.xy),0).rgb,1.);}'); q = gpu.shader.create_from_info(i); gpu.state.blend_set('NONE'); gpu.state.depth_test_set('NONE'); gpu.state.depth_mask_set(False); q.bind(); q.uniform_sampler('im', TC); batch_for_shader(q, 'TRI_FAN', {'pos': [(-1, -1), (1, -1), (1, 1), (-1, 1)]}).draw(q); gpu.state.blend_set('ALPHA')
        i = gpu.types.GPUShaderCreateInfo(); f = gpu.types.GPUStageInterfaceInfo('sky'); f.smooth('VEC3', 'vD'); i.sampler(0, 'FLOAT_2D', 'sDist'); i.push_constant('MAT4', 'IV'); i.vertex_in(0, 'VEC2', 'pos'); i.vertex_out(f); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){vec4 q=IV*vec4(pos,1.,1.);vD=q.xyz/q.w;gl_Position=vec4(pos,0.,1.);}'); i.fragment_source('#define gl_FragColor fragC\nconst vec3 uSun=%s,uHor=%s;const float uT=%f;const vec3 uEye=%s;\n' % (v3(S['sun']), v3(rgb(C['fog'][0])), TM, v3(a)) + re.sub(r'(uniform|varying)[^;]+;', '', KFS).replace('vD)', 'vD-uEye)').replace('void main(){', 'void main(){if(texelFetch(sDist,ivec2(gl_FragCoord.xy),0).r<800.)discard;', 1)); q = gpu.shader.create_from_info(i); q.bind(); q.uniform_float('IV', VP.inverted()); q.uniform_sampler('sDist', TD); batch_for_shader(q, 'TRI_FAN', {'pos': [(-1, -1), (1, -1), (1, 1), (-1, 1)]}).draw(q)
        P, N, h = seam(TM); s = mkshader(SFS, a, TM, 1); gpu.state.depth_test_set('LESS'); gpu.state.depth_mask_set(True); s.bind(); s.uniform_float('VP', VP); s.uniform_sampler('sDist', TD); s.uniform_sampler('uDep', TP); batch_for_shader(s, 'TRIS', {'position': P.astype(np.float32), 'norm': N.astype(np.float32), 'hh': h.astype(np.float32)}, indices=TRI).draw(s); gpu.state.depth_mask_set(False)
        for P, U, I, k, d, bb in sorted(WM, key=lambda w: -np.linalg.norm(w[0].mean(0) - np.array(a))): s = mkshader(IFS, a, TM, 0, k, d, bb); s.bind(); s.uniform_float('VP', VP); s.uniform_sampler('sDist', TD); batch_for_shader(s, 'TRIS', {'position': P, 'uv': U}, indices=I).draw(s)
        out = np.array(fb.read_color(0, 0, W_, H_, 4, 0, 'FLOAT').to_list(), np.float32).reshape(H_, W_, 4)
    off.free(); f = os.path.join(OUT, 'iv_o.exr'); im = bpy.data.images.new('so', W_, H_, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; out[..., 3] = 1; im.pixels.foreach_set(out.ravel()); im.filepath_raw = f; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im); post(f, os.path.join(OUT, 'iv_%s.png' % n)); print('RESULT', n, out[..., :3].mean())


for n, (a, b) in VW.items():
    if not WANT or n in WANT: shot(n, a, b)
