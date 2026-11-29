# Общая библиотека моделей биржи (L5): гранёные детали с фасками, палитра вместо текстур, AO в цвете вершин.
# Всё собирается по частям (узлам) с шарнирами: part('head', pivot) → детали → finish() → экспорт GLB и рендер.
# Координаты: Z вверх, перёд в -Y (в glTF станет +Z). Один материал pal на модель + светящиеся glow1/glow2.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

V = Vector
PAL = {}          # имя → (r,g,b, металл, шероховатость)
PARTS = {}        # имя → dict(bm, pivot, parent)
CUR = None
MATS = {}


def reset(pal):
    global CUR
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PAL.clear(); PARTS.clear(); MATS.clear(); CUR = None
    for k, v in pal.items(): PAL[k] = v


def part(name, pivot=(0, 0, 0), parent=None):
    global CUR
    if name not in PARTS:
        bm = bmesh.new()
        bm.faces.layers.int.new('c')
        PARTS[name] = dict(bm=bm, pivot=V(pivot), parent=parent)
    CUR = PARTS[name]
    return CUR


def _ids(): return list(PAL) + ['glow1', 'glow2', 'screen']


def _merge(src, col, smooth=False):
    """добавить временный bmesh в текущую часть (координаты — мировые)"""
    bm = CUR['bm']; L = bm.faces.layers.int['c']; ci = _ids().index(col)
    bmesh.ops.recalc_face_normals(src, faces=src.faces)
    vm = {v: bm.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try: nf = bm.faces.new([vm[v] for v in f.verts])
        except ValueError: continue
        nf[L] = ci; nf.smooth = smooth
    src.free()


def _bevel(bm, w, seg=1):
    if w <= 0: return
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(28)]
    bmesh.ops.bevel(bm, geom=es, offset=w, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)


def _xf(bm, loc, rot=(0, 0, 0), scale=None):
    from mathutils import Euler
    m = Matrix.Translation(V(loc)) @ Euler([math.radians(a) for a in rot], 'XYZ').to_matrix().to_4x4()
    if scale: m = m @ Matrix.Diagonal((*scale, 1))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)


