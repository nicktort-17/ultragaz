# Анимации Пепсштейна: тот же расчёт, что в dev/parts/pep.js (походка на IK, тайминги атак), плюс новые узлы.
#   python blender/pep_anim.py [HOST P1 P2 P3] [--check]  → %TEMP%/ug_mob/pep_<зона>.gif и раскадровка; --check — пересечения деталей
# Оси игры → Blender: X → X, Y → Z, Z → −Y. Поворот узла — XYZ как в three.js, от позы в файле; ноги паука — абсолютный поворот IK.
import sys, os, math
R = os.path.dirname(os.path.abspath(__file__)); FPS, N, TILE = 10, 26, 360
S, C, PI = math.sin, math.cos, math.pi
cl = lambda x, a=0., b=1.: max(a, min(b, x))
E = lambda k: k * k * (3 - 2 * k)
def kick(t, t0, d, a=1.): return a * math.exp(-(t - t0) / d * 4) if t >= t0 else 0.
def back(k): return 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2      # выход с перелётом


# ---------- старик: позы в градусах; сидя / стоя
SIT = dict(legL=(-80, 0, 0), legR=(-80, 0, 0), shinL=(74, 0, 0), shinR=(74, 0, 0), armL=(-26, 0, 0), armR=(-26, 0, 0), foreL=(-54, 0, 0), foreR=(-54, 0, 0), handL=(38, 0, 0), handR=(38, 0, 0), torso=(0, 0, 0), head=(0, 0, 0), jaw=(6, 0, 0), neck=(0, 0, 0), hips=(0, 0, 0))
def host(t, o):
    """o: look (град), talk, scream, daze, sleep, flick 0..1, raise, lean, stand, walk (фаза), beg"""
    P = dict(SIT); br = S(t * 1.7); g = lambda k, d=0.: o.get(k, d)
    if g('stand'):
        for k in ('legL', 'legR', 'shinL', 'shinR'): P[k] = (0, 0, 0)
        P.update(armL=(-10, 0, 0), armR=(-10, 0, 0), foreL=(-22, 0, 0), foreR=(-22, 0, 0), handL=(8, 0, 0), handR=(8, 0, 0), torso=(8, 0, 0))
        w = g('walk', 0.); k = g('wk', 0.); sw = S(w)
        P['legL'] = (-20 * sw * k - 4, 0, 0); P['legR'] = (20 * sw * k - 4, 0, 0); P['shinL'] = (26 * max(0, S(w + 1.9)) * k + 7, 0, 0); P['shinR'] = (26 * max(0, S(w + 1.9 + PI)) * k + 7, 0, 0); P['hips'] = (0, 6 * sw * k, 4 * C(w) * k); P['torso'] = (10, -8 * sw * k, -4 * C(w) * k); P['armL'] = (-12 + 16 * sw * k, 0, 4); P['armR'] = (-12 - 16 * sw * k, 0, -4)
    f, r, b = g('flick'), g('raise'), g('beg')
    if g('wind'): P['armR'] = (P['armR'][0] + 58 * g('wind'), 0, -14 * g('wind')); P['foreR'] = (P['foreR'][0] - 40 * g('wind'), 0, 0)
    if f: P['armR'] = (P['armR'][0] - 92 * f, 0, -10 * f); P['foreR'] = (P['foreR'][0] + 46 * f, 0, 0); P['handR'] = (P['handR'][0] - 46 * f, 0, 0)
    if r:
        for s, k in (('L', 1), ('R', -1)): P['arm' + s] = (P['arm' + s][0] - 112 * r, 0, 22 * k * r); P['fore' + s] = (P['fore' + s][0] + 20 * r, 0, 0); P['hand' + s] = (P['hand' + s][0] - 50 * r, 0, 0)
    if b:
        for s, k in (('L', 1), ('R', -1)): P['arm' + s] = (-44 * b + 5 * S(t * 5 + k), 0, 6 * k * b); P['fore' + s] = (-62 * b + 5 * S(t * 5 + k), 0, -14 * k * b); P['hand' + s] = (-18 * b, 0, 0)
    T = P['torso']; P['torso'] = (T[0] + g('lean') * 57 + 1.6 * br, T[1] + 2 * S(t * .9), T[2] + S(t * 13) * 2.5 * (1 if g('scream') else 0)); P['neck'] = (2 * br, 0, 0)
    if g('scream'): P['jaw'] = (30 + 4 * S(t * 30), 0, 0); P['head'] = (-14 + 3 * S(t * 23), 4 * S(t * 11), 0)
    elif g('talk'): P['jaw'] = (6 + 17 * abs(S(t * 11)), 0, 0); P['head'] = (4 * S(t * 5), 9 * S(t * 2.3), 4 * S(t * 3.1))
    else: P['head'] = (2 * S(t * 1.1), 12 * S(t * .7), 2 * S(t * 1.6))
    if g('sleep'): P['head'] = (13 + 3 * br, 10, 14); P['jaw'] = (4 + 3 * br, 0, 0); P['torso'] = (14 + 2 * br, 0, 5)
    if g('daze'): P['head'] = (16 + 9 * S(t * 3.1), 26 * S(t * 2.6), 14 * C(t * 2.6)); P['torso'] = (8 + 3 * S(t * 2), 5 * S(t * 2.2), 6 * S(t * 2.2)); P['jaw'] = (16, 0, 0); P['armL'] = (-30 + 5 * S(t * 2.2), 0, 8); P['armR'] = (-30 - 5 * S(t * 2.2), 0, -8); P['foreL'] = P['foreR'] = (-46, 0, 0)
    if o.get('look') is not None and not g('daze') and not g('sleep'): H = P['head']; P['head'] = (H[0], H[1] * .3 + o['look'], H[2])
    return P


