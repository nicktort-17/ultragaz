# Превью анимаций второй пачки врагов. Таблица поз — dev/parts/mob_anims.json (её же читает игра), здесь тот же расчёт и GIF.
#   python blender/mob_anim.py [can jelly keto banan bambun]  → %TEMP%/ug_mob/<имя>_anim.gif (сцены в клетках)
# Внутри Blender: blender -b <имя>.blend -P blender/mob_anim.py -- <имя> <папка>
import sys, os, json, math
R = os.path.dirname(os.path.abspath(__file__)); TAB = json.load(open(os.path.join(R, '..', 'dev', 'parts', 'mob_anims.json'), encoding='utf8'))
FPS, N, TILE, SHT = 12, 18, 330, 230
# сцены: (подпись, [(код, сек)…], скорость шага 0..1, частота шага рад/с, дополнения)
SC = dict(
    keto=[('бег', [(0, 9)], 1, 13), ('удар ногой', [(1, .35), (5, .30), (0, .85)], .0, 4), ('присед и прыжок', [(2, .34), (3, .78), (6, .38)], 0, 4, 'jump'), ('рывок-пинок (синий)', [(2, .40), (4, .36), (6, .34), (0, .4)], 0, 4)],
    banan=[('пританцовывает', [(0, 9)], 1, 8.5), ('волчок', [(0, .25), (1, .75), (0, .5)], .6, 8.5, 'spin'), ('бросок банана', [(0, .25), (2, .40), (3, .30), (0, .55)], .4, 8.5), ('роняет кожуру', [(0, .3), (4, .40), (0, .8)], .8, 8.5), ('поклон при появлении', [(6, 1.5)], 0, 4)],
    bambun=[('бег, весло волоком', [(0, 9)], 1, 10.5), ('удар по кругу', [(1, .55), (7, .42), (0, .53)], .3, 8), ('удар сверху', [(2, .72), (8, .42), (0, .36)], .3, 8), ('плевок пивом', [(3, .78), (0, .72)], .3, 8), ('прыжок', [(4, 1.05), (9, .45)], 0, 8, 'jump'), ('оглушён: шланг выпал', [(5, 9)], 0, 4)],
    jelly=[('парит', [(0, 9)], 0, 4), ('почка и выстрел', [(0, .2), (4, .55), (5, .25), (0, .5)], 0, 4), ('дрожь перед нырком', [(0, .3), (1, .40), (2, .50), (3, .30)], 0, 4, 'dive'), ('всплытие', [(3, .7), (0, .8)], 0, 4)],
    can=[('катится', [(0, 9)], 1, 4, 'roll'), ('встаёт и трясётся', [(0, .3), (1, .80), (1, .4)], 1, 4, 'roll'), ('синяя: шипит и летит', [(0, .2), (2, .5), (3, .8)], 1, 4, 'jet')])


def wave(k, a): return dict(s=math.sin(a), c=math.cos(a), a=abs(math.sin(a)), p=max(0, math.sin(a)), n=max(0, -math.cos(a)))[k]


def target(name, code, st, t, wk, amp):
    """цели каналов для кода позы: st — время в состоянии, t — время, wk — фаза шага, amp — скорость 0..1"""
    S = TAB[name].get(str(code)); out = {}
    if not S: return out, 12

    def put(ch, v):
        if '*' not in ch: out[ch] = v(0); return
        n, ax = ch.rsplit('.', 1); out[n.replace('*', 'L') + '.' + ax] = v(0); q = v(math.pi); out[n.replace('*', 'R') + '.' + ax] = -q if ax in 'yzX' else q
    for ch, d in S.get('c', {}).items():
        def v(ph, d=d):
            b = d[0]; r = b[0] + b[1] * amp if isinstance(b, list) else b
            for w in d[1:]:
                f = w[2] if len(w) > 2 else 0; m = w[3] if len(w) > 3 else 1; r += w[1] * wave(w[0], (wk if S.get('w') else t) * m + math.radians(f) + ph * m) * (amp if S.get('w') else 1)
            return r
        put(ch, v)
    K = S.get('key')
    if K:
        i = 0
        while i < len(K) - 1 and st > K[i + 1][0]: i += 1
        a, b = K[i], K[min(i + 1, len(K) - 1)]; f = 0 if a is b else max(0, min(1, (st - a[0]) / (b[0] - a[0]))); f = f * f * (3 - 2 * f)
        for ch in set(a[1]) | set(b[1]):
            x, y = a[1].get(ch, 0), b[1].get(ch, 0); z = x + (y - x) * f; put(ch, lambda ph, z=z: z)
    return out, S.get('k', 12)


