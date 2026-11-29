# Часть tank_prep.py --v2 (исполняется в его пространстве имён): всё, что нужно анимациям танка в игре.
#  1) пулемёт отрезается от башни в свой узел TankMGun (оба среза закрыты крышками);
#  2) таблица: насколько ствол можно опустить при каждом повороте башни, не задев корпус;
#  3) контур гусениц, кег, место антенны, выхлопы, габариты — в extras узла TankHull (координаты glTF: Y вверх, нос +Z).
from mathutils.bvhtree import BVHTree
gl = lambda v: [round(float(v[0]), 3), round(float(v[2]), 3), round(float(-v[1]), 3)]     # Blender → glTF


# ---------- 1. пулемёт ----------
def split_mg():
    zc = .437 * S
    bm = bmesh.new(); bm.from_mesh(tur.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    near = [f for f in bm.faces if f.calc_center_median().x > .13 * S and abs(f.calc_center_median().z - zc) < .08 * S]
    geom = list({v for f in near for v in f.verts}) + list({e for f in near for e in f.edges}) + near
    cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1), dist=1e-5)['geom_cut']
    bmesh.ops.split_edges(bm, edges=[e for e in cut if isinstance(e, bmesh.types.BMEdge)])
    seed = max((f for f in bm.faces if f.calc_center_median().z > zc and f.calc_center_median().x > .13 * S),
               key=lambda f: f.calc_center_median().x)
    comp = {seed}; st = [seed]
    while st:
        c_ = st.pop()
        for e in c_.edges:
            for g in e.link_faces:
                if g not in comp: comp.add(g); st.append(g)
    pts = np.array([v.co[:] for f in comp for v in f.verts]); lo_, hi_ = pts.min(0), pts.max(0)
    assert lo_[2] > zc - 1e-3 and lo_[0] > .08 * S and len(comp) < len(bm.faces) * .25, ('пулемёт не отделился', lo_, hi_, len(comp))
    base = pts[pts[:, 2] < zc + .004 * S]
    piv = Vector((float((base[:, 0].min() + base[:, 0].max()) / 2), float((base[:, 1].min() + base[:, 1].max()) / 2), float(zc)))
    bm.faces.index_update(); ids = {f.index for f in comp}
    mgbm = bm.copy(); mgbm.faces.index_update()
    bmesh.ops.delete(mgbm, geom=[f for f in mgbm.faces if f.index not in ids], context='FACES')
    bmesh.ops.delete(bm, geom=list(comp), context='FACES')

    def cap(b):                                   # крышки на срезе: одна тёмная точка текстуры
        uvl = b.loops.layers.uv.active
        def open_edges():
            return [e for e in b.edges if len(e.link_faces) == 1 and all(abs(v.co.z - zc) < 2e-3 and v.co.x > .08 * S for v in e.verts)]
        ed = open_edges()
        if not ed: return 0
        bmesh.ops.remove_doubles(b, verts=list({v for e in ed for v in e.verts}), dist=2e-4)
        ed = open_edges()
        uv = ed[0].link_loops[0][uvl].uv.copy()
        new = bmesh.ops.holes_fill(b, edges=ed, sides=0)['faces']
        for f in new:
            f.smooth = False
            for l in f.loops: l[uvl].uv = uv
        return len(new)
    caps = (cap(bm), cap(mgbm))
    bm.to_mesh(tur.data); bm.free()
    mgbm.transform(Matrix.Translation(-piv))
    me = bpy.data.meshes.new('TankMGun'); mgbm.to_mesh(me); mgbm.free()
    for m in tur.data.materials: me.materials.append(m)
    o = bpy.data.objects.new('TankMGun', me); col.objects.link(o); o.parent = tur; o.location = piv
    e = bpy.data.objects['TankMG']; e.parent = o; e.location = mg - piv
    return o, caps, len(comp), lo_, hi_


mgo, caps, mgn, mlo, mhi = split_mg()

# ---------- 2. пределы ствола ----------
bpy.context.view_layer.update()


def tree(o, dz=0.0):
    M = o.matrix_world
    return BVHTree.FromPolygons([M @ v.co + Vector((0, 0, dz)) for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])