# ---------- фаза II: углы в радианах, как pepP2Pose; сглаживание — снаружи
def p2(ac, at, t, sp, w):
    sw = S(w); P = dict(pel=0, py=0, lean=0, tw=0, hip=0, thL=-.5 * sw * sp, thR=.5 * sw * sp, knL=.75 * max(0, S(w + 1.6)) * sp + .05, knR=.75 * max(0, S(w + 1.6 + PI)) * sp + .05, shL=.38 * sw * sp, shR=-.38 * sw * sp, elL=-.10 - .18 * sp * max(0, -sw), elR=-.10 - .18 * sp * max(0, sw), abL=.10, abR=.10, sway=0, gas=0)
    P['pel'] = abs(C(w)) * .10 * sp - .06 * sp + .02 * S(t * 1.6); P['sway'] = .07 * C(w) * sp; P['tw'] = .14 * sw * sp; P['hip'] = -.10 * sw * sp; P['lean'] = .05 * sp + .015 * S(t * 1.6)
    if ac == 31:        # «Кулак рынка»: замах .9 → удар .15 → осадка
        u = E(cl(at / .9)) if at < .9 else 1 - cl((at - .9) / .13); dn = cl((at - .9) / .13) * (1 - cl((at - 1.25) / .65)) if at >= .9 else 0
        P.update(shL=-2.75 * u - 1.22 * dn, shR=-2.75 * u - 1.22 * dn, elL=-.65 * u - .05 * dn, elR=-.65 * u - .05 * dn, lean=-.20 * u + .92 * dn, pel=.06 * u - 1.30 * dn, thL=-.15 * u - .95 * dn, thR=.10 * u - .55 * dn, knL=.2 * u + 1.62 * dn, knR=.1 * u + 1.55 * dn, abL=.22 * u + .10 * dn, abR=.22 * u + .06 * dn)
    if ac == 33:        # «Ракетный кулак» правой: отвод, выпад, отдача
        u = E(cl(at / .55)); go = cl((at - .75) / .09); rec = kick(at, .84, 1.0) if at > .84 else 0
        P.update(shR=.75 * u * (1 - go) - 1.55 * go, elR=-1.25 * u * (1 - go) - .04 * go, abR=.10 + .12 * u, tw=-.50 * u * (1 - go) + .42 * go - .22 * rec, hip=-.2 * u + .34 * go, lean=.02 + .20 * go - .20 * rec, shL=-.35 * u + .5 * go, elL=-.7 * u, thL=-.40 * u, knL=.55 * u, thR=.28 * u, knR=.12, pel=-.16 * u - .06 * rec)
        P['fist'] = go * cl((at - .84) / .5) * (1 - cl((at - 1.7) / .45)); b = cl((at - 2.1) / .3)
        for k in ('shR', 'elR', 'tw', 'hip', 'lean', 'shL', 'elL', 'thL', 'knL', 'thR', 'pel'): P[k] *= 1 - E(b)
    if ac == 34:        # прыжок
        cr = E(cl(at / .5)) if at < .55 else 0; air = cl((at - .55) / .12) * (1 - cl((at - 1.5) / .12)); ld = cl((at - 1.55) / .1) * (1 - cl((at - 1.85) / .6)); u = cl((at - .55) / 1.05)
        P.update(pel=-.95 * cr - .85 * ld, thL=-.95 * cr - .75 * air - .85 * ld, thR=-.85 * cr - .30 * air - .70 * ld, knL=1.6 * cr + 1.25 * air + 1.5 * ld, knR=1.5 * cr + .8 * air + 1.3 * ld, shL=.75 * cr - 2.4 * air - .4 * ld, shR=.75 * cr - 2.4 * air - .4 * ld, elL=-.5 * cr - .4 * air - .7 * ld, elR=-.5 * cr - .4 * air - .7 * ld, lean=.32 * cr - .05 * air + .42 * ld, abL=.15, abR=.15)
        P['py'] = S(PI * u) * 4.6 if 0 < u < 1 else 0
    if ac == 35:        # луч из груди: упирается, водит корпусом
        u = E(cl(at / .8)) * (1 - cl((at - 2.3) / .3)); P.update(lean=-.12 * u + .015 * S(t * 41) * u, shL=.42 * u, shR=.42 * u, elL=-.55 * u, elR=-.55 * u, abL=.1 + .42 * u, abR=.1 + .42 * u, pel=-.18 * u, thL=-.30 * u, thR=-.18 * u, knL=.48 * u, knR=.42 * u, tw=u * .45 * S((at - .8) * 2.2) if at > .8 else 0); P['beam'] = 1 if .85 < at < 2.35 else 0
    if ac == 38:        # «Скупка»: три удара
        hs = (.85, 1.4, 1.95); f = E(cl(at / .65))
        for h in hs: f = min(f, (h - at) / .14) if h - .14 < at <= h else min(f, cl((at - h) / .30) * .85) if h < at <= h + .30 else f
        f = max(0, f) if at < 1.95 else 0; dn = 1 - f if at > .7 else 0; dn *= 1 - cl((at - 2.15) / .35)
        P.update(shL=-2.7 * f - 1.20 * dn, shR=-2.7 * f - 1.20 * dn, elL=-.55 * f - .05 * dn, elR=-.55 * f - .05 * dn, abL=.02 + .20 * f, abR=.02 + .20 * f, lean=-.17 * f + .86 * dn, pel=-1.20 * dn, thL=-1.08 * dn, thR=-.60 * dn, knL=1.75 * dn, knR=1.5 * dn)
    if ac == 36: u = E(cl(at / .45)) * (1 - cl((at - .62) / .10)); d = cl((at - .62) / .10) * (1 - E(cl((at - 1.1) / .5))); P.update(shR=-2.85 * u - 1.0 * d, elR=-.35 * u - .1 * d, abR=.1 + .15 * u, tw=-.22 * u + .28 * d, lean=-.12 * u + .40 * d, pel=-.45 * d, thL=-.65 * d, knL=1.0 * d, thR=-.1 * d, knR=.6 * d, shL=.35 * u + .3 * d, elL=-.5 * u)
    if ac == 37: k = E(cl(at / .35)); P.update(pel=-1.15 * k, thL=-1.30 * k, knL=1.55 * k, thR=.22 * k, knR=1.70 * k, lean=(.34 + .05 * S(t * 2.1)) * k, tw=.10 * S(t * 1.4) * k, shL=.14, shR=-.55 * k, elL=-.1, elR=-.5 * k, abL=.06, abR=.10)
    return P


