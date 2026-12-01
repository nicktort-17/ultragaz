# Переходы Пепсштейна в размерах игры: пробуждение (5), I→II (20), II→III (40), крах (60).
#   python blender/pep_trans.py [wake t12 t23 death]  → %TEMP%/ug_mob/pep_tr_<имя>.gif и раскадровка
# Тайминги — как в dev/parts/pep.js: 20 длится 5.6 с (подмена машины на 1.6), 40 — 8 с (паук садится на 3.0), 60 — выброс старика на 2.8.
import sys, os, math
R = os.path.dirname(os.path.abspath(__file__)); FPS, TILE = 10, 480
LEN = dict(wake=3.4, t12=5.4, t23=7.8, death=5.0)
NAME = dict(wake='пробуждение', t12='переход I → II', t23='переход II → III', death='крах и выброс старика')


def main_blender():
    import bpy, bmesh, random
    from mathutils import Vector as V, Matrix
    sys.path.insert(0, R); sys.argv0 = sys.argv; import mob_lib
    ns = {'__name__': 'pa', '__file__': os.path.join(R, 'pep_anim.py')}; src = open(ns['__file__'], encoding='utf8').read(); exec(compile(src[:src.index('def main_blender')], 'pa', 'exec'), ns)
    host, p2, E, cl, back, kick, S, C, PI = (ns[k] for k in ('host', 'p2', 'E', 'cl', 'back', 'kick', 'S', 'C', 'PI'))
    K, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; O = bpy.data.objects; sc = bpy.context.scene; mob_lib.preview(); rn = random.Random(5)
    B = {o.name: (o.location.copy(), o.rotation_euler.to_matrix()) for o in O}
    rx, ry, rz = (lambda a: Matrix.Rotation(a, 3, 'X')), (lambda a: Matrix.Rotation(a, 3, 'Z')), (lambda a: Matrix.Rotation(-a, 3, 'Y'))
    def rot(n, x=0., y=0., z=0.): O[n].rotation_euler = (B[n][1] @ (rx(x) @ ry(y) @ rz(z))).to_euler()
    def loc(n, x=0., y=0., z=0.): O[n].location = B[n][0] + V((x, -z, y))
    def sca(n, s): O[n].scale = (max(s, .001),) * 3
    def kids(o): return [o] + [x for c in o.children for x in kids(c)]
    def show(r, v):
        for o in kids(O[r]): o.hide_render = not v
    def up(): bpy.context.view_layer.update()
    for r, k in (('PH1', 1.3), ('PH2', 1.3), ('PH3', 1.12), ('HOST', 1)): O[r].location = (0, 0, 0); O[r].scale = (k,) * 3
    H = O['HOST']; HP = {}
    def hostpose(t, o, dt):
        for k, v in host(t, o).items():
            c = HP.setdefault(k, list(v))
            for i in range(3): c[i] += (v[i] - c[i]) * min(1, dt * 14)
            rot('H_' + k, *[math.radians(x) for x in c])
    def ride(seat): M = O[seat].matrix_world; H.location = M.translation; H.rotation_euler = M.to_euler()
    # ---------- свет, пол, камера
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = int(TILE * 1.25); sc.render.resolution_y = TILE; sc.view_settings.view_transform = 'Standard'
    try: sc.eevee.taa_render_samples = 8
    except AttributeError: pass
    w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.10, .10, .13, 1); bg.inputs[1].default_value = 1; sc.world = w
    for e, en, c in (((50, 0, 30), 3.2, (1, .95, .88)), ((70, 0, -120), 2.0, (.55, .7, 1)), ((25, 0, 170), 1.0, (1, .8, .7))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.01)); fl = bpy.context.object; m = bpy.data.materials.new('floor'); nt = m.node_tree; bb = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); ck = nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 75; ck.inputs['Color1'].default_value = (.05, .05, .065, 1); ck.inputs['Color2'].default_value = (.068, .066, .085, 1); uvn = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uvn.outputs[0], ck.inputs['Vector']); nt.links.new(ck.outputs[0], bb.inputs['Base Color']); bb.inputs['Roughness'].default_value = 1; bb.inputs['Specular IOR Level'].default_value = 0; fl.data.materials.append(m)
    cd = bpy.data.cameras.new('c'); cd.lens = 50; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 500; shk = [0.]
    def look(t, az, el, d): a, e = math.radians(az), math.radians(el); t = V(t) + V((rn.uniform(-1, 1), 0, rn.uniform(-1, 1))) * shk[0]; cam.location = t + V((S(a) * C(e), -C(a) * C(e), S(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    # ---------- частицы: пар, пыль, искры, огонь
    def mat(n, col, em): m = bpy.data.materials.new(n); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .9; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = em; return m
    MT = dict(steam=mat('steam', (.55, .52, .50), .12), dust=mat('dust', (.30, .26, .22), .05), fire=mat('fire', (1, .30, .04), 2.2), spark=mat('spark', (1, .75, .2), 2.5), smoke=mat('smoke', (.05, .045, .05), 0), hot=mat('hot', (1, .55, .12), 3)); PT = []; POOL = {k: [] for k in MT}
    def prim(k):
        for p in POOL[k]:
            if p['t'] >= p['T']: return p
        me = bpy.data.meshes.new('p'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1) if k in ('steam', 'dust', 'smoke', 'fire') else bmesh.ops.create_cube(bm, size=1.2); bm.to_mesh(me); bm.free(); me.materials.append(MT[k]); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); p = dict(o=o, t=1, T=0); POOL[k].append(p); PT.append(p); return p
    def puff(k, pos, n, spd, life, size, g=0., upv=0.):
        for _ in range(n): a = rn.uniform(0, 2 * PI); z = rn.uniform(-1, 1); q = math.sqrt(1 - z * z); p = prim(k); p.update(t=0, T=life * rn.uniform(.6, 1.2), p=V(pos) + V((rn.uniform(-.3, .3),) * 3) * size, v=V((C(a) * q, S(a) * q, abs(z) if k == 'dust' else z)) * spd * rn.uniform(.35, 1) + V((0, 0, upv)), s=size * rn.uniform(.5, 1), g=g)
    def ringp(k, x, y, n, spd, size):
        for i in range(n): a = i / n * 2 * PI; p = prim(k); p.update(t=0, T=.7 * rn.uniform(.8, 1.2), p=V((x + C(a), y + S(a), .25)), v=V((C(a) * spd, S(a) * spd, rn.uniform(.5, 2))), s=size * rn.uniform(.6, 1), g=2)
    def parts(dt):
        for p in PT:
            p['t'] += dt; o = p['o']; o.hide_render = p['t'] >= p['T']
            if o.hide_render: continue
            p['v'].z -= p['g'] * dt; p['v'] *= 1 - min(1, dt * 1.6); p['p'] = p['p'] + p['v'] * dt; p['p'].z = max(p['p'].z, .05); k = p['t'] / p['T']; o.location = p['p']; o.scale = (p['s'] * (.35 + .65 * min(1, k * 4)) * (1 - k * k),) * 3; o.rotation_euler = (p['t'] * 3, p['t'] * 2, 0)
    # ---------- ноги пауков
    LEG = {}
    for pre, r, n, Lu, Ll in (('P1_', 'PH1', 4, 1.75, 2.95), ('P3_', 'PH3', 8, 3.6, 5.6)):
        up(); L_ = []
        for i in range(n): f = O[r].matrix_world.inverted() @ (O[pre + 'knee%d' % i].matrix_world @ V((0, 0, -Ll))); L_.append(dict(h=O[pre + 'hip%d' % i], k=O[pre + 'knee%d' % i], rest=V((f.x, f.y, 0)), foot=None, up=False, st=0., grp=((0, 1, 1, 0) if n == 4 else (0, 1, 0, 1, 1, 0, 1, 0))[i], Lu=Lu, Ll=Ll))
        LEG[pre] = L_
    def ik(L, tg):
        Lu, Ll = L['Lu'], L['Ll']; q = L['h'].parent.matrix_world.inverted() @ V(tg) - L['h'].location; h, dy = math.hypot(q.x, q.y), q.z; yaw = math.atan2(q.y, q.x); d0 = math.hypot(h, dy) or 1e-6; D = max(abs(Lu - Ll) + .001, min(Lu + Ll - .001, d0)); fu, fv = h / d0 * D, dy / d0 * D; a = (Lu * Lu - Ll * Ll + D * D) / (2 * D); hh = math.sqrt(max(0, Lu * Lu - a * a)); nx, ny = -fv / D, fu / D
        if ny < 0: nx, ny = -nx, -ny
        kx, ky = a * fu / D + hh * nx, a * fv / D + hh * ny; p = math.atan2(ky, kx); L['h'].rotation_euler = (ry(yaw) @ rz(p)).to_euler(); L['k'].rotation_euler = rz(-(p - math.atan2(fv - ky, fu - kx) - PI / 2)).to_euler()
    def stand(pre, r, spread, dt, thr, dur, lift):      # ноги стоят, переступают, если точка покоя ушла
        M = O[r].matrix_world; L_ = LEG[pre]; busy = [any(l['up'] and l['grp'] == g for l in L_) for g in (0, 1)]
        for L in L_:
            w_ = M @ (L['rest'] * spread); w_.z = 0
            if L['foot'] is None: L['foot'] = w_.copy()
            if not L['up'] and not busy[1 - L['grp']] and (L['foot'] - w_).length > thr: L.update(up=True, st=0., fr=L['foot'].copy()); busy[L['grp']] = True
            if L['up']:
                L['st'] += dt / dur; k = cl(L['st']); L['foot'] = L['fr'].lerp(w_, E(k)); L['foot'].z = lift * S(PI * k)
                if k >= 1: L['up'] = False; puff('dust', w_, 2, 1.5, .5, .35)
            ik(L, L['foot'])
    def mech(P, dt, cur, kk=22):
        for k, x in P.items(): cur[k] = cur.get(k, x) + (x - cur.get(k, x)) * min(1, dt * kk)
        A = cur; loc('P2_pelvis', 0, A['pel'], 0); rot('P2_pelvis', 0, A['tw'] * .4, 0); rot('P2_chest', A['lean'], A['tw'])
        for s, sg in (('L', 1), ('R', -1)): rot('P2_thigh' + s, A['th' + s]); rot('P2_knee' + s, A['kn' + s]); rot('P2_foot' + s, -A['th' + s] - A['kn' + s] * .92); rot('P2_arm' + s, A['sh' + s], 0, sg * A['ab' + s]); rot('P2_elb' + s, A['el' + s])
        rot('P2_skirtF', max(-.95, min(0, min(A['thL'], A['thR'])) * .72 - max(0, A['lean']) * .35)); rot('P2_skirtB', max(0, A['lean']) * .3)
    def ground():       # стопы меха на полу
        up(); z = min((O['P2_foot' + s].matrix_world @ V((0, dy, -.98))).z for s in 'LR' for dy in (-.9, .4)); O['PH2'].location.z -= z; up()
    MP = lambda **k: dict(dict(pel=0, lean=0, tw=0, thL=0, thR=0, knL=.05, knR=.05, shL=0, shR=0, elL=-.1, elR=-.1, abL=.1, abR=.1), **k)
    KN = MP(thL=-1.30, knL=1.55, thR=.22, knR=1.70, lean=.36, shR=-.55, elR=-.5, abL=.06)
    show('PH1', K in ('wake', 't12')); show('PH2', K == 't23'); show('PH3', K == 'death'); cur = {}; once = set(); ej = {}
    def first(n, c):
        if c and n not in once: once.add(n); return True
        return False
    def p3head(t, wing, open_, cs, hs, dt, w=None):
        for i in range(6): s = -1 if i < 3 else 1; rot('P3_wing%d' % i, 0, 0, s * (S(t * 2 + i) * .03 + (w[i % 3] if w else wing) * (.46 + .20 * (i % 3))))
        cur['hs'] = cur.get('hs', 0) + hs * dt; rot('P3_halo', 0, 0, cur['hs']); rot('P3_core', 0, 0, -cur['hs'] * 2.2); sca('P3_core', cs)
        for i in range(12): a = (i + .5) / 12 * 2 * PI; O['P3_tooth%d' % i].rotation_euler = Matrix.Rotation(-open_ * 1.15, 3, V((C(a), 0, S(a))).cross(V((0, 1, 0)))).to_euler()
    t = 0.; dt = 1 / 60; fi = 0; nxt = 0.; NF = round(LEN[K] * FPS)
    while fi < NF:
        shk[0] *= 1 - min(1, dt * 5)
        if K == 'wake':
            r = E(cl((t - .75) / .9)); low = 1.6 * (1 - r) + .22 * kick(t, 1.65, .8) - .30 * E(cl((t - 1.9) / .25)) * (1 - cl((t - 2.2) / .08)) + .40 * kick(t, 2.28, .7); tilt = .13 * (1 - r) - .16 * E(cl((t - 1.9) / .25)) * (1 - cl((t - 2.2) / .08)) + .08 * kick(t, 2.28, .6); sh = S(t * 34) * (.05 if .6 < t < 1.3 else 0)
            loc('P1_body', 0, -low, 0); rot('P1_body', tilt, 0, sh + .03 * S(t * 2) * r); up(); L_ = LEG['P1_']; sp = 1.22 - .22 * r
            for i, L in enumerate(L_):
                f = O['PH1'].matrix_world @ (L['rest'] * sp); u = cl((t - .85 - i * .12) / .30); f.z = .9 * S(PI * u) if 0 < u < 1 else 0
                if i in (0, 2): q = E(cl((t - 1.9) / .25)) * (1 - cl((t - 2.2) / .08)); f.z += 2.4 * q; f.y -= .6 * q
                ik(L, f)
                if first('d%d' % i, u >= 1): puff('dust', f, 4, 2.5, .6, .4)
            g = 30 * cl((t - 1.2) / .8) * (1 - .7 * cl((t - 2.6) / .6)); cur['g'] = cur.get('g', 0) + g * dt; rot('P1_barL', 0, 0, cur['g']); rot('P1_barR', 0, 0, -cur['g']); rot('P1_banner', .25 * (1 - r) + .1 * S(t * 3)); pd = -.5 * back(cl((t - 1.5) / .3)) * (1 - E(cl((t - 2.0) / .3))); rot('P1_podL', pd); rot('P1_podR', pd)
            if first('st', t > .7): puff('steam', (1.3, .9, 5.6), 8, 2.5, 1, .5, upv=2); puff('steam', (-1.3, .9, 5.6), 8, 2.5, 1, .5, upv=2)
            if first('sl', t > 2.28): shk[0] = .35; ringp('dust', 0, -1, 26, 9, .6)
            up(); ride('P1_seat'); hostpose(t, dict(sleep=t < .55, scream=1.55 < t < 2.9, **{'raise': back(cl((t - 1.75) / .3)) * (1 - E(cl((t - 2.7) / .4))), 'lean': -.12 * cl((t - .55) / .15) * (1 - cl((t - .9) / .3))}), dt); look((0, 0, 4.2), 30, 8, 21)
        elif K == 't12':
            # 0–.8 оседает · .8–1.15 оружие отстреливается, ноги втягиваются · 1.05–1.6 из-под котла выезжают ноги меха · 1.6 взрыв пара: котёл раскрывается в грудь, руки, кулаки · 3.4 удар
            k = E(cl(t / .8)); low = 1.5 * k + .25 * kick(t, .8, .6); lift = E(cl((t - 1.05) / .5)); v1 = t < 1.6
            if v1:
                rot('P1_body', .16 * k * (1 - lift), S(t * 2) * .02, (S(t * 15) * .05 * k) * (1 - lift) + (S(t * 40) * .03 if t > 1.2 else 0)); sq = 1 - .10 * E(cl((t - 1.3) / .25)) + .06 * S(t * 50) * cl((t - 1.2) / .3); O['P1_body'].scale = (sq, sq, 1 / sq)
                if t < 1.0: loc('P1_body', 0, -low, 0)
                up(); sh = 1 - .96 * E(cl((t - .85) / .40))
                for i, L in enumerate(LEG['P1_']):
                    f = O['PH1'].matrix_world @ (L['rest'] * (1 + .22 * k)); f.z = 0
                    if t < .85: ik(L, f)
                    else: q = E(cl((t - .85) / .3)); e = L['h'].rotation_euler.copy(); L['h'].scale = (max(sh, .02),) * 3; L['k'].rotation_euler = rz(-2.1 * q - .6).to_euler()
                for j, (n, vx, vy, vz, t0) in enumerate((('P1_gunL', 5, -3, 5, .85), ('P1_gunR', -5, -3, 5, .92), ('P1_podL', 4.5, 2, 7, 1.0), ('P1_podR', -4.5, 2, 7, 1.06), ('P1_banner', 0, -6, 2.5, .95))):
                    u = t - t0
                    if u > 0: O[n].location = B[n][0] + V((vx * u, vy * u, max(vz * u - 9 * u * u, -2.2))); rot(n, u * 4 * (1 if j % 2 else -1), u * 3, u * 2)
                    if first(n, u > 0): p = O[n].matrix_world.translation; puff('spark', p, 10, 8, .5, .10, g=10); puff('fire', p, 3, 2, .3, .4); shk[0] = .2
                if rn.random() < dt * 30 * k: puff('steam', O['P1_body'].matrix_world @ V((rn.uniform(-1, 1), rn.uniform(-1, 1), 0)), 2, 3, .8, .5, upv=3)
                if rn.random() < dt * 14: puff('spark', O['P1_body'].matrix_world @ V((rn.uniform(-1, 1), -1.2, 0)), 4, 6, .5, .08, g=10)
            if first('fall', t > .8): shk[0] = .35; ringp('dust', 0, 0, 26, 9, .7)
            if t > 1.02:
                if first('p2', True): show('PH2', True)
                lg = .08 + .92 * E(cl((t - 1.05) / .6)); q1 = cl((t - 1.6) / .35); rise = E(cl((t - 2.5) / .75)); cr = 1 - rise
                sl = cl((t - 3.45) / .35); u_ = E(cl((t - 3.0) / .40)) * (1 - cl((t - 3.45) / .12)); dn = cl((t - 3.45) / .12) * (1 - E(cl((t - 3.85) / .6)))
                P = MP(thL=-1.15 * cr, thR=-1.05 * cr, knL=.05 + 2.0 * cr, knR=.05 + 1.95 * cr, lean=.55 * cr, shL=-.35 * cr, shR=-.35 * cr, elL=-1.2 * cr - .1, elR=-1.2 * cr - .1, abL=.1 + .25 * cr, abR=.1 + .25 * cr)
                for a, b, c_ in (('shL', -2.75, -1.22), ('shR', -2.75, -1.22), ('lean', -.2, .85), ('elL', -.6, 0), ('elR', -.6, 0), ('thL', -.15, -.95), ('thR', .1, -.5), ('knL', .2, 1.6), ('knR', .1, 1.45), ('abL', .22, .1), ('abR', .22, .06)): P[a] += b * u_ + c_ * dn
                if t > 4.5: br = S(t * 1.6); P['lean'] += .02 * br; P['shL'] += .04 * br; P['shR'] += .04 * br
                mech(P, dt, cur, 26)
                for s in 'LR': sca('P2_thigh' + s, lg)
                O['P2_chest'].scale = (max(.001, .5 + .5 * back(q1)),) * 3 if t >= 1.6 else (.001,) * 3
                for s, o_ in (('L', 0), ('R', .18)): sca('P2_arm' + s, max(.001, .2 + .8 * back(cl((t - 1.95 - o_) / .30))) if t > 1.95 + o_ else .001); sca('P2_elb' + s, max(.001, .2 + .8 * back(cl((t - 2.15 - o_) / .26))) if t > 2.15 + o_ else .001); sca('P2_fist' + s, max(.001, .3 + .7 * back(cl((t - 2.38 - o_) / .22))) if t > 2.38 + o_ else .001)
                for n, t0 in (('P2_skirtF', 1.75), ('P2_skirtB', 1.8)): sca(n, back(cl((t - t0) / .25)) if t > t0 else .001)
                O['PH2'].location.z = 0; ground()
                for s, o_ in (('L', 0), ('R', .18)):
                    for n, t0 in (('arm', 2.2), ('elb', 2.38), ('fist', 2.58)):
                        if first(n + s, t > t0 + o_): p = O['P2_%s%s' % (n, s)].matrix_world.translation; puff('spark', p, 7, 6, .4, .10, g=8); puff('steam', p, 3, 2, .6, .4); shk[0] = max(shk[0], .12)
                if v1: pz = O['P2_pelvis'].matrix_world.translation.z; O['P1_body'].location = B['P1_body'][0] + V((0, 0, (pz + 1.45) / 1.3 - 2.6)); up()
                if first('boom', t >= 1.6):
                    show('PH1', False); p = O['P2_chest'].matrix_world.translation + V((0, 0, 1.2)); puff('steam', p, 46, 10, 1.1, 1.3, upv=1); puff('fire', p, 14, 7, .45, .9); puff('spark', p, 30, 13, .8, .14, g=10); ringp('dust', 0, 0, 30, 12, .8); shk[0] = .6
                if first('hit', t > 3.57): shk[0] = .7; ringp('dust', 0, -4, 36, 13, .9); puff('spark', (1.8, -4.5, .5), 14, 9, .6, .13, g=10); puff('spark', (-1.8, -4.5, .5), 14, 9, .6, .13, g=10)
                if t > 2.4 and rn.random() < dt * 16: puff('steam', O['P2_chest'].matrix_world @ V((rn.choice((-1.02, 1.02)), .45, 3.2)), 1, 1, 1.1, .45, upv=3)
            up()
            if t < 1.55: ride('P1_seat'); ej['a'] = H.location.copy()
            else:
                u = cl((t - 1.55) / .75); M = O['P2_seat'].matrix_world; H.location = ej['a'].lerp(M.translation, E(u)) + V((0, 0, 1.6 * S(PI * u))); e = M.to_euler(); H.rotation_euler = (e.x, e.y, e.z)
            hostpose(t, dict(scream=t < 1.5 or 2.9 < t < 4.4, **{'raise': E(cl((t - .5) / .4)) * (1 - E(cl((t - 2.2) / .3))) + E(cl((t - 3.0) / .3)) * (1 - E(cl((t - 4.2) / .4))), 'lean': .18 * k * (1 - cl((t - 1.3) / .4))}), dt)
            f = E(cl((t - 1.0) / 1.6)); look((0, -.6 * f, 3.4 + 1.9 * f), 30, 8, 22 + 4 * f)
        elif K == 't23':
            # 0–1 мех падает на колено, котлы рвёт · 1–3 паук прыгает и садится сзади · 2.5 купол открыт · 3–4.6 пасть засасывает мех, старик прыгает под купол · 4.7 пасть смыкается · 5–6.9 лопасти, пушки, рёв, шаг вперёд
            off = 9.0 * (1 - E(cl((t - 5.2) / 1.6))); kd = E(cl(t / .6)); su = cl((t - 3.15) / 1.45); P = dict(KN); sc_ = {k: MP()[k] + (P[k] - MP()[k]) * kd for k in P}
            if t > 3.1: q = E(cl((t - 3.1) / .35)); fl_ = cl((t - 3.5) / .4); sc_.update(lean=sc_['lean'] + (.65 + .12 * S(t * 19)) * q, shL=-2.0 * q + .5 * S(t * 17) * fl_, shR=sc_['shR'] * (1 - q) - 2.1 * q + .5 * S(t * 15 + 1) * fl_, elL=-.4 * q, elR=-.5, thL=sc_['thL'] * (1 - .5 * fl_) + .3 * S(t * 16) * fl_, thR=sc_['thR'] * (1 - fl_) + .5 * S(t * 18 + 2) * fl_, knL=sc_['knL'] * (1 - .3 * fl_), abL=.3 * q, abR=.3 * q)
            if t < 4.62:
                mech(sc_, dt, cur, 18); O['PH2'].scale = (1.3,) * 3; O['PH2'].rotation_euler = (0, 0, 0); O['PH2'].location = (0, 0, 0); ground(); base = O['PH2'].location.copy()
                drag = E(cl((t - 3.15) / .7)); fly = E(cl((t - 3.65) / .95)); s_ = 1.3 * (1 - .90 * fly ** 1.5); mth = V((0, off - 4.2, 5.4)); O['PH2'].scale = (s_,) * 3; O['PH2'].rotation_euler = (-.15 * drag + 1.0 * fly, 0, .25 * S(t * 9) * drag * (1 - fly) + 1.4 * fly); tg = mth - V((0, 0, 4.6 * s_ * (1 - fly))); O['PH2'].location = base.lerp(V((0, 1.6, base.z)), drag).lerp(tg, fly) if drag > 0 else base
                if .1 < drag and fly < .4 and rn.random() < dt * 40: puff('spark', (rn.uniform(-2, 2), O['PH2'].location.y - 1, .1), 3, 5, .4, .10, g=8); puff('dust', (rn.uniform(-2, 2), O['PH2'].location.y, .2), 2, 2, .5, .4)
            if first('kneel', t > .45): shk[0] = .4; ringp('dust', 0, 0, 24, 8, .7)
            if t < 3.6 and rn.random() < dt * 22: up(); puff('steam', O['P2_chest'].matrix_world @ V((rn.choice((-.7, .7)), .9, rn.uniform(.6, 1.8))), 2, 3, .9, .5, upv=2); puff('spark', O['P2_chest'].matrix_world @ V((rn.uniform(-1, 1), -.9, 1)), 2, 6, .4, .09, g=9)
            if first('bl', t > .25) or first('bl2', t > .7): up(); p = O['P2_chest'].matrix_world @ V((.7 if t < .5 else -.7, 1, 1.2)); puff('fire', p, 10, 6, .4, .8); puff('smoke', p, 8, 4, 1.0, .9, upv=2); shk[0] = .35
            wing = [-1.0] * 3; op = .10; cs = .65; hs = .3
            if t > .95:
                if first('p3', True): show('PH3', True)
                u = cl((t - 1.0) / 2.0); a = V((0, 48, 16)); b = V((0, 9.0, 0)); p = a.lerp(b, u) + V((0, 0, 9 * S(PI * u))) if u < 1 else V((0, off, 0)); O['PH3'].location = p; ld = kick(t, 3.0, 1.0); op = .10 + 1.05 * E(cl((t - 2.75) / .35)) * (1 - cl((t - 4.6) / .10)); su_ = E(cl((t - 3.0) / .3)) * (1 - cl((t - 4.6) / .1)); ch = kick(t, 4.70, .9)
                cs = .65 + .55 * su_ + .05 * S(t * 24) * su_ + .9 * ch + .35 * E(cl((t - 5.0) / .5)) ; hs = .3 + 8 * su_ + 7 * E(cl((t - 5.0) / .6)) * (1 - .7 * cl((t - 6.6) / .8)); fl2 = E(cl((t - 5.05) / .5)) * (1 - E(cl((t - 6.5) / .6)))
                loc('P3_body', 0, (-1.5 * ld - .5 * su_ + .5 * kick(t, 4.70, 1.0) * S((t - 4.7) * 18) + .35 * fl2) / 1 + .06 * S(t * 1.1), 0); rot('P3_body', (-.40 * (1 - u) if u < 1 else .10 * su_ - .12 * fl2 + .10 * kick(t, 4.70, .6)), 0, .012 * S(t * 31) * su_)
                up()
                if u < 1:
                    for L in LEG['P3_']: f = O['PH3'].matrix_world @ (L['rest'] * .62); f.z += 2.6 * (1 - u * .9); ik(L, f); L['foot'] = None
                else: stand('P3_', 'PH3', 1 + .10 * kick(t, 3.0, .8), dt, 1.9, .36, 1.9)
                if first('land', u >= 1): shk[0] = .9; ringp('dust', 0, 9, 46, 16, 1.2); puff('dust', (0, 9, .4), 24, 9, 1.0, 1.0)
                if su_ > .3 and rn.random() < dt * 40: an = rn.uniform(-1, 1); r_ = rn.uniform(4, 11); q = prim('spark'); s0 = V((S(an) * r_, off - 4 - C(an) * r_, rn.uniform(.3, 6))); q.update(t=0, T=.45, p=s0, v=(V((0, off - 4, 5.6)) - s0) * 2.7, s=.13, g=0)
                for k in range(3): wing[k] = -1.0 + 1.28 * back(cl((t - 5.05 - k * .16) / .42)) - .42 * E(cl((t - 6.6) / .6)) if t > 5.05 + k * .16 else -1.0
                q = back(cl((t - 5.35) / .3)) if t > 5.35 else 0
                for s in 'LR': loc('P3_can' + s, 0, 0, -1.7 * (1 - q)); loc('P3_pod' + s, 0, -.9 * (1 - (back(cl((t - 5.6) / .25)) if t > 5.6 else 0)), 0)
                for n, t0 in (('can', 5.6), ('pod', 5.8)):
                    if first(n, t > t0): shk[0] = max(shk[0], .18); [puff('steam', O['P3_%s%s' % (n, s)].matrix_world.translation, 5, 3, .7, .5) for s in 'LR']
                dm = E(cl((t - 2.5) / .4)) * (1 - cl((t - 4.25) / .18)); loc('P3_dome', 0, 2.6 * dm, -.9 * dm); rot('P3_dome', -.55 * dm)
                if first('dm', t > 4.42): shk[0] = max(shk[0], .25); puff('steam', O['P3_dome'].matrix_world @ V((0, 0, .1)), 18, 4, .8, .5)
                p3head(t, 0, op, cs, hs, dt, wing)
                if first('chomp', t > 4.62): show('PH2', False); p = V((0, off - 4, 5.6)); puff('fire', p, 20, 9, .5, .9); puff('spark', p, 40, 14, .8, .15, g=8); puff('smoke', p, 10, 5, 1, .9); shk[0] = .7
                if fl2 > .4 and rn.random() < dt * 24: puff('steam', O['P3_body'].matrix_world @ V((rn.choice((-.62, .62)), 1.85, 3.2)), 1, 1.5, 1.1, .6, upv=4)
                if first('roar', t > 5.5): shk[0] = .5; ringp('dust', 0, off, 40, 14, .9)
            up()
            if t < 3.25: ride('P2_seat'); ej['a'] = H.location.copy()
            else: u = cl((t - 3.25) / .95); M = O['P3_seat'].matrix_world; H.location = ej['a'].lerp(M.translation, u) + V((0, 0, 3.4 * S(PI * u))); H.rotation_euler = (-2 * PI * E(u) if u < 1 else 0, 0, 0); ej['sit'] = u >= 1
            for o in kids(H): o.hide_render = t < 3.2 and ('H_leg' in o.name or 'H_shin' in o.name)
            hostpose(t, dict(daze=t < 2.2, scream=t > 2.2 and t < 4.4 or 5.4 < t < 7.0, **{'raise': E(cl((t - 3.0) / .25)) * (1 - E(cl((t - 4.1) / .3))) + E(cl((t - 5.4) / .3)) * (1 - E(cl((t - 6.9) / .4)))}), dt)
            f = E(cl((t - 1.3) / 1.4)); g = E(cl((t - 5.2) / 1.8)); look((0, 5.0 * f * (1 - g), 5.0 + 1.4 * f), 32 - 8 * f, 8, 27 + 14 * f)
        else:
            k = E(cl(t / 2.0)); low = 2.9 * k + .25 * kick(t, 2.0, .7); L_ = LEG['P3_']; loc('P3_body', 0, -low, 0); rot('P3_body', .12 * k + .02 * S(t * 23) * (1 - k), 0, .16 * k + .03 * S(t * 17) * (1 - k)); up()
            for i, L in enumerate(L_): q = E(cl((t - .15 - ((i * 3) % 8) * .18) / .35)); f = O['PH3'].matrix_world @ (L['rest'] * (1 + .30 * q)); f.z = .9 * S(PI * cl((t - .15 - ((i * 3) % 8) * .18) / .35)); ik(L, f); (first('lg%d' % i, q >= 1) and (puff('dust', f, 6, 3, .7, .6), shk.__setitem__(0, max(shk[0], .25))))
            w_ = [-.16 - .85 * E(cl((t - .3 - j * .4) / .5)) + .10 * kick(t, .8 + j * .4, .5) * S(t * 20) for j in range(3)]; p3head(t, 0, .1 + .6 * k + .1 * S(t * 12) * (1 - k), max(.3, (1 - .55 * k) * (1 + .12 * S(t * 26) * (1 - k))), 5 * (1 - k), dt, w_); rot('P3_halo', 0, 0, cur.get('hs', 0)); hl = E(cl((t - 1.5) / .4)); O['P3_halo'].rotation_euler = (O['P3_halo'].rotation_euler.to_matrix() @ rx(0)).to_euler(); rot('P3_halo', .5 * hl, 0, cur.get('hs', 0))
            for s, sg in (('L', 1), ('R', -1)): rot('P3_can' + s, .30 * E(cl((t - 1.0) / .5)), sg * -.12 * k); rot('P3_pod' + s, .25 * E(cl((t - 1.3) / .4)), 0, sg * .12 * k)
            if rn.random() < dt * 7: p = O['P3_body'].matrix_world @ V((rn.uniform(-3, 3), rn.uniform(-3, 2), rn.uniform(-1, 3))); puff('fire', p, 9, 6, .4, .9); puff('smoke', p, 6, 3, 1.3, .9, upv=2); puff('spark', p, 10, 10, .7, .13, g=9); shk[0] = max(shk[0], .3)
            if rn.random() < dt * 10: puff('smoke', O['P3_body'].matrix_world @ V((rn.uniform(-2, 2), 1.5, 2)), 2, 1.5, 1.6, .8, upv=3)
            if first('slam', t > 2.0): shk[0] = .8; ringp('dust', 0, 0, 40, 13, 1.0)
            u = t - 2.4
            if u > 0: O['P3_dome'].location = B['P3_dome'][0] + V((1.5 * u, 3.5 * u, 10 * u - 9 * u * u)); rot('P3_dome', -2.5 * u, 0, -1.5 * u); O['P3_dome'].hide_render = u > 1.5
            if first('dome', u > 0): p = O['P3_seat'].matrix_world.translation; puff('steam', p, 24, 7, .9, .7); puff('spark', p, 20, 10, .7, .12, g=9); shk[0] = max(shk[0], .4)
            if t < 2.8: ride('P3_seat'); ej['a'] = H.location.copy(); hostpose(t, dict(scream=t < 2.2, daze=t >= 2.2, **{'raise': E(cl(t / .4))}), dt)
            else:
                u = cl((t - 2.8) / 1.25); H.location = ej['a'].lerp(V((-2.4, -11.5, .64)), u) + V((0, 0, 5.0 * S(PI * u))); H.rotation_euler = (2.4 * PI * 2 * u * .5 * (1 - 0) if u < 1 else 0, 0, 0)
                if u < 1: H.rotation_euler = (2 * PI * u * 1.0, 0, .6 * u); hostpose(t, dict(stand=1, scream=1, **{'raise': .8 + .2 * S(t * 20)}), dt)
                else: sit = cl((t - 4.05) / .5); H.rotation_euler = (0, 0, .25); H.location.z = .64 - .10 * kick(t, 4.05, .5); hostpose(t, dict(stand=1, beg=E(sit), talk=1, lean=.30 - .12 * sit), dt)
                if u < 1 and rn.random() < dt * 30: puff('smoke', H.location, 1, .5, .6, .25)
                if first('thud', u >= 1): puff('dust', (-2.4, -11.5, .2), 18, 5, .8, .5); shk[0] = max(shk[0], .2)
            f = E(cl((t - 2.9) / 1.2)); look((-1.2 * f, -5.2 * f, 5.4 - 2.6 * f), 22 + 6 * f, 9, 39 - 19 * f)
        parts(dt)
        if t >= nxt - 1e-6: up(); sc.render.filepath = os.path.join(OUT, 'pt_%s_%02d.png' % (K, fi)); bpy.ops.render.render(write_still=True); fi += 1; nxt += 1 / FPS
        t += dt


def main():
    import subprocess, tempfile
    sys.path.insert(0, os.path.join(R, '..', 'dev')); from ugenv import BLENDER
    from PIL import Image, ImageDraw, ImageFont
    D = os.path.join(tempfile.gettempdir(), 'ug_mob'); F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 22)
    for k in sys.argv[1:] or list(LEN):
        p = subprocess.run([BLENDER, '-b', os.path.join(D, 'pep.blend'), '-P', os.path.abspath(__file__), '--', k, D], capture_output=True, text=True, encoding='utf-8', errors='replace'); er = [l for l in (p.stdout + p.stderr).splitlines() if 'Error' in l or 'line ' in l]; print(k, '\n'.join(er[:8]) or 'ok')
        if er: continue
        n = round(LEN[k] * FPS); fr = []
        for i in range(n): im = Image.open(os.path.join(D, 'pt_%s_%02d.png' % (k, i))).convert('RGB'); ImageDraw.Draw(im).text((im.width / 2, im.height - 20), NAME[k], font=F, fill=(240, 225, 190), anchor='mm'); fr.append(im)
        fr[0].save(os.path.join(D, 'pep_tr_%s.gif' % k), save_all=True, append_images=fr[1:], duration=round(1000 / FPS), loop=0); W, H_ = 400, 320; sh = Image.new('RGB', (5 * W, 4 * H_))
        for j in range(20): sh.paste(fr[round(j * (n - 1) / 19)].resize((W, H_)), (j % 5 * W, j // 5 * H_))
        sh.save(os.path.join(D, 'pep_tr_%s_sheet.png' % k)); print(k, os.path.getsize(os.path.join(D, 'pep_tr_%s.gif' % k)) // 1024, 'КБ')


if '--' in sys.argv: main_blender()
elif __name__ == '__main__': main()
