# Вид уровня 2 без запуска игры: коробки из dev/parts/l2_map.json с текстурами + детали из l2kit.blend.
#   blender -b <ug_mob>/l2kit.blend -P blender/l2_view.py -- <папка вывода> [имена видов]
import bpy, bmesh, json, math, os, sys
from mathutils import Vector as V, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; WANT = A[1:]; S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts', 'l2_map.json'), encoding='utf8'))
G = lambda x, y, z: V((x, -z, y)); sc = bpy.context.scene; col = bpy.data.collections.new('LVL'); sc.collection.children.link(col); kit = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
for o in list(bpy.data.objects): o.hide_render = True
for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
T = {}
for n in ('cop', 'tnk', 'tile', 'stl', 'grt', 'brk', 'cei', 'pit', 'crt', 'stp'):
    m = bpy.data.materials.new('T_' + n); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(OUT, 'retro', ('pitc' if n == 'pit' else n) + '.png')); m.node_tree.links.new(t.outputs[0], next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); T[n] = m
for m in T.values(): b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .7; next(x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE').interpolation = 'Closest'
def mat(n, c, e=0): m = bpy.data.materials.new(n); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e; b.inputs['Roughness'].default_value = .15 if e else .6; return m
T['hz'] = mat('hz', (.75, .42, .05)); SYR = mat('syr', (.75, .25, .02), .9); FALL = mat('fall', (.9, .35, .04), .8)
import collections
by = collections.defaultdict(list)
for b in S['boxes'] + S['deco']:
    if b[6]: by[b[6]].append((b, len(b) > 7 and b[7] == 'c'))
for k, L in by.items():
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    for (x, y, z, w, h, d, *_), _c in L:
        P = [G(x + a * w / 2, y + b * h, z + c * d / 2) for a, b, c in ((-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1), (-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1))]; vs = [bm.verts.new(p) for p in P]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            fc = bm.faces.new([vs[i] for i in f]); fc.normal_update(); n = fc.normal
            for l in fc.loops: p = l.vert.co; l[uv].uv = ((p.x / 4, p.y / 4) if abs(n.z) > .5 else (p.x / 4, p.z / 4) if abs(n.y) > .5 else (p.y / 4, p.z / 4))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(k); bm.to_mesh(me); me.materials.append(T.get(k) or T['stl']); col.objects.link(bpy.data.objects.new('B_' + k, me))
def put(n, x, y, z, ry=0, s=1, dr=None):      # dr — куда смотрит вертикаль детали (кольца труб)
    if n not in kit: print('!! нет детали', n); return
    o = bpy.data.objects.new('p', kit[n].data); s = s if isinstance(s, list) else [s] * 3; o.matrix_world = Matrix.Translation(G(x, y, z)) @ (V((0, 0, 1)).rotation_difference(G(*dr)).to_matrix().to_4x4() if dr else Matrix.Rotation(ry, 4, 'Z')) @ Matrix.Diagonal((s[0], s[2], s[1], 1)); col.objects.link(o)
for p in S['props']: put(*p)
for p in S['pads']: put('pad', *p[:3])
for p in S['vents']: put('vent', *p[:3])
for p in S['hang']: put('hlamp', p[0], p[1], p[2])
for p in S['rafts']: put('raft', p[0], 2.4, p[1])
for p in S['secrets']: put('cap', p[0], p[1] + .9, p[2])
for p in S['props']:
    if p[0] == 'pump': a = p[4]; put('pumpw', p[1] + math.sin(a) * 1.4, p[2] + 1.75, p[3] + math.cos(a) * 1.4, a)
for x, y, z, ry in S['valves']: bpy.ops.mesh.primitive_torus_add(major_radius=.62, minor_radius=.09, location=G(x + math.sin(ry) * .8, y, z + math.cos(ry) * .8), rotation=(math.pi / 2, 0, ry)); o = bpy.context.object; o.data.materials.append(mat('v', (.8, .02, .04), .3))
t = S['tank']; n = 72; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
for i in range(n):
    a0, a1 = i / n * math.tau, (i + 1) / n * math.tau; am = (a0 + a1) / 2; segs = [(0, t['h'])]
    for c, y0, y1 in t['gaps']:
        if abs((am - c + math.pi) % math.tau - math.pi) < 3.1 / t['r']: segs = [(0, y0), (y1, t['h'])]
    for y0, y1 in segs:
        P = [(a0, y0), (a1, y0), (a1, y1), (a0, y1)]; f = bm.faces.new([bm.verts.new(G(t['x'] + math.sin(a) * t['r'], y, t['z'] + math.cos(a) * t['r'])) for a, y in P])
        for l, (a, y) in zip(f.loops, P): l[uv].uv = (a * t['r'] / 4, y / 4)
me = bpy.data.meshes.new('tank'); bm.to_mesh(me); me.materials.append(T['tnk']); col.objects.link(bpy.data.objects.new('tank', me))
for p, lv in zip(S['pools'], (1.2, 2.1, 2.3)): r = p['r']; me = bpy.data.meshes.new('pool'); me.from_pydata([G(r[0], lv, r[3]), G(r[1], lv, r[3]), G(r[1], lv, r[2]), G(r[0], lv, r[2])], [], [(0, 1, 2, 3)]); me.materials.append(SYR); col.objects.link(bpy.data.objects.new('pool', me))
for x, y, z, w, h in S['falls']: bpy.ops.mesh.primitive_cylinder_add(radius=w * .45, depth=h, location=G(x, y - h / 2, z)); bpy.context.object.data.materials.append(FALL)
for x, y, z, c, i, d in S['lights'] + [[x, H - 4, z, 0xffd09a, .5, 30] for x, H, z, *_ in S['hang']]: l = bpy.data.lights.new('l', 'POINT'); l.color = [((c >> s) & 255) / 255 for s in (16, 8, 0)]; l.energy = i * d * 60; l.shadow_soft_size = .6; l.use_shadow = False; o = bpy.data.objects.new('l', l); o.location = G(x, y, z); col.objects.link(o)
w = bpy.data.worlds.new('w'); bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .30, .22, 1); bg.inputs[1].default_value = .55; sc.world = w
li = bpy.data.lights.new('sun', 'SUN'); li.energy = .9; li.color = (1, .85, .68); li.use_shadow = False; lo = bpy.data.objects.new('sun', li); lo.rotation_euler = (.5, .3, 0); col.objects.link(lo)
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1120, 630
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(78); cd.clip_end = 400; cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
VW = dict(v0=((0, 10.6, 40), (0, 10, 20)), v1=((0, 10.8, 29.6), (0, 4, -6)), v2=((14.5, 5, 22), (-6, 4, -6)), v3=((-18.6, 9.7, -12.4), (6, 2, 14)), v4=((0, 4.9, -29), (0, 8, -60)), v5=((-12, 9.5, -59), (6, 5, -40)), v6=((4.6, 15.8, -63.5), (-6, 4, -40)), v7=((0, 15.6, -78), (0, 12, -90)), v8=((0, 1.7, -101), (0, 7, -140)), v9=((22.4, 9.7, -144), (-6, 2, -112)), v10=((-20, 4.6, -105), (4, 4, -140)), v11=((0, 4.6, -163), (0, 5, -200)), v12=((27, 8.6, -165), (-10, 3, -205)), v13=((-12, 4.6, -219), (10, 6, -180)))
for n, (a, b) in VW.items():
    if WANT and n not in WANT: continue
    cam.location = G(*a); cam.rotation_euler = (G(*b) - G(*a)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(OUT, 'l2_%s.jpg' % n); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; bpy.ops.render.render(write_still=True)
print('RESULT', len(S['props']))