# ---------- сцены: подпись, код, длительность, скорость ходьбы (ед/с), дополнения
SC = dict(
    HOST=[('дремлет на троне', dict(sleep=1)), ('торгуется', dict(talk=1)), ('чаевые: бросок монеты', 'coin'), ('привилегия и крик', 'raise'), ('семенит к игроку', 'walk'), ('вымаливает пощаду', 'beg')],
    P1=[('покой', 10, 2.6, 0), ('ходьба', 10, 2.6, 2.6), ('дивиденды: гатлинги', 11, 2.6, 0), ('пакет акций: ракеты', 12, 2.6, 0), ('топот', 13, 1.9, 0), ('чаевые', 14, 1.3, 0), ('капитализация: таран', 17, 2.6, 0), ('привилегия: щит', 15, 2.6, 0), ('оглушён', 16, 2.6, 0)],
    P2=[('покой', 30, 2.6, 0), ('ходьба', 30, 2.6, 1), ('кулак рынка', 31, 2.2, 0), ('ракетный кулак', 33, 2.6, 0), ('прыжок', 34, 2.5, 0), ('ценовой сговор: луч', 35, 2.7, 0), ('скупка: три удара', 38, 2.6, 0), ('франшиза: призыв', 36, 2.2, 0), ('оглушён', 37, 2.6, 0)],
    P3=[('покой', 50, 2.6, 0), ('ходьба', 50, 2.6, 2.4), ('обвал рынка', 51, 2.6, 0), ('ликвидация: пушки', 52, 2.6, 0), ('ракетный ливень', 53, 2.6, 0), ('прокол ногой', 54, 1.9, 0), ('поглощение: пасть', 57, 2.6, 0), ('делистинг: залп экранов', 58, 2.6, 0), ('дочерние компании: дроны', 59, 2.6, 0), ('перегрузка ядра', 55, 2.6, 0), ('ядро подавлено', 56, 2.6, 0)])


