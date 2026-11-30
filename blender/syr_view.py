# Вид сиропа уровня 2 без игры: сцена и свет — vibe_view.py, сироп и струи — настоящие шейдеры из dev/parts/syr.js, собранные модулем gpu Blender.
#   blender -b <ug_mob>/l2kit.blend -P blender/syr_view.py -- <папка вывода> [имена видов];  SYR_T=время, SYR_N=число кадров через 0,25 с, SYR_Y=уровень сиропа "y0,y1,y2"
import bpy, gpu, os, re, sys
gpu.init(); HERE0 = os.path.dirname(os.path.abspath(__file__)); VSRC = open(os.path.join(HERE0, 'vibe_view.py'), encoding='utf8').read(); __file__ = os.path.join(HERE0, 'vibe_view.py')
exec(VSRC.split("\nfor n, (a, b) in VW.items():")[0])
from gpu_extras.batch import batch_for_shader
PARTS = os.path.join(HERE0, '..', 'dev', 'parts'); JS = open(os.path.join(PARTS, 'syr.js'), encoding='utf8').read(); GJ = open(os.path.join(PARTS, 'glow.js'), encoding='utf8').read(); GL = lambda n, t=JS: re.search(r'const %s=`(.*?)`;' % n, t, re.S).group(1); UGL = GL('UG_GLSL', GJ).replace('${UG_MAX.toFixed(1)}', '2.6'); TM = float(os.environ.get('SYR_T', '20'))
for o in list(bpy.data.objects):
    if any(m in (SYR, FALL) for m in (o.data.materials if o.type == 'MESH' else [])): bpy.data.objects.remove(o)
