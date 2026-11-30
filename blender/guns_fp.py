# Вид от первого лица без запуска игры: те же GUN_CFG, gripInfo, buildGripHand и камера рук (68°, 16:9).
#   blender -b --factory-startup -P blender/guns_fp.py -- <папка с gun_*.glb>
import bpy, math, sys, os
from mathutils import Matrix, Vector as V, Quaternion as Q
D = sys.argv[sys.argv.index('--') + 1]
CFG = dict(shipuchka=(.37, (.24, -.225, -.58), (.03, .3, 0)), shaker=(.6, (.24, -.215, -.62), (.03, .06, 0)), mentos=(.6, (.26, -.25, -.64), (.03, .065, 0)), gazyava=(.52, (.235, -.215, -.66), (.03, .06, 0)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'), encoding='utf8').read()
import re
for n in CFG:
    m = re.search(r"\{f:'(?:gun_)?%s',len:([\d.]+),hold:\[([^\]]+)\],rot:\[([^\]]+)\]" % n, src)
    if m: CFG[n] = (float(m[1]), tuple(map(float, m[2].split(','))), tuple(map(float, m[3].split(','))))
import shutil; SH = os.path.join(D, 'shipuchka.gltf'); shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models', 'shipuchka.json'), SH)
rx = lambda a: Matrix.Rotation(a, 4, 'X'); ry = lambda a: Matrix.Rotation(a, 4, 'Y'); rz = lambda a: Matrix.Rotation(a, 4, 'Z'); T = Matrix.Translation
for name, (ln, hold, rot) in CFG.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SH if name == 'shipuchka' else os.path.join(D, 'gun_%s.glb' % name)); bpy.context.view_layer.update(); sc = bpy.context.scene
    objs = [o for o in bpy.data.objects if o.type == 'MESH']; W0 = {o: o.matrix_world.copy() for o in objs}; F = ry(math.pi) @ rx(-math.pi / 2)
    pts = [F @ W0[o] @ v.co for o in objs for v in o.data.vertices]; mn = V([min(p[i] for p in pts) for i in range(3)]); mx = V([max(p[i] for p in pts) for i in range(3)]); k = ln / (mx.z - mn.z); H = Matrix.Scale(k, 4) @ T(-(mn + mx) / 2)
    vs = lambda pre: [H @ F @ W0[o] @ v.co for o in objs if o.name.startswith(pre) for v in o.data.vertices]
    g = vs('Рукоять'); y0, y1 = min(p.y for p in g), max(p.y for p in g); hh = y1 - y0; av = lambda L: sum(L, V()) / len(L); top = av([p for p in g if p.y > y1 - hh * .18]); bot = av([p for p in g if p.y < y0 + hh * .18]); ax = (top - bot).normalized(); tilt = math.atan2(ax.z, ax.y)
    loc = lambda p: rx(-tilt).to_3x3() @ (p - top); L = [loc(p) for p in g]; RX = max(abs(p.x) for p in L); zf = max(-p.z for p in L); zb = max(p.z for p in L); h = -min(p.y for p in L); gd = [loc(p) for p in vs('Спусковая скоба')]; gy = max(-h * .3, min(-.008, (min(p.y for p in gd) + max(p.y for p in gd)) / 2)); gz = min(-zf * .5, (min(p.z for p in gd) + max(p.z for p in gd)) / 2); gb = min(p.y for p in gd)
    ROOT = rx(math.pi / 2) @ T(V(hold)) @ rx(rot[0]) @ ry(rot[1]) @ rz(rot[2])
    for o in objs: o.parent = None; o.matrix_world = ROOT @ T(-top) @ H @ F @ W0[o]
    print('GRIP', name, 'k', round(k, 4), 'rx', round(RX, 3), 'zf', round(zf, 3), 'zb', round(zb, 3), 'h', round(h, 3), 'tilt', round(tilt, 2), 'gy', round(gy, 3), 'gz', round(gz, 3))
    # рука
    def mat(c, me=.3):
        m = bpy.data.materials.new('h'); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .4; b.inputs['Metallic'].default_value = me; return m
    armor, dark, cream, red = mat((.06, .14, .5)), mat((.01, .012, .02)), mat((.8, .75, .65)), mat((.6, .01, .02)); HF = ROOT @ rx(tilt)
    def box(M, w, hh_, d, mt):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.matrix_world = HF @ M @ Matrix.Diagonal((w, hh_, d, 1)); o.data.materials.append(mt)
    t = .0165; X_, Fz, B = max(.012, RX), max(.012, zf), max(.008, zb); yI = gy; yS = min(gb - t * .55, yI - t * 1.15); st = t * 1.1; room = h - t * .45 + yS; st = max(t * .75, room / 2) if room < st * 2 else st; ys = [yI, yS, yS - st, yS - 2 * st]; zK = -Fz * .18
    for f, y in enumerate(ys):
        if f == 0: r = max(.018, -gz + zK); Ls, As = [r * .8, .019, .015], [.08, 1.05, .75]
        else: q = .9 if f == 3 else 1; Ls, As = [(Fz + t * .5 + zK) * 1.02, (2 * X_ + t * .7) * q, min(.024, Fz * .6 + .006) * q], [.08, 1.42, 1.32]
        M = T(V((X_ + t * .5, y, zK + (-.003 if f == 0 else 0)))) @ ry(As[0])
        for j in range(3):
            if j: M = M @ T(V((0, 0, -Ls[j - 1]))) @ ry(As[j])
            box(M @ T(V((0, 0, -Ls[j] / 2))), t, t * .95, Ls[j], dark if j == 1 else armor)
    M = T(V((X_ * .35, -.004, B + t * .55))) @ ry(math.pi / 2); L1 = X_ * 1.25 + t * .5; box(M @ T(V((0, 0, -L1 / 2))), t * 1.05, t, L1, armor); M = M @ T(V((0, .002, -L1))) @ ry(-1.38); L2 = min(.04, B + Fz * .45); box(M @ T(V((0, 0, -L2 / 2))), t, t * .95, L2, dark)
    yb = ys[3] - t * .75; p0, p1 = zK - t * .35, B + t * 1.2; ph, pd, pz, py = .004 - yb, p1 - p0, (p0 + p1) / 2, (.004 + yb) / 2; box(T(V((X_ + t, py, pz))), t * 1.05, ph, pd, dark); box(T(V((X_ + t * 1.65, py, pz))), t * .5, ph * .9, pd * .9, armor)
    d = rx(-tilt).to_3x3() @ V((.36, -.34, .87)).normalized(); wr = V((X_ + t * .95, yb + t * .6, p1 - t * .3)); M = T(wr) @ V((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(); box(M @ T(V((0, 0, .31))), .075, .07, .62, armor)
    for o in objs:
        for m in o.data.materials:
            if m and any(q in m.name.lower() for q in ('стекло', 'пэт', 'кола живая')) and 'красный' not in m.name.lower(): b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value = 0; b.inputs['Alpha'].default_value = .5 if 'тёмное' in m.name.lower() else .8 if 'кола' in m.name.lower() else .22
            b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if b and m.name.startswith('glowv'):
                for l in b.inputs['Base Color'].links[:1]: m.node_tree.links.new(l.from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .5
    cd = bpy.data.cameras.new('c'); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(68); cd.clip_start = .01; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); cam.matrix_world = rx(math.pi / 2); sc.camera = cam
    w = bpy.data.worlds.new('w'); bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .20, .24, 1); bg.inputs[1].default_value = 1; sc.world = w
    for e, en in (((40, 0, 40), 3.2), ((60, 0, -60), 2)): l = bpy.data.lights.new('s', 'SUN'); l.energy = en; o = bpy.data.objects.new('s', l); o.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.join(D, 'fp_%s.png' % name); bpy.ops.render.render(write_still=True)