def main_blender():
    import bpy
    from mathutils import Vector as V, Matrix
    sys.path.insert(0, R); import mob_lib
    Z, OUT, CHECK = sys.argv[sys.argv.index('--') + 1:][:3]; CHECK = CHECK == '1'; O = bpy.data.objects; sc = bpy.context.scene; mob_lib.preview()
    B = {o.name: (o.location.copy(), o.rotation_euler.to_matrix()) for o in O}
    rx, ry, rz = (lambda a: Matrix.Rotation(a, 3, 'X')), (lambda a: Matrix.Rotation(a, 3, 'Z')), (lambda a: Matrix.Rotation(-a, 3, 'Y'))
    def rot(n, x=0., y=0., z=0.): O[n].rotation_euler = (B[n][1] @ (rx(x) @ ry(y) @ rz(z))).to_euler()
    def loc(n, x=0., y=0., z=0.): O[n].location = B[n][0] + V((x, -z, y))
    def kids(o): return [o] + [x for c in o.children for x in kids(c)]
    RN = {'HOST': 'HOST', 'P1': 'PH1', 'P2': 'PH2', 'P3': 'PH3'}[Z]; root = O[RN]; root.location = (0, 0, 0); H = O['HOST']; own = [o for o in kids(root)]
    if Z != 'HOST': H.parent = O[{'P1': 'P1_seat', 'P2': 'P2_seat', 'P3': 'P3_seat'}[Z]]; H.matrix_parent_inverse.identity(); H.location = (0, 0, 0); k = 1 / {'P1': 1.3, 'P2': 1.3, 'P3': 1.12}[Z]; H.scale = (k, k, k)
    vis = set(own) | set(kids(H))
    for o in O:
        if o.type == 'MESH': o.hide_render = o not in vis or (Z == 'P2' and ('H_leg' in o.name or 'H_shin' in o.name))
    throne = None
    HP = {}
    def hostpose(t, o, dt):
        P = host(t, o); kk = min(1, dt * 14)
        for k, v in P.items():
            c = HP.setdefault(k, list(v))
            for i in range(3): c[i] += (v[i] - c[i]) * kk
            rot('H_' + k, *[math.radians(x) for x in c])
    # свет, пол, камера — как у мобов
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = TILE; sc.view_settings.view_transform = 'Standard'
    try: sc.eevee.taa_render_samples = 8
    except AttributeError: pass
    w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.10, .10, .13, 1); bg.inputs[1].default_value = 1; sc.world = w
    for e, en, c in (((50, 0, 30), 3.2, (1, .95, .88)), ((70, 0, -120), 2.0, (.55, .7, 1)), ((25, 0, 170), 1.0, (1, .8, .7))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
    G0 = -.64 if Z == 'HOST' else 0; U = {'HOST': .5, 'P1': 1.5, 'P2': 2, 'P3': 2.5}[Z]
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, G0 - .01)); fl = bpy.context.object; m = bpy.data.materials.new('floor'); nt = m.node_tree; bb = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); ck = nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 300 / U / 2; ck.inputs['Color1'].default_value = (.05, .05, .065, 1); ck.inputs['Color2'].default_value = (.068, .066, .085, 1); uvn = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uvn.outputs[0], ck.inputs['Vector']); nt.links.new(ck.outputs[0], bb.inputs['Base Color']); bb.inputs['Roughness'].default_value = .9; fl.data.materials.append(m)
    fx = {}
    def glow(n, col, build):
        me = bpy.data.meshes.new(n); build(me); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); mt = bpy.data.materials.new(n); b = next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = 2; b.inputs['Base Color'].default_value = (0, 0, 0, 1); me.materials.append(mt); o.hide_render = True; fx[n] = o; return o
    import bmesh
    def cone(me, r0, r1, L, n=8):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r0, radius2=r1, depth=L); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, L / 2)); bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(PI / 2, 3, 'X')); bm.to_mesh(me); bm.free()
    glow('mzL', (1, .55, .1), lambda me: cone(me, .34, .02, 1.1)); glow('mzR', (1, .55, .1), lambda me: cone(me, .34, .02, 1.1)); glow('beam', (1, .32, .06), lambda me: cone(me, .30, .30, 14)); glow('b3L', (1, .25, .05), lambda me: cone(me, .24, .24, 14)); glow('b3R', (1, .25, .05), lambda me: cone(me, .24, .24, 14)); glow('coin', (1, .75, .2), lambda me: cone(me, .10, .10, .03))
    for i in range(4): glow('rk%d' % i, (1, .2, .1), lambda me: cone(me, .12, .03, .8))
    def shm(me):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.45); bm.to_mesh(me); bm.free()
    sh = glow('shield', (1, .55, .08), shm); b = next(x for x in sh.data.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value = .16
    cd = bpy.data.cameras.new('c'); cd.lens = 60; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 400
    D, cz, el = {'HOST': (4.3, .28, 6), 'P1': (14.5, 3.3, 9), 'P2': (16, 3.8, 7), 'P3': (27, 5.6, 8)}[Z]
    def look(y, dz=0., az={'P3': 16, 'P2': 30}.get(Z, 34), d=1.): t = V((0, y, cz + dz)); a, e = math.radians(az), math.radians(el); cam.location = t + V((S(a) * C(e), -C(a) * C(e), S(e))) * D * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    # --- ноги паука
    LG = []
    if Z in ('P1', 'P3'):
        Lu, Ll, n, pre = (1.75, 2.95, 4, 'P1_') if Z == 'P1' else (3.6, 5.6, 8, 'P3_'); bpy.context.view_layer.update()
        for i in range(n):
            hp, kn = O[pre + 'hip%d' % i], O[pre + 'knee%d' % i]; f = kn.matrix_world @ V((0, 0, -Ll)); LG.append(dict(h=hp, k=kn, rest=V((f.x, f.y, 0)), foot=V((f.x, f.y, 0)), up=False, st=0., ov=None, grp=(0, 1, 1, 0)[i] if Z == 'P1' else (0, 1, 0, 1, 1, 0, 1, 0)[i]))
    def ik(L, tg):
        q = L['h'].parent.matrix_world.inverted() @ tg - L['h'].location; h = math.hypot(q.x, q.y); dy = q.z; yaw = math.atan2(q.y, q.x); Dd = max(abs(Lu - Ll) + .001, min(Lu + Ll - .001, math.hypot(h, dy))); d0 = math.hypot(h, dy) or 1e-6; fu, fv = h / d0 * Dd, dy / d0 * Dd; a = (Lu * Lu - Ll * Ll + Dd * Dd) / (2 * Dd); hh = math.sqrt(max(0, Lu * Lu - a * a)); nx, ny = -fv / Dd, fu / Dd
        if ny < 0: nx, ny = -nx, -ny
        kx, ky = a * fu / Dd + hh * nx, a * fv / Dd + hh * ny; p = math.atan2(ky, kx); L['h'].rotation_euler = (ry(yaw) @ rz(p)).to_euler(); L['k'].rotation_euler = rz(-(p - math.atan2(fv - ky, fu - kx) - PI / 2)).to_euler()
    def gait(dt, v, spread, thr, dur, lift, lead):
        busy = [any(l['up'] and l['grp'] == g for l in LG) for g in (0, 1)]; best = max([0, 1], key=lambda g: sum((l['foot'] - (root.matrix_world @ (l['rest'] * spread) + V((0, -v * lead, 0)))).length for l in LG if l['grp'] == g))
        for i, L in enumerate(LG):
            w_ = root.matrix_world @ (L['rest'] * spread); w_ = V((w_.x, w_.y - v * lead, 0))
            if not L['up'] and not busy[1 - L['grp']] and (L['foot'] - w_).length > thr * (1 if L['grp'] == best else 1.15): L['up'] = True; L['st'] = -.06 * (i % 3); L['fr'] = L['foot'].copy(); busy[L['grp']] = True
            if L['up']:
                L['st'] += dt / dur; k = cl(L['st']); kk = E(k); L['foot'] = L['fr'].lerp(w_, kk); L['foot'].z = lift * S(PI * k) ** .8
                if L['st'] >= 1: L['up'] = False; L['foot'] = w_
            ik(L, L['ov'] or L['foot'])
    bad = {}
    if CHECK:
        from mathutils.bvhtree import BVHTree
        def bvh(n): o = O[n]; mw = o.matrix_world; return BVHTree.FromPolygons([mw @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
        PR = {'P1': [('P1_gun%s' % s, 'P1_knee%d' % i) for s in 'LR' for i in range(4)] + [('P1_pod%s' % s, 'P1_knee%d' % i) for s in 'LR' for i in range(4)] + [('P1_banner', 'P1_knee%d' % i) for i in range(4)] + [('P1_bar%s' % s, 'P1_knee%d' % i) for s in 'LR' for i in range(4)] + [('H_handL', 'P1_body'), ('H_handR', 'P1_body'), ('H_head', 'H_torso')], 'P2': [('P2_fist%s' % s, 'P2_' + k) for s in 'LR' for k in ('thighL', 'thighR', 'kneeL', 'kneeR', 'skirtF', 'chest')] + [('P2_elb%s' % s, 'P2_' + k) for s in 'LR' for k in ('chest', 'thighL', 'thighR')] + [('P2_fistL', 'P2_fistR'), ('P2_elbL', 'P2_elbR'), ('P2_kneeL', 'P2_kneeR'), ('P2_skirtF', 'P2_kneeL'), ('P2_skirtF', 'P2_kneeR'), ('P2_skirtF', 'P2_thighL'), ('P2_skirtF', 'P2_thighR')],
              'P3': [('P3_can%s' % s, 'P3_knee%d' % i) for s in 'LR' for i in range(8)] + [('P3_pod%s' % s, 'P3_can%s' % s) for s in 'LR'] + [('P3_wing%d' % i, 'P3_pod%s' % s) for i in range(6) for s in 'LR'] + [('P3_cables', 'P3_knee%d' % i) for i in range(8)] + [('P3_halo', 'P3_wing%d' % i) for i in range(6)], 'HOST': [('H_hand%s' % s, 'H_' + k) for s in 'LR' for k in ('head', 'jaw', 'torso')] + [('H_jaw', 'H_torso'), ('H_head', 'H_torso')]}[Z]
    seat = None
    if Z == 'HOST':
        bpy.ops.mesh.primitive_cube_add(size=1); seat = bpy.context.object; seat.scale = (.62, .50, .50); seat.location = (0, .16, -.27); ms = bpy.data.materials.new('st'); next(x for x in ms.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.33, .012, .02, 1); seat.data.materials.append(ms)
    for si, scn in enumerate(SC[Z]):
        if seat: st_ = scn[1] in ('walk', 'beg'); seat.hide_render = st_; fl.location.z = -.65 if st_ else -.42; seat.location.z = -.21; seat.scale.z = .40
        t = 0.; dt = 1 / 60; fi = 0; nxt = 0.; cur = {}; HP.clear(); root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0); spin = 0.; gsp = 0.; dist = 0.; w = 0.; camy = 0.
        for L in LG: L['foot'] = L['rest'].copy(); L['up'] = False; L['ov'] = None
        for o in fx.values(): o.hide_render = True
        cap = scn[0]; dur = N / FPS; warm = 0 if Z == 'HOST' else (1.4 if scn[3] else .25); T = -warm
        while fi < N:
            q = T; at = q if q >= 0 else 0.; bpy.context.view_layer.update(); oz = 0.
            if Z == 'HOST':
                o = {}; k = scn[1]
                if isinstance(k, dict): o = dict(k)
                elif k == 'coin': c = at % 1.3; o = dict(wind=E(cl(c / .38)) * (1 - cl((c - .38) / .10)), flick=back(cl((c - .38) / .14)) * (1 - E(cl((c - .72) / .45))) if c > .38 else 0, talk=c > .5)
                elif k == 'raise': o = {'raise': back(cl(at / .35)) * (1 - E(cl((at - 1.9) / .5))), 'scream': .25 < at < 2.0, 'lean': -.12 * cl(at / .3)}
                elif k == 'walk': w += dt * 8.2; o = dict(stand=1, walk=w, wk=1, talk=at % 1.6 < .7); root.location = (0, 0, .02 * abs(S(w)))
                elif k == 'beg': o = dict(stand=1, beg=1, talk=1, lean=.16 + .05 * S(t * 2.3)); root.location = (0, 0, 0)
                hostpose(t, o, dt); look(0)
                if k == 'coin':
                    c = at % 1.3; fx['coin'].hide_render = not .46 < c < 1.0; u = (c - .46) / .54; fx['coin'].location = (-.42, -.35 - 1.3 * u, .55 + 1.2 * u - 1.6 * u * u); fx['coin'].rotation_euler = (c * 26, 0, 0)
            elif Z == 'P1':
                ac, v = scn[1], scn[3]; low = bob = tilt = roll = 0.; spread = 1.; o = dict(look=8 * S(t * .8))
                for L in LG: L['ov'] = None
                low += .035 * S(t * 1.9)
                if ac == 10 and v: bob = .07 * S(dist * 2.6); roll = .022 * S(dist * 1.3); tilt = .03
                if ac == 11:
                    f = .8 < at < 2.3; gsp += ((34 if f else 34 * cl(at / .8) if at < .8 else 0) - gsp) * min(1, dt * 5); low += .10 * cl(at / .6); tilt = -.035 * cl((at - .8) / .1) * (1 - cl((at - 2.3) / .3)); o['scream'] = f
                    if f: bob = .018 * S(t * 60); roll = .012 * S(t * 47)
                    for s, sg in (('L', 1), ('R', -1)): rc = (abs(S(t * 38 + sg)) * .09 if f else 0); loc('P1_gun' + s, 0, 0, -rc); rot('P1_gun' + s, .02 * S(t * 60 + sg) if f else 0); fx['mz' + s].hide_render = not (f and S(t * 38 + sg) > 0); fx['mz' + s].location = O['P1_mz' + s].matrix_world.translation; fx['mz' + s].scale = (1, .6 + .5 * abs(S(t * 53 + sg)), 1)
                if ac != 11: gsp += (1.2 - gsp) * min(1, dt * 3)
                spin += gsp * dt; rot('P1_barL', 0, 0, spin); rot('P1_barR', 0, 0, -spin)
                pod = 0
                if ac == 12:
                    pod = back(cl(at / .45)) * (1 - E(cl((at - 2.1) / .35))); o['raise'] = .35 * cl(at / .4) * (1 - cl((at - 2) / .4)); sh_ = [.6 + .35 * i for i in range(4)]
                    for i, tt in enumerate(sh_):
                        sd = 'LR'[i % 2]; u = at - tt; r = fx['rk%d' % i]; r.hide_render = not 0 <= u < .5; a = O['P1_pm' + sd].matrix_world; r.location = a.translation + (a.to_3x3() @ V((0, -1, 0))) * (9 * u + 10 * u * u); r.rotation_euler = a.to_euler(); tilt -= kick(at, tt, .5, .030); low += kick(at, tt, .5, .05)
                    for i, s in enumerate('LR'): loc('P1_pod' + s, 0, 0, -sum(kick(at, tt, .35, .16) for j, tt in enumerate(sh_) if j % 2 == i))
                rot('P1_podL', -.62 * pod); rot('P1_podR', -.62 * pod)
                if ac == 13:
                    up = E(cl(at / .62)) if at < .7 else 1 - cl((at - .7) / .07); tilt = -.25 * up + .10 * kick(at, .77, .6); low += -.38 * up + .34 * kick(at, .77, .7); o['scream'] = .45 < at < 1.1; o['raise'] = .5 * up
                    if at < .77:
                        for i in (0, 2): f_ = LG[i]['rest'] * (.92 + .12 * up); LG[i]['ov'] = V((f_.x, f_.y - .5 * up, 2.3 * max(0, up)))
                if ac == 14: c = at % 1.3; o.update(wind=E(cl(c / .36)) * (1 - cl((c - .36) / .1)), flick=back(cl((c - .36) / .14)) * (1 - E(cl((c - .75) / .4))) if c > .36 else 0, talk=c > .5); fx['coin'].hide_render = not .45 < c < 1.15; u = (c - .45) / .7; p = O['H_handR'].matrix_world.translation; fx['coin'].location = (-.35, -.9 - 5 * u, 4.4 + 2.4 * u - 5 * u * u); fx['coin'].scale = (1.6,) * 3; fx['coin'].rotation_euler = (c * 26, 0, 0)
                if ac == 17: k = E(cl(at / .7)) * (1 - E(cl((at - 2.0) / .4))); low += .28 * k; go = .75 < at < 1.9; tilt = .15 * k - (.10 * cl(at / .3) if at < .5 else 0); roll = .012 * S(t * 18) * go; v = 7.5 if go else 0; o['scream'] = go; o['lean'] = .25 * k; spread = 1.22
                if ac == 15: k = E(cl(at / .4)) * (1 - cl((at - 2.2) / .25)); o['raise'] = k; o['talk'] = 1; fx['shield'].hide_render = k < .1; s_ = .2 + .8 * back(cl(k)); fx['shield'].scale = (s_, s_, s_); fx['shield'].location = (0, root.location.y - .3, 4.0); fx['shield'].rotation_euler = (0, 0, t * .6)
                if ac == 16: k = E(cl(at / .25)); low += (.95 + .05 * S(t * 3)) * k; roll = .085 * S(t * 2.2) * k; tilt = .13 * k; spread = 1.28; o = dict(daze=1)
                root.location.y -= v * dt; dist += v * dt; c_ = cur; kk = min(1, dt * 16)
                for k, x in (('low', low), ('tilt', tilt), ('roll', roll)): c_[k] = c_.get(k, x) + (x - c_.get(k, x)) * kk
                loc('P1_body', 0, -c_['low'] + bob, 0); rot('P1_body', c_['tilt'], 0, c_['roll']); bpy.context.view_layer.update(); gait(dt, v, spread, 1.7 if ac == 17 else 1.05, .17 if ac == 17 else .30, .6 if ac == 17 else .85, .10 if ac == 17 else .22)
                c_['ban'] = c_.get('ban', 0) + (cl(v / 8) * .30 - c_['tilt'] * 1.4 + .05 * S(t * 2.1) - c_.get('ban', 0)) * min(1, dt * 5); rot('P1_banner', c_['ban'], 0, -c_['roll'] * 1.5); hostpose(t, o, dt); camy += (root.location.y - camy) * min(1, dt * (30 if ac != 17 else 6)); look(camy)
            elif Z == 'P2':
                ac, wk = scn[1], scn[3]; w += dt * 5.0 if wk else 0; P = p2(ac, at, t, 1. if wk else 0., w); kk = min(1, dt * (22 if ac != 30 else 12))
                for k, x in P.items(): cur[k] = cur.get(k, x) + (x - cur.get(k, x)) * kk
                for k in ('fist', 'beam'): cur[k] = P.get(k, 0)
                cur['py'] = P['py']; A = cur; root.location = (0, root.location.y - (3.0 * dt if wk else 0), A['py']); loc('P2_pelvis', A['sway'], A['pel'], 0); rot('P2_pelvis', 0, A['tw'] * .4 + A['hip'], A['sway'] * .6); rot('P2_chest', A['lean'], A['tw'] - A['hip'], -A['sway'] * .5)
                for s, sg in (('L', 1), ('R', -1)): rot('P2_thigh' + s, A['th' + s]); rot('P2_knee' + s, A['kn' + s]); rot('P2_foot' + s, -A['th' + s] - A['kn' + s] * .92); rot('P2_arm' + s, A['sh' + s], 0, sg * A['ab' + s]); rot('P2_elb' + s, A['el' + s])
                f = A['fist']; loc('P2_fistR', 0, 0, 0)
                if f: d = O['P2_fistR'].parent.matrix_world.to_3x3().inverted() @ V((0, -1, -.06)); O['P2_fistR'].location = B['P2_fistR'][0] + d * 9 * f
                fx['beam'].hide_render = not A['beam']
                if A['beam']: m4 = O['P2_chest'].matrix_world; fx['beam'].location = m4 @ V((0, -1.1, 1.15)); e = m4.to_euler(); fx['beam'].rotation_euler = (e.x + .42, 0, e.z); fx['beam'].scale = (1 + .2 * S(t * 40), 1, 1 + .2 * S(t * 40))
                vy = (A['lean'] - cur.get('pl', A['lean'])) / dt; cur['pl'] = A['lean']; tgt = max(-.95, min(0, min(A['thL'], A['thR'])) * .72 - max(0, A['lean']) * .35); cur['sf'] = cur.get('sf', tgt) + (tgt - cur.get('sf', tgt)) * min(1, dt * 14); rot('P2_skirtF', cur['sf'] + .03 * S(t * 2)); tb = max(0, max(A['thL'], A['thR'])) * .5 + max(0, A['lean']) * .3 + (.10 if wk else 0); cur['sb'] = cur.get('sb', tb) + (tb - cur.get('sb', tb)) * min(1, dt * 8); rot('P2_skirtB', cur['sb'] + .04 * S(t * 2.4))
                bpy.context.view_layer.update(); zmin = min((O['P2_foot' + s].matrix_world @ V((0, dy, -.98))).z for s in 'LR' for dy in (-.9, .4)) - A['py']; root.location.z -= zmin
                hostpose(t, dict(scream=ac in (31, 38, 34, 36) and .3 < at < 1.9, daze=ac == 37, talk=ac == 35, look=0, lean=.0, **{'raise': .5 if ac == 38 and at < 2 else 0}), dt); look(root.location.y, A['py'] * .45 + (.5 if ac in (31, 38) else 0), d=1.55 if ac == 34 else 1.1)
            else:
                ac, v = scn[1], scn[3]; low = .06 * S(t * 1.1); tilt = roll = 0.; spread = 1.; wing = 0.; cs = 1.; open_ = .12 + .10 * S(t * 1.7); o = dict(look=0); hs = .5
                for L in LG: L['ov'] = None
                if v: low += .13 * S(dist * 1.5); roll = .02 * S(dist * .75); tilt = .03
                if ac in (50, 52, 53, 54): wing = -.16
                if ac == 51: wing = (.62 * back(cl(at / .4)) + .07 * S(t * 14)) * (1 - E(cl((at - 2.2) / .35))) - .16 * E(cl((at - 2.2) / .35)); low += .25 * cl(at / .5); tilt = -.06 * cl(at / .5); o['raise'] = cl(at / .4); o['scream'] = at > .4
                rc = {'L': 0., 'R': 0.}; fire = False
                if ac == 52:
                    ch = cl(at / 1.0); fire = 1.05 < at < 2.35; tilt = .05 * ch; low += .35 * ch; o['scream'] = fire
                    for s, sg in (('L', 1), ('R', -1)): rc[s] = kick(at, 1.05, .5, .55) + (.06 * abs(S(t * 43 + sg)) if fire else .03 * ch * S(t * 60)); fx['b3' + s].hide_render = not fire
                for s, sg in (('L', 1), ('R', -1)): loc('P3_can' + s, 0, 0, -rc[s]); rot('P3_can' + s, (.10 * cl(at / .6) if ac == 52 else 0), -sg * (.06 * C(1.6 * (at - 1.05)) if fire else 0))
                pod = 0
                if ac == 53:
                    pod = back(cl(at / .4)) * (1 - E(cl((at - 2.1) / .4))); sh_ = [.5 + .38 * i for i in range(4)]
                    for i, tt in enumerate(sh_): sd = 'LR'[i % 2]; u = at - tt; r = fx['rk%d' % i]; r.hide_render = not 0 <= u < .5; a = O['P3_pm' + sd].matrix_world; r.location = a.translation + (a.to_3x3() @ V((0, -1, 0))) * (14 * u + 14 * u * u); r.rotation_euler = a.to_euler(); r.scale = (1.6,) * 3; tilt -= kick(at, tt, .5, .02); low += kick(at, tt, .5, .10)
                    for i, s in enumerate('LR'): loc('P3_pod' + s, 0, 0, -sum(kick(at, tt, .35, .25) for j, tt in enumerate(sh_) if j % 2 == i))
                rot('P3_podL', -.55 * pod); rot('P3_podR', -.55 * pod)
                if ac == 54:
                    c = at % 1.3; L = LG[0]; y = E(cl(c / .55)) * 4.6 if c < .55 else 4.6 * (1 - cl((c - .55) / .10)) if c < .65 else 0; k = E(cl(c / .45)) * (1 - E(cl((c - 1.0) / .28))); f_ = L['rest']; L['ov'] = V((f_.x * (1 + .07 * k), f_.y - 2.0 * k, y if c < 1.0 else 1.2 * S(PI * cl((c - 1.0) / .28)))); roll = -.05 * E(cl(c / .5)) * (1 - cl((c - .55) / .1)) + .04 * kick(c, .65, .5); tilt = .04 * k; o['scream'] = .5 < c < .9
                if ac == 58:
                    k = E(cl(at / .4)) * (1 - E(cl((at - 2.2) / .35))); sh_ = (.7, 1.25, 1.8); wing = .46 * k + .04 * S(t * 22) * k - .30 * sum(kick(at, tt, .4) for tt in sh_); tilt = -.10 * k + .10 * sum(kick(at, tt, .35) for tt in sh_); low += .3 * k; o['scream'] = k > .5; o['raise'] = k
                    for i in range(4): a = O['P3_wing%d' % (0, 2, 3, 5)[i]].matrix_world; u = min([at - tt for tt in sh_ if at >= tt] or [9]); r_ = fx['rk%d' % i]; r_.hide_render = u > .45; r_.location = a @ V(((-3 if i < 2 else 3), -.4 - 26 * u, 0)); r_.rotation_euler = (.12, 0, 0); r_.scale = (2.2, 1.6, 2.2)
                if ac == 59:
                    k = E(cl(at / .4)) * (1 - E(cl((at - 2.0) / .4))); low += .45 * k; roll = .03 * S(t * 24) * cl((at - .2) / .2) * (1 - cl((at - .9) / .2)); tilt = -.05 * k; o['scream'] = .5 < at < 1.5; o['raise'] = .6 * k
                    for i in range(3): u = at - .75 - i * .16; r_ = fx['rk%d' % i]; r_.hide_render = not 0 < u < 1.5; an = (i - 1) * 1.1; r_.location = (S(an) * 5 * cl(u / .7), root.location.y - C(an) * 6 * cl(u / .7), 1.6 + 3.2 * E(cl(u / .9)) + .2 * S(t * 7 + i)); r_.scale = (3.2, .9, 3.2); r_.rotation_euler = (0, 0, t * 3)
                if ac == 57: k = E(cl(at / .5)) * (1 - E(cl((at - 2.2) / .35))); low += .6 * k; tilt = .12 * k; cs = 1 + .25 * k + .05 * S(t * 22) * k; open_ = 1.15 * k; wing = .42 * k + .04 * S(t * 19) * k; o['scream'] = k > .4; roll = .012 * S(t * 31) * k
                if ac == 55: k = E(cl(at / .7)); low += 1.8 * k; cs = 1 + .18 * k * at; open_ = .55 * k + .1 * S(t * 18) * k; hs = 3; roll = .006 * S(t * 40) * at; o['scream'] = 1; wing = -.15 * k
                if ac == 56: k = E(cl(at / .3)); low += 2.7 * k; roll = .05 * S(t * 2.3) * k; spread = 1 + .13 * k; wing = -.45 * k; open_ = .9 * k; cs = .8 + .12 * abs(S(t * 9)); o = dict(daze=1); tilt = .05 * k
                root.location.y -= v * dt; dist += v * dt; kk = min(1, dt * 14)
                for k, x in (('low', low), ('tilt', tilt), ('roll', roll), ('wing', wing), ('open', open_), ('cs', cs)): cur[k] = cur.get(k, x) + (x - cur.get(k, x)) * kk
                loc('P3_body', 0, -cur['low'], 0); rot('P3_body', cur['tilt'], 0, cur['roll']); bpy.context.view_layer.update(); gait(dt, v, spread, 1.75, .46, 2.0, .30)
                for i in range(6): s = -1 if i < 3 else 1; f_ = S(t * 2 + i) * .035 + cur['wing'] * (.40 + .14 * (i % 3)); rot('P3_wing%d' % i, 0, 0, s * f_)
                spin += dt * hs; rot('P3_halo', 0, 0, spin); gsp += dt * (9 if ac in (55, 57) else 1.6); rot('P3_core', 0, 0, -gsp); O['P3_core'].scale = (cur['cs'],) * 3
                for i in range(12): a = (i + .5) / 12 * 2 * PI; U_ = V((C(a), 0, S(a))); ax_ = U_.cross(V((0, 1, 0))); O['P3_tooth%d' % i].rotation_euler = Matrix.Rotation(-(cur['open'] + .05 * S(t * 3 + i) * cur['open']) * 1.15, 3, ax_).to_euler()
                cur['cx'] = cur.get('cx', 0) + (-cur['tilt'] * 1.5 + cl(v / 5) * .10 - cur.get('cx', 0)) * min(1, dt * 4); rot('P3_cables', cur['cx'] + .04 * S(t * 1.3), 0, .04 * C(t * 1.1) - cur['roll'] * 1.5); hostpose(t, o, dt); bpy.context.view_layer.update()
                for s in 'LR':
                    if fire: m4 = O['P3_cm' + s].matrix_world; fx['b3' + s].location = m4.translation; e = m4.to_euler(); fx['b3' + s].rotation_euler = (e.x + .30, 0, e.z); fx['b3' + s].scale = (1 + .15 * S(t * 50), 1, 1 + .15 * S(t * 50))
                look(root.location.y, -.2)
            if T >= nxt - 1e-6 and T >= 0:
                bpy.context.view_layer.update(); sc.render.filepath = os.path.join(OUT, 'pa_%s_%d_%02d.png' % (Z, si, fi))
                if CHECK:
                    if fi % 2 == 0:
                        tr = {}
                        for a, b in PR:
                            for n in (a, b):
                                if n not in tr: tr[n] = bvh(n)
                            c = len(tr[a].overlap(tr[b]))
                            if c: k = (cap, a, b); bad[k] = max(bad.get(k, 0), c)
                else: bpy.ops.render.render(write_still=True)
                fi += 1; nxt += 1 / FPS
            T += dt; t += dt
    for k, c in sorted(bad.items()): print('@@', k, c) if c > 12 and not (k[1] == 'H_head' and k[2] == 'H_torso') else None


def main():
    import subprocess, tempfile
    sys.path.insert(0, os.path.join(R, '..', 'dev')); from ugenv import BLENDER
    from PIL import Image, ImageDraw, ImageFont
    D = os.path.join(tempfile.gettempdir(), 'ug_mob'); F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 20); A = sys.argv[1:]; chk = '--check' in A
    for Z in [a for a in A if a in SC] or list(SC):
        p = subprocess.run([BLENDER, '-b', os.path.join(D, 'pep.blend'), '-P', os.path.abspath(__file__), '--', Z, D, '1' if chk else '0'], capture_output=True, text=True, encoding='utf-8', errors='replace'); er = [l for l in (p.stdout + p.stderr).splitlines() if 'Error' in l or 'line ' in l or l.startswith('@@')]
        print(Z, '\n'.join(er[:60]) or 'ok')
        if chk: continue
        k = len(SC[Z]); cols = 3; rows = (k + cols - 1) // cols; fr = []
        for i in range(N):
            im = Image.new('RGB', (cols * TILE, rows * (TILE + 30)), (20, 20, 26)); d = ImageDraw.Draw(im)
            for s in range(k): x, y = s % cols * TILE, s // cols * (TILE + 30); im.paste(Image.open(os.path.join(D, 'pa_%s_%d_%02d.png' % (Z, s, i))).convert('RGB'), (x, y)); d.text((x + TILE / 2, y + TILE + 14), SC[Z][s][0], font=F, fill=(240, 225, 190), anchor='mm')
            fr.append(im)
        fr[0].save(os.path.join(D, 'pep_%s.gif' % Z), save_all=True, append_images=fr[1:], duration=round(1000 / FPS), loop=0); sh = Image.new('RGB', (8 * 240, k * 240), (0, 0, 0))
        for s in range(k):
            for j in range(8): sh.paste(Image.open(os.path.join(D, 'pa_%s_%d_%02d.png' % (Z, s, round(j * (N - 1) / 7)))).convert('RGB').resize((240, 240)), (j * 240, s * 240))
        sh.save(os.path.join(D, 'pep_%s_sheet.png' % Z)); print(Z, 'gif', os.path.getsize(os.path.join(D, 'pep_%s.gif' % Z)) // 1024, 'КБ')


if '--' in sys.argv: main_blender()
elif __name__ == '__main__': main()
