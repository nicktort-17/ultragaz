# Сборка танка «Денежный мешок» из трёх моделей Tripo (корпус, башня, ствол).
#   blender -b --factory-startup -P blender/tank_prep.py -- <hull.glb> <turret.glb> <cannon.glb> <out.glb> [--girl altushka.glb --render dir]
# Узлы для игры: TankHull ─ TankTurret (шарнир — центр погона, крутится по вертикали) ─ TankGun (шарнир — крепление ствола);
# пустышки: KegPoint (уязвимое место), TankMuzzle, TankMG (дуло пулемёта), TankLaser, TankSeat (ступни Альтушки в люке).
# Координаты Blender: Z вверх, нос в -Y → после экспорта glTF: Y вверх, нос +Z (как у танка в игре).
# Башня масштабируется так, чтобы при любом повороте не задевать кег на корме.
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
HULL, TUR, CAN, OUT = argv[:4]
def opt(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
GIRL, RDIR = opt('--girl'), opt('--render')
V2 = '--v2' in argv   # дизайн 2: башня садится прямо на погон корпуса, кег низкий — без опоры и сжатия кега
LEN = 5.4          # длина корпуса, м (как у прежнего танка)
GUN_LEN = 2.5      # длина ствола, м

bpy.ops.wm.read_factory_settings(use_empty=True)

def load(path, name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    o = [x for x in new if x.type == 'MESH'][0]
    for im in {n.image for m in o.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
        im.name = name + '_' + im.name[-24:]
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix()
    for x in new:
        if x is not o: bpy.data.objects.remove(x)
    o.name = o.data.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen = set(); kill = []; tot = len(bm.faces)     # мусорные крошки (< 0.2 % граней)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in list(bm.faces):
        if f in seen: continue
        comp = []; st = [f]; seen.add(f)
        while st:
            c = st.pop(); comp.append(c)
            for e in c.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        if len(comp) < max(8, tot * .002): kill += comp
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    return o

def verts(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)

def textures(o, color, other):
    for m in o.data.materials:
        base = None
        for l in m.node_tree.links:
            if l.to_socket.name == 'Base Color' and l.from_node.type == 'TEX_IMAGE': base = l.from_node.image
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                lim = color if n.image == base else other
                if n.image.size[0] > lim: n.image.scale(lim, lim)
                n.image.pack()

# --- корпус: на землю, по центру, длина LEN
hull = load(HULL, 'TankHull')
c = verts(hull); lo, hi = c.min(0), c.max(0); k = LEN / (hi[1] - lo[1])
hull.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
c = verts(hull); H = c[:, 2].max()
def top_at(x, y):
    ok, loc, *_ = hull.ray_cast(Vector((x, y, H + 1)), Vector((0, 0, -1)))
    return loc.z if ok else 0.0
bpy.context.view_layer.update()
deck = float(np.median([top_at(sx * .95, y) for sx in (-1, 1) for y in np.linspace(-1.6, 0.0, 17)]))
# кег: всё, что заметно выше палубы в корме
high = c[c[:, 2] > deck + (.1 if V2 else .55)]; keg_front = float(high[:, 1].min()); keg_c = (high.min(0) + high.max(0)) / 2
# погон: центральная площадка выше палубы перед кегом
m = (np.abs(c[:, 0]) < 1.0) & (c[:, 2] > deck + .06) & (c[:, 2] < deck + .45) & (c[:, 1] < keg_front - .08) & (c[:, 1] > -2.0)
ring = c[m]
ring_y = float((ring[:, 1].min() + ring[:, 1].max()) / 2) if len(ring) else -0.5
ring_top = float(np.percentile(ring[:, 2], 97)) if len(ring) else deck

if V2:                                  # погон — самая высокая площадка по центру перед кегом
    c = verts(hull)
    mid = c[(np.abs(c[:, 0]) < 1.4) & (c[:, 1] < .5) & (c[:, 1] > -2.2)]
    ring_top = float(np.percentile(mid[:, 2], 99.5)); ring = mid[mid[:, 2] > ring_top - .07]
    ring_y = float((ring[:, 1].min() + ring[:, 1].max()) / 2); ring_d = float(ring[:, 0].max() - ring[:, 0].min())
    back = ring_y + ring_d / 2
    keg = c[(np.abs(c[:, 0]) < .9) & (c[:, 1] > back + .03) & (c[:, 2] > ring_top - .45)]
    keg_front = float(keg[:, 1].min()); keg_c = (keg.min(0) + keg.max(0)) / 2; H = float(keg[:, 2].max())

# --- чтобы ствол при повороте назад проходил НАД кегом: блок кега чуть ниже (сжатие по высоте от палубы,
# без разрывов — на уровне палубы смещение нулевое), а башня — на невысокой опоре RAISE
KEG_K, RAISE = (1.0, 0.0) if V2 else (.8, .36)
c = verts(hull); sel = (c[:, 2] > deck + .02) & (c[:, 1] > keg_front - .08)
c[sel, 2] = deck + (c[sel, 2] - deck) * KEG_K
hull.data.vertices.foreach_set('co', c.ravel()); hull.data.update()
if not V2: H = float(c[:, 2].max()); keg_c = np.array([keg_c[0], keg_c[1], deck + (keg_c[2] - deck) * KEG_K])
bpy.context.view_layer.update()

# --- башня: основание в z=0, центр погона в начале координат
tur = load(TUR, 'TankTurret')
t = verts(tur); lo, hi = t.min(0), t.max(0)
base = t[t[:, 2] < lo[2] + .04 * (hi[2] - lo[2])]
bc = (base.min(0) + base.max(0)) / 2
tur.data.transform(Matrix.Translation((-bc[0], -bc[1], -lo[2])))
t = verts(tur); th = t[:, 2].max()
# вылет башни на высотах, где рядом кег (крышка люка выше — не мешает)
SHIFT_MAX, S_MAX, S_MIN = .35, 2.15, 1.75
best = None
for s in np.arange(S_MAX, S_MIN - 1e-6, -.05):
    z_lim = (H - ring_top - RAISE) / s
    low = t[t[:, 2] < z_lim - .02]
    R = float(np.sqrt(low[:, 0] ** 2 + low[:, 1] ** 2).max()) * s
    shift = max(0.0, R + .04 - (keg_front - ring_y))
    if shift <= SHIFT_MAX: best = (float(s), float(shift), R); break
if best is None: best = (S_MIN, SHIFT_MAX, R)
S, shift, R = best
if V2:
    S, shift = 2.5, 0.0; R = float(np.sqrt(t[:, 0] ** 2 + t[:, 1] ** 2).max()) * S; RAISE = float(opt('--lift', 0))
tur.data.transform(Matrix.Scale(S, 4))
pivot = Vector((0, ring_y - shift, ring_top - .02 + RAISE))
# опора башни: восьмигранник из тёмного металла (закрытый), стоит на погоне корпуса
def flat_mat(name, rgb, metal, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*rgb, 1); return m
def prism(bm, r1, r2, z0, z1):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r1, radius2=r2, depth=z1 - z0,
                                matrix=Matrix.Translation((0, 0, (z0 + z1) / 2)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
bm = bmesh.new()
prism(bm, 1.10, 1.02, -RAISE - .12, -RAISE + .14); prism(bm, .96, .90, -RAISE + .10, .10)
n0 = len(bm.faces); prism(bm, 1.0, .985, -RAISE + .17, -RAISE + .28)   # красная лента в тон пачкам
bm.faces.ensure_lookup_table()
for f in list(bm.faces)[n0:]: f.material_index = 1
me = bpy.data.meshes.new('TankPedestal'); bm.to_mesh(me); bm.free()
me.materials.append(flat_mat('TankMetal', (.055, .045, .050), .6, .45))
me.materials.append(flat_mat('TankBand', (.34, .008, .018), .1, .6))
ped = bpy.data.objects.new('TankPedestal', me); bpy.context.scene.collection.objects.link(ped)
if V2:                                   # вместо опоры — низкое тёмное кольцо под башней, только если она приподнята (--lift)
    bpy.data.objects.remove(ped); ped = None
    if RAISE > 0:
        bm = bmesh.new(); prism(bm, .90, .90, -RAISE - .06, .06); me = bpy.data.meshes.new('TankPedestal'); bm.to_mesh(me); bm.free()
        me.materials.append(flat_mat('TankMetalV2', (.018, .012, .014), .5, .5))
        ped = bpy.data.objects.new('TankPedestal', me); bpy.context.scene.collection.objects.link(ped)
t = verts(tur)
# крепление ствола: передняя площадка по центру
front = t[(np.abs(t[:, 0]) < .12 * S) & (t[:, 2] > .22 * S) & (t[:, 2] < .46 * S)]
mount_y = float(front[:, 1].min()); plate = front[front[:, 1] < mount_y + .03]
mount = Vector((0, mount_y + .06, float((plate[:, 2].min() + plate[:, 2].max()) / 2)))
# люк: обод — на высоте ~0.6 единиц модели, чуть позади центра; MG и прицел — крайние передние точки сверху
def tip(xmin, xmax, zmin):
    q = t[(t[:, 0] > xmin) & (t[:, 0] < xmax) & (t[:, 2] > zmin)]
    y = q[:, 1].min(); r = q[q[:, 1] < y + .05]; return Vector((float(r[:, 0].mean()), float(y), float(r[:, 2].mean())))
mg = tip(.18 * S, .6 * S, .52 * S); laser = tip(-.6 * S, -.12 * S, .56 * S)
rim_z = .60 * S; hatch = Vector((0, .10 * S, rim_z))

if V2:                                   # маска пушки по центру, гнездо на высоте 0.15 модели
    q = t[(np.abs(t[:, 0]) < .09 * S) & (t[:, 2] > .09 * S) & (t[:, 2] < .21 * S)]
    mount = Vector((0, float(q[:, 1].min()) + .08, .15 * S))
    mg = tip(.18 * S, .6 * S, .42 * S)
    q = t[(np.abs(t[:, 0]) < .06 * S) & (t[:, 2] > .23 * S) & (t[:, 2] < .31 * S)]
    laser = Vector((0, float(q[:, 1].min()), .27 * S))
    rim_z = .41 * S; hatch = Vector((0, 0, rim_z))

# --- ствол: вдоль -Y, начало координат у крепления
can = load(CAN, 'TankGun')
g = verts(can); lo, hi = g.min(0), g.max(0); ax = int(np.argmax(hi - lo)); assert ax in (0, 1)
def end_radius(side):
    a = g[:, ax]; sel = g[(a < lo[ax] + .08 * (hi[ax] - lo[ax])) if side < 0 else (a > hi[ax] - .08 * (hi[ax] - lo[ax]))]
    cen = (lo + hi) / 2; o2 = [i for i in range(3) if i != ax]
    return float(np.sqrt(((sel[:, o2] - cen[o2]) ** 2).sum(1)).max())
muzzle_dir = 1 if end_radius(1) > end_radius(-1) else -1        # дуло толще крепления
cen = (lo + hi) / 2
tr = Matrix.Translation((-cen[0], -cen[1], -cen[2]))
dirv = Vector((0, 0, 0)); dirv[ax] = muzzle_dir
rot = dirv.rotation_difference(Vector((0, -1, 0))).to_matrix().to_4x4()
k = GUN_LEN / (hi[ax] - lo[ax])
can.data.transform(Matrix.Translation((0, -GUN_LEN / 2, 0)) @ Matrix.Scale(k, 4) @ rot @ tr)

if '--flat-gun' in argv:                                       # процедурный ствол (tank_cannon.py) — гранёный
    for p in can.data.polygons: p.use_smooth = False
textures(hull, 4096, 2048); textures(tur, 2048, 1024); textures(can, 2048, 1024)
col = bpy.context.scene.collection
def empty(name, parent, loc):
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.parent = parent; e.location = loc; return e
if ped: ped.parent = hull; ped.location = pivot
tur.parent = hull; tur.location = pivot
can.parent = tur; can.location = mount
empty('KegPoint', hull, Vector((0, float(keg_c[1]), float(keg_c[2]))))
empty('TankMuzzle', can, Vector((0, -GUN_LEN - .05, 0)))
empty('TankMG', tur, mg); empty('TankLaser', tur, laser)
seat = empty('TankSeat', tur, hatch + Vector((0, 0, -1.5 if V2 else -1.22)))   # v2: по пояс в люке
bpy.context.view_layer.update()

# проверка: башня не заходит в кег ни при каком повороте
clear = (keg_front - pivot.y) - R
gun_bottom = pivot.z + mount.z - float(np.abs(verts(can)[:, 2]).max()); gun_clear = gun_bottom - H
if V2:   # честная проверка: пересечения ствола и башни с корпусом при полном обороте
    from mathutils.bvhtree import BVHTree
    def tree(o):
        M = o.matrix_world; return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    th_ = tree(hull); hits = {}; tur.rotation_mode = 'XYZ'
    for yaw in range(0, 360, 10):
        tur.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update()
        a, b = len(tree(can).overlap(th_)), len(tree(tur).overlap(th_))
        if a or b: hits[yaw] = [a, b]
    M = can.matrix_world; tur.rotation_euler = (0, 0, math.pi); bpy.context.view_layer.update()
    gap = []
    for v in can.data.vertices:
        w = can.matrix_world @ v.co
        ok, loc, *_ = hull.ray_cast(Vector((w.x, w.y, w.z + .001)), Vector((0, 0, -1)))
        if ok: gap.append(w.z - loc.z)
    tur.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    print('V2', json.dumps(dict(ring_top=round(ring_top, 3), ring_y=round(ring_y, 3), ring_d=round(ring_d, 3), keg_front=round(keg_front, 3), keg_top=round(H, 3),
                                gun_gap_back=round(min(gap), 3) if gap else None, overlaps_yaw_gun_turret=hits)))

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=90, export_apply=False)
info = dict(hull_size=[round(float(v), 2) for v in (c.max(0) - c.min(0))], deck=round(deck, 3), ring_y=round(ring_y, 3), ring_top=round(ring_top, 3),
            keg_front=round(keg_front, 3), turret_scale=round(S, 2), turret_shift=round(shift, 3), turret_reach=round(R, 3), keg_clearance=round(clear, 3), keg_top=round(H, 3), gun_over_keg=round(gun_clear, 3),
            mount=[round(v, 3) for v in mount], mg=[round(v, 3) for v in mg], hatch=[round(v, 3) for v in hatch],
            tris={o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (hull, tur, can)})
print('RESULT', json.dumps(info))

if RDIR:
    os.makedirs(RDIR, exist_ok=True)
    if GIRL:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GIRL)
        new = [o for o in bpy.data.objects if o not in before]
        for r in [o for o in new if o.parent is None]:
            r.parent = seat; r.location = (0, 0, 0); r.scale = (1.3, 1.3, 1.3)
        for o in new:
            if o.type == 'MESH' and o.name.startswith('Icosphere'): o.hide_render = True
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'  # плоские материалы опоры — по diffuse_color
    sc.render.resolution_x, sc.render.resolution_y = 960, 640
    w = bpy.data.worlds.new('bg'); w.color = (.42, .42, .42); sc.world = w
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); col.objects.link(cam); sc.camera = cam
    shots = [('1_34_front', (-.9, -1, .55), 0), ('2_side', (1, 0, .05), 0), ('3_front', (0, -1, .12), 0), ('4_34_back', (.9, 1, .6), 0),
             ('5_turret_90', (-.7, -1, .8), 90), ('6_turret_180', (1, -.15, .5), 180), ('7_top', (0.001, -.02, 1), 45), ('8_turret_270', (.8, .9, .7), -90)]
    for name, d, yaw in shots:
        tur.rotation_mode = 'XYZ'; tur.rotation_euler = (0, 0, math.radians(yaw))
        d = Vector(d).normalized(); cd.ortho_scale = 8.6
        tgt = Vector((0, -.5, 1.9)); cam.location = tgt + d * 20
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RDIR, name + '.png'); bpy.ops.render.render(write_still=True)