def box(col, loc, size, rot=(0, 0, 0), bev=.03, taper=None):
    """taper=(sx,sy) — масштаб верхней грани"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        if taper and v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
        v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    _bevel(bm, min(bev, min(size) * .3)); _xf(bm, loc, rot); _merge(bm, col)


def cyl(col, a, b, r0, r1=None, n=10, bev=.0, smooth=False, cap=True):
    """цилиндр/конус от точки a к точке b"""
    a, b = V(a), V(b); d = b - a; L = d.length; r1 = r0 if r1 is None else r1
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=cap, segments=n, radius1=r0, radius2=max(r1, .0005), depth=L)
    _bevel(bm, bev)
    q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ q, verts=bm.verts); _merge(bm, col, smooth)


def ball(col, c, r, sub=1, scale=(1, 1, 1), rot=(0, 0, 0), smooth=False):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); _xf(bm, c, rot, scale); _merge(bm, col, smooth)


def torus(col, c, R, r, n=16, m=6, rot=(0, 0, 0)):
    bm = bmesh.new(); ring = []
    for i in range(n):
        a = i / n * math.tau
        ring.append([bm.verts.new(((R + r * math.cos(t)) * math.cos(a), (R + r * math.cos(t)) * math.sin(a), r * math.sin(t))) for t in [j / m * math.tau for j in range(m)]])
    for i in range(n):
        for j in range(m):
            bm.faces.new((ring[i][j], ring[(i + 1) % n][j], ring[(i + 1) % n][(j + 1) % m], ring[i][(j + 1) % m]))
    _xf(bm, c, rot); _merge(bm, col)


def prism(col, pts, depth, loc=(0, 0, 0), rot=(0, 0, 0), bev=.02):
    """выдавленный многоугольник: pts в плоскости XZ, толщина по Y"""
    bm = bmesh.new()
    f = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]; b = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    bm.faces.new(f); bm.faces.new(b[::-1]); n = len(pts)
    for i in range(n): bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n]))
    _bevel(bm, bev); _xf(bm, loc, rot); _merge(bm, col)


def loft(col, rings, n=10, cap=True, sq=0.0, smooth=False, flip=None):
    """rings: [(центр, rx, rz, (ось 'x'|'y'|'z'))] — гранёное тело по кольцам. sq 0..1 — квадратность сечения"""
    bm = bmesh.new(); R = []
    for r in rings:
        c, a, b = V(r[0]), r[1], r[2]; ax = r[3] if len(r) > 3 else 'y'; tilt = r[4] if len(r) > 4 else 0
        vs = []
        for i in range(n):
            t = (i + .5) / n * math.tau; x, y = math.cos(t), math.sin(t)
            k = 1 / max(abs(x), abs(y)); k = 1 + (k - 1) * sq; u, w = x * a * k, y * b * k
            p = V((u, 0, w)) if ax == 'y' else V((u, w, 0)) if ax == 'z' else V((0, u, w))
            if tilt:
                p = Matrix.Rotation(math.radians(tilt), 3, 'X') @ p
            vs.append(bm.verts.new(c + p))
        R.append(vs)
    for i in range(len(R) - 1):
        for j in range(n): bm.faces.new((R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]))
    if cap: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    _merge(bm, col, smooth)


def tube(col, pts, r, n=6, r1=None):
    """труба по ломаной"""
    pts = [V(p) for p in pts]; bm = bmesh.new(); R = []
    up = V((0, 0, 1))
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        s = d.cross(up)
        if s.length < .05: s = d.cross(V((1, 0, 0)))
        s.normalize(); u = s.cross(d); k = i / (len(pts) - 1); rr = r + ((r1 if r1 is not None else r) - r) * k
        R.append([bm.verts.new(p + s * math.cos(j / n * math.tau) * rr + u * math.sin(j / n * math.tau) * rr) for j in range(n)])
    for i in range(len(R) - 1):
        for j in range(n): bm.faces.new((R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); _merge(bm, col)


def quad(col, c, w, h, rot=(0, 0, 0)):
    """экран: плоскость w×h лицом в -Y, UV 0..1 (материал screen красит игра)"""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    bm.faces.new(vs); _xf(bm, c, rot)
    L = CUR['bm'].faces.layers.int['c']; nv = [CUR['bm'].verts.new(v.co) for v in bm.verts]
    f = CUR['bm'].faces.new(nv); f[L] = _ids().index(col); bm.free()


def sym(fn):
    """вызвать fn(s) для s=1 (левая, +X) и s=-1 (правая)"""
    for s in (1, -1): fn(s)


def bolts(col, pts, r=.04, d=(0, -1, 0), h=.04):
    for p in pts: cyl(col, V(p), V(p) + V(d) * h, r, r * .75, 6)


def _palimg(name, fn, nonc):
    n = len(PAL); im = bpy.data.images.new(name, 4 * n, 4, alpha=False)
    if nonc: im.colorspace_settings.name = 'Non-Color'
    px = []
    for y in range(4):
        for k, v in PAL.items():
            for x in range(4): px += [*fn(v), 1]
    im.pixels.foreach_set(px); im.pack(); return im


def _mats():
    m = bpy.data.materials.new('pal'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    c = nt.nodes.new('ShaderNodeTexImage'); c.image = _palimg('pal_c', lambda v: v[:3], False); c.interpolation = 'Closest'
    o = nt.nodes.new('ShaderNodeTexImage'); o.image = _palimg('pal_mr', lambda v: (0, v[4], v[3]), True); o.interpolation = 'Closest'
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic'])
    nt.links.new(c.outputs[0], b.inputs['Base Color'])
    MATS['pal'] = m
    # AO: цвет вершин умножается на палитру — экспортёр кладёт COLOR_0
    ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    src = [l.from_socket for l in nt.links if l.to_socket == b.inputs['Base Color']][0]
    nt.links.new(src, mx.inputs[6]); nt.links.new(ca.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    for g, col in (('glow1', (.1, 1, .4, 1)), ('glow2', (1, .2, .2, 1)), ('screen', (.05, .3, .2, 1))):
        k = bpy.data.materials.new(g); k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col
        k.diffuse_color = col; MATS[g] = k


def finish(out, rdir=None, views=(('34', 35, 12), ('front', 0, 6), ('side', 90, 6), ('back', 205, 14)), size=560, zoom=1.15, spread=0, aoD=.9):
    _mats(); ids = _ids(); n = len(PAL); objs = {}
    # AO по всей собранной модели: лучи из вершин по полусфере
    allv, allf = [], []
    for P in PARTS.values():
        o = len(allv); P['bm'].verts.index_update(); allv += [v.co.copy() for v in P['bm'].verts]
        allf += [[v.index + o for v in f.verts] for f in P['bm'].faces]
    bvh = BVHTree.FromPolygons(allv, allf); rnd = random.Random(5)
    dirs = []
    while len(dirs) < 20:
        d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    zmin = min(v.z for v in allv); zmax = max(v.z for v in allv)
    for name, P in PARTS.items():
        bm = P['bm']; L = bm.faces.layers.int['c']; bm.normal_update()
        me = bpy.data.meshes.new(name); uvl = bm.loops.layers.uv.new('UVMap'); cl = bm.loops.layers.float_color.new('Col')
        for f in bm.faces:
            ci = f[L]; nm = ids[ci]; nn = f.normal
            f.material_index = 0 if ci < n else 1 + ci - n
            for i, l in enumerate(f.loops):
                if ci < n: l[uvl].uv = ((ci + .5) / n, .5)
                else:
                    l[uvl].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i % 4]
                ao = 0
                if ci < n:
                    p = l.vert.co + nn * .012 + (f.calc_center_median() - l.vert.co) * .04
                    for d in dirs:
                        dd = d if d.dot(nn) > 0 else -d
                        h = bvh.ray_cast(p, dd, aoD)
                        if h[0] is not None: ao += 1 - h[3] / aoD
                    ao = ao / len(dirs)
                k = max(.16, 1 - ao * 1.05)
                g = .86 + .14 * (l.vert.co.z - zmin) / max(.01, zmax - zmin)
                k = k * g if ci < n else 1
                l[cl] = (k, k, k, 1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bmesh.ops.translate(bm, verts=bm.verts, vec=-P['pivot']); bm.to_mesh(me)
        for m in ('pal', 'glow1', 'glow2', 'screen'): me.materials.append(MATS[m])
        me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.location = P['pivot']; objs[name] = ob
    for name, P in PARTS.items():
        if P['parent']:
            ob = objs[name]; pa = objs[P['parent']]; ob.parent = pa; ob.matrix_parent_inverse.identity(); ob.location = P['pivot'] - PARTS[P['parent']]['pivot']
    bpy.context.view_layer.update()
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs.values())
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False)
    print('RESULT', os.path.basename(out), 'tris', tri, 'parts', {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in objs.items()})
    if not rdir: return
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    for g in ('glow1', 'glow2', 'screen'):
        bb = MATS[g].node_tree.nodes['Principled BSDF']; bb.inputs['Emission Color'].default_value = GLOW.get(g, (.1, 1, .4, 1)); bb.inputs['Emission Strength'].default_value = 1.6 if g != 'screen' else .5
        bb.inputs['Base Color'].default_value = (0, 0, 0, 1)
    sc.render.resolution_x = sc.render.resolution_y = size; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .34, .4, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.world = w
    for e, en, col in (((50, 0, 35), 3.2, (1, .95, .86)), ((65, 0, -120), 2.2, (.6, .75, 1)), ((20, 0, 160), 1.2, (1, .8, .7))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = col; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
    xs = [v.x for v in allv]; ys = [v.y for v in allv]; c = V(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (zmin + zmax) / 2)); R = max(max(xs) - min(xs), max(ys) - min(ys), zmax - zmin) * zoom
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = R; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    for nm, az, el in views:
        a, e = math.radians(az), math.radians(el); cam.location = c + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R * 2; cd.clip_end = R * 6
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(rdir, os.path.basename(out)[:-4] + '_' + nm + '.png'); bpy.ops.render.render(write_still=True)


GLOW = {}