solid = [tree(hull)] + ([tree(ped)] if ped else [])
tur.rotation_mode = 'XYZ'; can.rotation_mode = 'XYZ'
DOWN = [.16, .14, .12, .10, .08, .06, .04, .02, 0, -.03, -.06, -.1]   # рад; минус — ствол приподнят
table = []; turhits = 0
for yaw in range(0, 360, 5):
    tur.rotation_euler = (0, 0, math.radians(yaw)); ok = None
    for d in DOWN:
        can.rotation_euler = (d, 0, 0); bpy.context.view_layer.update()
        t_ = tree(can, -.025)                       # запас 2.5 см
        if not any(t_.overlap(h) for h in solid): ok = d; break
    table.append(DOWN[-1] if ok is None else ok)
    can.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    turhits += len(tree(tur).overlap(solid[0]))
tur.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()

# ---------- 3. гусеницы, кег, антенна ----------
c = verts(hull)
bot = c[c[:, 2] < .09]; ax_ = np.abs(bot[:, 0])
tx0, tx1 = float(np.percentile(ax_, 1.5)), float(np.percentile(ax_, 99.5))
band = c[(np.abs(c[:, 0]) > tx0) & (np.abs(c[:, 0]) < tx1 + .02) & (c[:, 2] < .62)]
pts2 = sorted({(round(float(p[1]), 3), round(float(p[2]), 3)) for p in band})          # (y, z)


def half(seq):
    h = []
    for p in seq:
        while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
        h.append(p)
    return h


low = half(pts2)                                                    # нижняя выпуклая цепь: от носа (y−) к корме
simp = [low[0]]
for p in low[1:-1]:
    if math.dist(p, simp[-1]) > .07: simp.append(p)
simp.append(low[-1])
path = [[round(-y, 3), z] for y, z in simp]                         # (z_glTF, высота): от носа к корме
# кег — цилиндр вдоль оси танка за погоном
keg = c[(np.abs(c[:, 0]) < .8) & (c[:, 1] > ring_y + ring_d / 2 + .05) & (c[:, 2] > H - .35)]
kr = float((keg[:, 0].max() - keg[:, 0].min()) / 2)
face = c[(np.abs(c[:, 0]) < kr * .55) & (c[:, 2] > H - kr * 1.4) & (c[:, 2] < H - kr * .5)]
ky1 = float(face[:, 1].max()); ky0 = float(keg[:, 1].min())
# антенна: на крыше башни слева-сзади
tur_t = BVHTree.FromPolygons([v.co.copy() for v in tur.data.vertices], [list(p.vertices) for p in tur.data.polygons])
loc = tur_t.ray_cast(Vector((-.36 * S, .14 * S, 3.0)), Vector((0, 0, -1)))[0]
hl_, hw_ = float((c[:, 1].max() - c[:, 1].min()) / 2), float(np.abs(c[:, 0]).max())
info_rig = dict(
    track=dict(x0=round(tx0, 3), x1=round(tx1, 3), path=path),
    keg=dict(c=gl((0, (ky0 + ky1) / 2, H - kr)), r=round(kr, 3), back=round(-ky1, 3), len=round(ky1 - ky0, 3)),
    ant=gl(loc), pitch=table, gunH=round(float(pivot.z + mount.z), 3),
    exh=[gl((sx * hw_ * .5, hl_ - .12, float(deck) * .62)) for sx in (-1, 1)],
    dim=dict(hw=round(hw_, 3), hl=round(hl_, 3), top=round(float(deck), 3)))
hull['tank'] = json.dumps(info_rig)
print('RIG', json.dumps(dict(mg_faces=mgn, caps=caps, mg_box=[[round(float(v), 2) for v in mlo], [round(float(v), 2) for v in mhi]],
      min_down=min(table), table=table, turret_hull_pairs_sum=turhits, track=[round(tx0, 3), round(tx1, 3), len(path)], path=path,
      keg=info_rig['keg'], ant=info_rig['ant'], dim=info_rig['dim'], gunH=info_rig['gunH'])))