for x, y, z, ry in S['ports']: bpy.ops.mesh.primitive_circle_add(radius=.32, fill_type='NGON', location=G(x + math.sin(ry) * .05, y, z + math.cos(ry) * .05), rotation=(math.pi / 2, 0, ry)); o = bpy.context.object; me = o.data; setlit(me, np.tile([1.1, .8, .4], (len(me.loops), 1))); me.materials.append(em('port'))
def tex(a): h, w = a.shape[:2]; t = gpu.types.GPUTexture((w, h), format='RGBA16F', data=gpu.types.Buffer('FLOAT', w * h * 4, np.ascontiguousarray(a, np.float32).ravel())); t.filter_mode(True); t.extend_mode('EXTEND'); return t
nx, ny, nz = map(int, N); cols_ = max(1, min(ny, 4096 // nx)); rows_ = math.ceil(ny / cols_); PA, PB = np.zeros((nz * rows_, nx * cols_, 4)), np.zeros((nz * rows_, nx * cols_, 4))
for j in range(ny): r0, c0 = (j // cols_) * nz, (j % cols_) * nx; v = V_[:, j, :].transpose(1, 0, 2); PA[r0:r0 + nz, c0:c0 + nx, :3] = np.sqrt(np.clip(v[..., :3] / 2.6, 0, 1)); PA[r0:r0 + nz, c0:c0 + nx, 3] = v[..., 7]; PB[r0:r0 + nz, c0:c0 + nx, :3] = np.clip(v[..., 3:6], -1, 1) * .5 + .5
TA, TB_ = tex(PA), tex(PB); v3 = lambda q: 'vec3(%f,%f,%f)' % tuple(q); arr = lambda L: 'vec3[%d](%s)' % (len(L), ','.join(map(v3, L)))
BASE = '#define texture2D texture\n#define gl_FragColor fragC\nconst vec4 ugO=vec4(%f,%f,%f,%f),ugN=vec4(%d.,%d.,%d.,%d.),ugK=vec4(1.);\n' % (*OG, c, nx, ny, nz, cols_)
strip = lambda s: re.sub(r'(uniform|varying)[^;]+;', '', s)


def shader(name, frag, samplers, cam_p, extra, uv):
    i = gpu.types.GPUShaderCreateInfo(); f = gpu.types.GPUStageInterfaceInfo('if' + name); f.smooth('VEC3', 'vW'); f.smooth('VEC3', 'vN'); f.smooth('VEC2', 'vU')
    for k, s in enumerate(samplers + ['sDist']): i.sampler(k, 'FLOAT_2D', s)
    i.push_constant('MAT4', 'VP'); i.vertex_in(0, 'VEC3', 'position'); i.vertex_in(1, 'VEC3', 'nrm'); i.vertex_in(2, 'VEC2', 'uv_'); i.vertex_out(f); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){vW=position;vN=nrm;vU=uv_;gl_Position=VP*vec4(position,1.);}')
    body = frag.replace('void main(){', 'void main(){if(distance(vW,cameraPosition)>texelFetch(sDist,ivec2(gl_FragCoord.xy),0).r+.06)discard;', 1); i.fragment_source(BASE + 'const vec3 cameraPosition=%s;\n' % v3(cam_p) + extra + strip(body)); return gpu.shader.create_from_info(i)


ST = .25; LV_ = [float(q) for q in os.environ.get('SYR_Y', '1.2,2.1,2.35').split(',')]; POOL = []
for p, yl in zip(S['pools'], LV_):
    x0, x1, z0, z1 = p['r']; deep = p['lo'] > 1; y0, rng = (-5, 14) if deep else (-1, 13); W_, H_ = round((x1 - x0) / ST), round((z1 - z0) / ST); F = np.full((H_, W_), -99.)
    for b in S['boxes']:
        x, y, z, w, h, d = b[:6]; i0, i1, k0, k1 = max(0, round((x - w / 2 - x0) / ST)), min(W_, round((x + w / 2 - x0) / ST)), max(0, round((z - d / 2 - z0) / ST)), min(H_, round((z + d / 2 - z0) / ST))
        if y <= .6 and i1 > i0 and k1 > k0: F[k0:k1, i0:i1] = np.maximum(F[k0:k1, i0:i1], y + h)
    X_, Z_ = np.meshgrid(x0 + (np.arange(W_) + .5) * ST, z0 + (np.arange(H_) + .5) * ST); r = np.hypot(X_ - t['x'], Z_ - t['z'])
    if z0 < t['z'] < z1: F[(r > t['r'] - .1) | (r < 2.5)] = 99
    a = np.clip((F - y0) / rng, 0, 1); a = np.round(a * 255) / 255; inP = lambda x, z: x0 - .5 < x < x1 + .5 and z0 - 1 < z < z1 + 1; pad = lambda L, n: (L + [(0, -99, 0)] * n)[:n]; sk = next((q for q in S['props'] if q[0] == 'skyglass' and inP(q[1], q[3])), None); fa = ([(f[0], f[2], f[3] * .5) for f in S['falls'] if inP(f[0], f[2])] + [(1e4, 1e4, .1)] * 2)[:2]
    ex = 'const vec4 sFr=vec4(%f,%f,%f,%f),sSk=vec4(%f,%f,%f,%f);const vec3 sFh=vec3(%f,%f,%f);const vec2 sFog=vec2(%f,%f);const float uT=%f;const vec3 sLm[6]=%s;const vec3 sPt[8]=%s;const vec3 sFa[2]=%s;\n' % (x0, z0, 1 / (x1 - x0), 1 / (z1 - z0), sk[1] if sk else 0, sk[3] if sk else 0, 6 if sk else 0, 12 if sk else 0, y0, rng, sk[2] - .2 if sk else 0, *C['fog'][1:], TM, arr(pad([(h[0], h[1] - 3.4, h[2]) for h in S['hang'] if inP(h[0], h[2])], 6)), arr(pad([tuple(q[:3]) for q in S['ports'] if inP(q[0], q[2])], 8)), arr(fa))
    POOL.append((tex(np.repeat(a[..., None], 4, 2)), ex, yl, (x0, x1, z0, z1)))
def revolve(P_, n):
    ps, ns, us, tr = [], [], [], []
    for i, (r, y) in enumerate(P_):
        dr, dy = (P_[min(i + 1, len(P_) - 1)][0] - P_[max(i - 1, 0)][0]), (P_[min(i + 1, len(P_) - 1)][1] - P_[max(i - 1, 0)][1]); l = math.hypot(dr, dy) or 1
        for k in range(n + 1): a = k / n * math.tau; ps.append((math.sin(a) * r, y, math.cos(a) * r)); ns.append((math.sin(a) * dy / l, -dr / l, math.cos(a) * dy / l)); us.append((k / n, i / (len(P_) - 1)))
    for i in range(len(P_) - 1):
        for k in range(n): q = i * (n + 1) + k; tr += [(q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1)]
    return np.array(ps), np.array(ns), np.array(us), tr
def tube(C_, rad, n):
    C_ = np.array(C_); T_ = np.gradient(C_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; ps, ns, us, tr = [], [], [], []
    for i in range(len(C_)):
        u = np.cross(T_[i], [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, T_[i])
        for k in range(n + 1): a = k / n * math.tau; d = u * math.cos(a) + w * math.sin(a); ps.append(C_[i] + d * rad); ns.append(d); us.append((k / n, i / (len(C_) - 1)))
    for i in range(len(C_) - 1):
        for k in range(n): q = i * (n + 1) + k; tr += [(q, q + 1, q + n + 2), (q, q + n + 2, q + n + 1)]
    return np.array(ps), np.array(ns), np.array(us), tr
FL = []
for x, y, z, w, h in S['falls']:
    r0 = w * .5; P_ = [(r0 * (.40 + .54 * math.exp(-v * .9) + .14 * math.exp(-(h - v) * 2.2)) * (1 + .10 * math.sin(-v * 1.5 + TM * 2.6) + .05 * math.sin(-v * 3.7 + TM * 4.1)), -v) for v in [i / 60 * h for i in range(61)]][::-1]; ps, ns, us, tr = revolve(P_, 18); a = math.atan2(-x, -z); R_ = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); ps = (ps * [1, 1, .6]) @ R_.T + [x, y, z]; FL.append((ps, ns @ R_.T, us, tr, h, r0 * .30)); yl = next((LV_[i] for i, p in enumerate(S['pools']) if p['r'][0] < x < p['r'][1] and p['r'][2] < z < p['r'][3]), y - h)
    ps, ns, us, tr = tube([(math.cos(u * math.pi * 7) * r0 * (1 - .66 * u), u * .42, math.sin(u * math.pi * 7) * r0 * (1 - .66 * u)) for u in [i / 110 for i in range(111)]], r0 * .17, 7); FL.append((ps + [x, max(y - h, yl) - .03, z], ns, us, tr, 2, r0 * .2))
W_, H_ = sc.render.resolution_x, sc.render.resolution_y; DM = bpy.data.materials.new('dist'); DM.use_nodes = True; nt = DM.node_tree; nt.nodes.clear(); cd_ = nt.nodes.new('ShaderNodeCameraData'); e_ = nt.nodes.new('ShaderNodeEmission'); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(cd_.outputs['View Distance'], e_.inputs[0]); nt.links.new(e_.outputs[0], o_.inputs[0])
VW.update(s1=((-9, 2.9, 20), (3, .8, 2)), s2=((-11.3, 3.4, 22.5), (-12.5, 1.6, 29)), s3=((14.5, 5, 22), (-4, 1, 4)), s4=((5, 8.1, -40), (-9, 2, -58)), s5=((-21, 4.5, -186), (-28.6, 2.6, -193.5)), s6=((-20, 4.5, -168), (6, 2, -196)))
M2 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def px(f): im = bpy.data.images.load(f); a = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H_, W_, 4)
def shot(n, a, b, kf=0):
    cam.location = G(*a); cam.rotation_euler = (G(*b) - G(*a)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); sc.render.image_settings.color_depth = '16'; f1, f2 = os.path.join(OUT, 'sy_c.exr'), os.path.join(OUT, 'sy_d.exr')
    if not kf: sc.render.filepath = f1; bpy.ops.render.render(write_still=True); sc.view_layers[0].material_override = DM; sc.render.image_settings.color_depth = '32'; sc.render.filepath = f2; bpy.ops.render.render(write_still=True); sc.view_layers[0].material_override = None
    ci, di = px(f1), px(f2); di = np.where(di[..., :1] < .01, 900, di[..., :1]) if True else di; TC, TD = tex(np.clip(ci, 0, 1)), tex(np.repeat(di, 4, 2)); dg = bpy.context.evaluated_depsgraph_get(); VP = cam.calc_matrix_camera(dg, x=W_, y=H_) @ cam.matrix_world.inverted() @ M2; off = gpu.types.GPUOffScreen(W_, H_, format='RGBA16F')
    with off.bind():
        fb = gpu.state.active_framebuffer_get(); fb.clear(color=(0, 0, 0, 1)); i = gpu.types.GPUShaderCreateInfo(); i.sampler(0, 'FLOAT_2D', 'im'); i.vertex_in(0, 'VEC2', 'pos'); i.fragment_out(0, 'VEC4', 'fragC'); i.vertex_source('void main(){gl_Position=vec4(pos,0.,1.);}'); i.fragment_source('void main(){fragC=vec4(texelFetch(im,ivec2(gl_FragCoord.xy),0).rgb,1.);}'); q = gpu.shader.create_from_info(i); gpu.state.blend_set('NONE'); gpu.state.depth_test_set('NONE'); q.bind(); q.uniform_sampler('im', TC); batch_for_shader(q, 'TRI_FAN', {'pos': [(-1, -1), (1, -1), (1, 1), (-1, 1)]}).draw(q)
        for k, (ps, ns, us, tr, h, rr) in enumerate(FL):
            if np.linalg.norm(ps.mean(0) - np.array(a)) > 60: continue
            s = shader('f', UGL + GL('SYR_FF'), ['ugA', 'ugB'], a, 'const float uT=%f,uH=%f,uR=%f;const vec2 sFog=vec2(%f,%f);const vec3 sFogC=%s;\n' % (TM, h, rr, *C['fog'][1:], v3(rgb(C['fog'][0]))), 1); s.bind(); s.uniform_float('VP', VP); s.uniform_sampler('ugA', TA); s.uniform_sampler('ugB', TB_); s.uniform_sampler('sDist', TD); gpu.state.blend_set('ALPHA'); tri = np.array(tr); ce = ps[tri].mean(1); tri = tri[np.argsort(-np.linalg.norm(ce - np.array(a), axis=1))]; batch_for_shader(s, 'TRIS', {'position': ps.astype(np.float32), 'nrm': ns.astype(np.float32), 'uv_': us.astype(np.float32)}, indices=tri.astype(np.int32)).draw(s)
        for tf, ex, yl, (x0, x1, z0, z1) in POOL:
            if a[1] < yl or min(abs(a[2] - z0), abs(a[2] - z1), abs(a[2] - (z0 + z1) / 2)) > 70: continue
            for body, bl in (('SYR_MUL', 'MULTIPLY'), ('SYR_ADD', 'ADDITIVE_PREMULT')):
                s = shader(body, GL('SYR_CORE') + UGL + GL(body), ['sFl', 'ugA', 'ugB'], a, ex, 0); s.bind(); s.uniform_float('VP', VP); s.uniform_sampler('sFl', tf)
                for nm, tt in (('ugA', TA), ('ugB', TB_), ('sDist', TD)):
                    try: s.uniform_sampler(nm, tt)
                    except ValueError: pass
                gpu.state.blend_set(bl); batch_for_shader(s, 'TRI_FAN', {'position': [(x0, yl, z1), (x1, yl, z1), (x1, yl, z0), (x0, yl, z0)], 'nrm': [(0, 1, 0)] * 4, 'uv_': [(0, 0)] * 4}).draw(s)
        out = np.array(fb.read_color(0, 0, W_, H_, 4, 0, 'FLOAT').to_list(), np.float32).reshape(H_, W_, 4)
    off.free(); f = os.path.join(OUT, 'sy_o.exr'); im = bpy.data.images.new('so', W_, H_, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; out[..., 3] = 1; im.pixels.foreach_set(out.ravel()); im.filepath_raw = f; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im); post(f, os.path.join(OUT, 'sy_%s.png' % (n if not kf else '%s_%02d' % (n, kf)))); print('RESULT', n, out[..., :3].mean())


for n, (a, b) in VW.items():
    if WANT and n not in WANT: continue
    for k in range(int(os.environ.get('SYR_N', '1'))): T0_ = TM; TM = float(os.environ.get('SYR_T', '20')) + k * .25; POOL = [(tf, ex.replace('uT=%f' % T0_, 'uT=%f' % TM), yl, r) for tf, ex, yl, r in POOL]; shot(n, a, b, k)