def scene(sz):
    import bpy
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = sz; sc.view_settings.view_transform = 'Standard'
    try: sc.eevee.taa_render_samples = 8
    except AttributeError: pass
    w = bpy.data.worlds.new('w'); bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.10, .10, .13, 1); bg.inputs[1].default_value = 1; sc.world = w
    for e, en, c in (((50, 0, 30), 3.2, (1, .95, .88)), ((70, 0, -120), 2.0, (.55, .7, 1)), ((25, 0, 170), 1.0, (1, .8, .7))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; return sc, cam


def look(cam, t, az, el, d):
    from mathutils import Vector as V
    a, e = math.radians(az), math.radians(el); cam.location = t + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()


def shots_blender(OUT):
    """снаряды: кадры полёта (вид спереди-сбоку)"""
    import bpy
    from mathutils import Vector as V, Matrix
    sys.path.insert(0, R); import mob_lib; mob_lib.EMI = .30; mob_lib.preview(); sc, cam = scene(SHT); cam.data.type = 'ORTHO'; O = [o for o in bpy.data.objects if o.name.startswith('s_')]
    for o in O: o.hide_render = True
    for n, D in TAB['shots'].items():
        if n == '_': continue
        o = bpy.data.objects['s_' + n]; o.hide_render = False; o.location = (0, 0, 0); cam.data.ortho_scale = max(.95, max(o.dimensions) * 1.45); sp = D.get('spin', (0, 0, 0)); wb = D.get('wob', (0, 1)); look(cam, V((0, .12 if n not in ('brick', 'seal') else 0, 0)), 40, 14, 6)
        for f in range(N):
            t = f / N * (360 / max(1, max(abs(x) for x in sp)) if any(sp) else math.tau / wb[1] * 2); s = math.sin(t * wb[1]) * wb[0]
            o.rotation_euler = (Matrix.Rotation(math.radians(sp[0] * t), 3, 'X') @ Matrix.Rotation(math.radians(sp[1] * t), 3, 'Z') @ Matrix.Rotation(-math.radians(sp[2] * t), 3, 'Y')).to_euler(); o.scale = (1 + s, 1 - s, 1 + s * .6)
            sc.render.filepath = os.path.join(OUT, 'sh_%s_%02d.png' % (n, f)); bpy.ops.render.render(write_still=True)
        o.hide_render = True


def main_blender():
    if sys.argv[sys.argv.index('--') + 1] == 'shots': return shots_blender(sys.argv[sys.argv.index('--') + 2])
    import bpy
    from mathutils import Vector as V, Matrix
    sys.path.insert(0, R); name, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; O = bpy.data.objects; sc = bpy.context.scene; B = {}
    for o in list(O): B[o.name] = (o.location.copy(), o.rotation_euler.to_matrix())
    root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
    for n in B:
        if O[n].parent is None: O[n].parent = root
    import mob_lib; mob_lib.EMI = .34 if name == 'jelly' else 0; mob_lib.preview()
    for g, c in (('glow1', dict(can=(1, .40, .03, 1), jelly=(1, .05, .06, 1), keto=(1, .62, .02, 1), banan=(1, .02, .30, 1), bambun=(1, .55, .03, 1))[name]), ('glow2', dict(can=(1, .16, .01, 1), keto=(.55, 1, .18, 1)).get(name, (1, .7, .1, 1)))):
        m = bpy.data.materials.get(g)
        if m: b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = 1.4; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    rx, ry, rz = (lambda a: Matrix.Rotation(math.radians(a), 3, 'X')), (lambda a: Matrix.Rotation(math.radians(a), 3, 'Z')), (lambda a: Matrix.Rotation(math.radians(a), 3, 'Y').transposed())      # оси игры → Blender
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = TILE; sc.view_settings.view_transform = 'Standard'
    try: sc.eevee.taa_render_samples = 8
    except AttributeError: pass
    w = bpy.data.worlds.new('w'); bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.10, .10, .13, 1); bg.inputs[1].default_value = 1; sc.world = w
    for e, en, c in (((50, 0, 30), 3.2, (1, .95, .88)), ((70, 0, -120), 2.0, (.55, .7, 1)), ((25, 0, 170), 1.0, (1, .8, .7))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
    Rr, cz = dict(can=(2.9, .75), jelly=(4.6, -.3), keto=(6.2, 2.2), banan=(5.0, 1.75), bambun=(7.0, 2.2))[name]
    if name != 'jelly':
        bpy.ops.mesh.primitive_plane_add(size=60); f = bpy.context.object; f.name = 'floor'; k = bpy.data.materials.new('f'); b = next(x for x in k.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.055, .055, .07, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; f.data.materials.append(k)
    cd = bpy.data.cameras.new('c'); cd.lens = 70; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; t0 = V((0, 0, cz)); a = math.radians(42); e = math.radians(8); cam.location = t0 + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * Rr * 2; cam.rotation_euler = (t0 - cam.location).to_track_quat('-Z', 'Y').to_euler()
    AZ = (20, 78, 140, 196, 254, 318); PZ = (-52, 52, 180)
    for si, (cap, seq, amp, wf, *ex) in enumerate(SC[name]):
        ex = ex[0] if ex else ''; cur = {}; roll = 0.0; spin = 0.0; lay = 0.0; tot = sum(d for _, d in seq); t = wk = 0.0; fi = 0; step = 1 / 60; nxt = 0.0; warm = .0 if len(seq) > 1 else .6
        T = -warm
        while fi < N:
            q = max(0, T) % tot; i = 0
            while q >= seq[i][1] and i < len(seq) - 1: q -= seq[i][1]; i += 1
            code = seq[i][0]
            if ex == 'roll' and i == 2: q += seq[1][1] * 0 + .8
            tg, k = target(name, code, q, t, wk, amp); kk = min(1, step * k)
            for ch in set(cur) | set(tg):
                ax = ch.rsplit('.', 1)[1]; d = 1 if ax in ('S', 'sx', 'sy', 'sz') else 0; cur[ch] = cur.get(ch, d) + (tg.get(ch, d) - cur.get(ch, d)) * kk
            if name == 'can':
                lay += ((90 if code == 0 else 0) - lay) * min(1, step * 14)
                if code == 0: roll += step * 620
                else: roll += (round(roll / 360) * 360 - roll) * min(1, step * 14)
            if ex == 'spin': spin = spin + step * 1600 if code == 1 else spin + (round(spin / 360) * 360 - spin) * min(1, step * 12)
            if T >= nxt - 1e-6 and T >= 0:
                g = lambda ch, d=0: cur.get(ch, d)
                for n, (loc, rot) in B.items():
                    o = O[n]; G = lambda ax, d=0, n=n: g(n + '.' + ax, d); o.location = loc + V((G('X'), -G('Z'), G('Y'))); M = rot @ (rx(G('x')) @ ry(G('y')) @ rz(G('z'))); s = G('S', 1); o.scale = (s * G('sx', 1), s * G('sz', G('sx', 1)), s * G('sy', 1))
                    if n[0] == 't' and n[1:2].isdigit() and name == 'jelly':
                        j, L = int(n[1]), {'': 0, 'b': 1, 'c': 2}[n[2:]]; az = math.radians(AZ[j]); A = (g('T.splay') if L == 0 else g('T.curl')) + g('T.wave') * math.sin(t * 3.2 - L * .9 + j * 1.3) * (.6 + .25 * L); M = Matrix.Rotation(math.radians(A), 3, V((math.cos(az), math.sin(az), 0)))
                    if name == 'can' and n.startswith('petal'): az = math.radians(PZ[int(n[5])]); M = Matrix.Rotation(math.radians(g('petal.o')), 3, V((math.cos(az), math.sin(az), 0)))
                    if name == 'can' and n == 'spin': M = rx(roll + G('x')) @ rz(lay + G('z')) @ ry(G('y')); o.location.z += -.06 * lay / 90
                    o.rotation_euler = M.to_euler()
                y = 0.0
                if ex == 'jump' and code in (3, 4): d = seq[i][1]; y = 1.7 * 4 * (q / d) * (1 - q / d) if name == 'keto' else 1.4 * 4 * (q / d) * (1 - q / d)
                if ex == 'dive': y = {2: -1.1 * min(1, q / .35)}.get(code, -1.1 * max(0, 1 - q / .3) if code == 3 else 0)
                root.location = (g('root.X'), -g('root.Z'), g('root.Y') + y); root.scale = (g('root.sx', 1), g('root.sx', 1), g('root.sy', 1)); root.rotation_euler = (rx(g('root.x')) @ ry(g('root.y') + (spin if ex == 'spin' else 0)) @ rz(g('root.z'))).to_euler()
                sc.render.filepath = os.path.join(OUT, '%s_a%d_%02d.png' % (name, si, fi)); bpy.ops.render.render(write_still=True); fi += 1; nxt += 1 / FPS
            T += step; t += step; wk += step * wf


def main():
    import subprocess, tempfile, glob
    sys.path.insert(0, os.path.join(R, '..', 'dev')); from ugenv import BLENDER
    from PIL import Image, ImageDraw, ImageFont
    D = os.path.join(tempfile.gettempdir(), 'ug_mob'); F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 19)
    for n in sys.argv[1:] or list(SC) + ['shots']:
        for f in glob.glob(os.path.join(D, n + '_a*_*.png')): os.remove(f)
        p = subprocess.run([BLENDER, '-b', os.path.join(D, n + '.blend'), '-P', os.path.abspath(__file__), '--', n, D], capture_output=True, text=True, encoding='utf-8', errors='replace'); er = [l for l in (p.stdout + p.stderr).splitlines() if 'Error' in l or 'Traceback' in l or 'line ' in l]
        if er: print(n, '\n'.join(er[:8]))
        if n == 'shots':
            L = [k for k in TAB['shots'] if k != '_']; fr = []
            for i in range(N):
                im = Image.new('RGB', (6 * SHT, 3 * (SHT + 26)), (20, 20, 26)); d = ImageDraw.Draw(im)
                for j, k in enumerate(L): x, y = j % 6 * SHT, j // 6 * (SHT + 26); im.paste(Image.open(os.path.join(D, 'sh_%s_%02d.png' % (k, i))).convert('RGB'), (x, y)); d.text((x + SHT / 2, y + SHT + 12), TAB['shots'][k]['mob'], font=F, fill=(240, 225, 190), anchor='mm')
                fr.append(im)
            fr[0].save(os.path.join(D, 'shots_sheet_view.png')); fr[0].save(os.path.join(D, 'shots_anim.gif'), save_all=True, append_images=fr[1:], duration=round(1000 / FPS), loop=0); print('shots gif', os.path.getsize(os.path.join(D, 'shots_anim.gif')) // 1024, 'КБ'); continue
        k = len(SC[n]); cols = min(3, k) if k != 4 else 2; rows = (k + cols - 1) // cols; fr = []
        for i in range(N):
            im = Image.new('RGB', (cols * TILE, rows * (TILE + 28)), (20, 20, 26)); d = ImageDraw.Draw(im)
            for s in range(k): x, y = s % cols * TILE, s // cols * (TILE + 28); im.paste(Image.open(os.path.join(D, '%s_a%d_%02d.png' % (n, s, i))).convert('RGB'), (x, y)); d.text((x + TILE / 2, y + TILE + 13), SC[n][s][0], font=F, fill=(240, 225, 190), anchor='mm')
            fr.append(im)
        fr[0].save(os.path.join(D, n + '_anim.gif'), save_all=True, append_images=fr[1:], duration=round(1000 / FPS), loop=0); sh = Image.new('RGB', (6 * 220, k * 220), (0, 0, 0))
        for s in range(k):
            for j in range(6): sh.paste(Image.open(os.path.join(D, '%s_a%d_%02d.png' % (n, s, j * 3))).convert('RGB').resize((220, 220)), (j * 220, s * 220))
        sh.save(os.path.join(D, n + '_anim_sheet.png')); print(n, 'gif', os.path.getsize(os.path.join(D, n + '_anim.gif')) // 1024, 'КБ')


if '--' in sys.argv and 'bpy' in sys.modules or any('blender' in a.lower() and a.lower().endswith('.exe') for a in sys.argv[:1]): main_blender()
elif __name__ == '__main__': main()
