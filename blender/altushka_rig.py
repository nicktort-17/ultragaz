# Риг Альтушки (Tripo GLB, 121k треуг., A-поза, высота 1.0, перед смотрит в -Y) — скелет с именами Mixamo.
#   blender -b --factory-startup -P blender/altushka_rig.py -- <in.glb> <out.glb> [--blend out.blend] [--render dir]
# 1) сварка вершин (glTF режет их по швам UV — UV остаются по-петлевыми, швы развёртки не теряются),
# 2) скелет mixamorig:* по суставам, замеренным срезами меша (руки/ноги/корпус), глубина (y) — медиана вершин вокруг,
# 3) веса: blender/vendor/blender-skills/bind_mesh.py (тепловые, при сбое — воксельный прокси), ≤4 влияний,
# 4) проверка rig_check.py + стресс-позы stress_poses.py (рендер кадров в --render),
# 5) экспорт GLB со скелетом (сглаженные нормали + карта нормалей Tripo).
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
def opt(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
BLEND, RDIR = opt('--blend'), opt('--render')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vendor', 'blender-skills'))
import bind_mesh, rig_check, stress_poses  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
body = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
for o in list(bpy.context.scene.objects):
    if o is not body: bpy.data.objects.remove(o)
body.parent = None
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
body.name = body.data.name = 'Altushka'

# 1. сварка
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(body.data); bm.free()
# сглаженные нормали: при 121k треуг. плоская заливка не видна (грани нарисованы в текстуре и карте нормалей Tripo),
# а экспорт плоских граней дублирует вершины на каждый треугольник — GLB вырастает 13 → 29 МБ
for p in body.data.polygons: p.use_smooth = True

co = np.empty(len(body.data.vertices) * 3); body.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
def ymid(x, z, r=0.025):
    """медиана y вершин в цилиндре вокруг (x, z) вдоль оси y — сустав по глубине в середине объёма"""
    m = (np.abs(co[:, 0] - x) < r) & (np.abs(co[:, 2] - z) < r)
    if m.sum() < 8: m = (np.abs(co[:, 0] - x) < 2 * r) & (np.abs(co[:, 2] - z) < 2 * r)
    s = co[m, 1]
    return float((s.min() + s.max()) / 2) if len(s) else 0.0
def P(x, z, dy=0.0): return Vector((x, ymid(x, z) + dy, z))

# 2. суставы (левая сторона персонажа = +X); замеры срезами по z через 0.02 (см. pipeline/altushka/notes.md)
J = {
    'Hips': P(0, 0.52), 'Spine': P(0, 0.58), 'Spine1': P(0, 0.65), 'Spine2': P(0, 0.72),
    'Neck': P(0, 0.80), 'HeadTop_End': Vector((0, ymid(0, 0.9), 1.0)),
}
# шарнир головы — на оси шеи (по срезу шеи, r меньше: иначе волосы на затылке уводят точку назад)
J['Head'] = Vector((0, ymid(0, 0.83, r=0.012), 0.855))
for s, X in (('Left', 1), ('Right', -1)):
    J[s + 'Shoulder'] = P(X * 0.03, 0.765)
    J[s + 'Arm'] = P(X * 0.12, 0.735)
    J[s + 'ForeArm'] = P(X * 0.155, 0.635, dy=0.006)      # локоть чуть назад — IK гнёт правильно
    J[s + 'Hand'] = P(X * 0.205, 0.55)
    J[s + 'HandEnd'] = P(X * 0.226, 0.47)
    J[s + 'UpLeg'] = P(X * 0.07, 0.51)
    J[s + 'Leg'] = P(X * 0.10, 0.31, dy=-0.006)           # колено чуть вперёд (-Y)
    J[s + 'Foot'] = P(X * 0.12, 0.11)
    toe_y = float(co[(np.abs(co[:, 0] - X * 0.12) < 0.05) & (co[:, 2] < 0.06), 1].min())
    J[s + 'ToeBase'] = Vector((X * 0.12, toe_y * 0.5 + J[s + 'Foot'].y * 0.5, 0.035))
    J[s + 'Toe_End'] = Vector((X * 0.12, toe_y + 0.005, 0.03))

CHAIN = [('Hips', 'Spine', None), ('Spine', 'Spine1', 'Hips'), ('Spine1', 'Spine2', 'Spine'), ('Spine2', 'Neck', 'Spine1'),
         ('Neck', 'Head', 'Spine2'), ('Head', 'HeadTop_End', 'Neck')]
for s in ('Left', 'Right'):
    CHAIN += [(s + 'Shoulder', s + 'Arm', 'Spine2'), (s + 'Arm', s + 'ForeArm', s + 'Shoulder'),
              (s + 'ForeArm', s + 'Hand', s + 'Arm'), (s + 'Hand', s + 'HandEnd', s + 'ForeArm'),
              (s + 'UpLeg', s + 'Leg', 'Hips'), (s + 'Leg', s + 'Foot', s + 'UpLeg'),
              (s + 'Foot', s + 'ToeBase', s + 'Leg'), (s + 'ToeBase', s + 'Toe_End', s + 'Foot')]

arm_d = bpy.data.armatures.new('Armature'); rig = bpy.data.objects.new('Armature', arm_d)
bpy.context.scene.collection.objects.link(rig)
for o in bpy.context.view_layer.objects: o.select_set(False)
rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_d.edit_bones; N = lambda n: 'mixamorig:' + n
for a, b, par in CHAIN:
    e = eb.new(N(a)); e.head = J[a]; e.tail = J[b]
    if par: e.parent = eb[N(par)]; e.use_connect = (eb[N(par)].tail - e.head).length < 1e-5
    e.use_deform = True
# крен костей: конечности — от глобального Z, корпус — к переду (-Y); зеркальность сохраняется
for e in eb:
    e.roll = 0
bpy.ops.armature.select_all(action='SELECT'); bpy.ops.armature.calculate_roll(type='GLOBAL_POS_Z')
for e in eb:  # правая сторона — точное зеркало левой (крен с обратным знаком)
    if 'Left' in e.name: eb[e.name.replace('Left', 'Right')].roll = -e.roll
bpy.ops.object.mode_set(mode='OBJECT')

# 3. веса
res_bind = bind_mesh.run(armature=rig.name, meshes=[body.name], method='auto', limit=4, clean=0.01)
print('BIND', json.dumps(res_bind, ensure_ascii=False))
res_chk = rig_check.run(armature=rig.name, meshes=[body.name], profile='unity')
print('CHECK', json.dumps({k: res_chk[k] for k in ('pass', 'errors', 'warnings', 'bones', 'skin')}, ensure_ascii=False, default=str))

# 4. стресс-позы и рендер
if RDIR:
    res_st = stress_poses.run(armature=rig.name)
    print('STRESS', json.dumps(res_st, ensure_ascii=False))
    os.makedirs(RDIR, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
    sc.render.resolution_x, sc.render.resolution_y = 640, 800; sc.render.film_transparent = False
    w = bpy.data.worlds.new('bg'); w.color = (.42, .42, .42); sc.world = w
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = 1.25
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    for f in (1, 10, 20, 30, 40, 50):
        sc.frame_set(f)
        for name, ang in (('front', 0), ('side', 90)):
            a = math.radians(ang); cam.location = Vector((math.sin(a) * 3, -math.cos(a) * 3, 0.5))
            cam.rotation_euler = (Vector((0, 0, 0.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RDIR, 'f%02d_%s.png' % (f, name)); bpy.ops.render.render(write_still=True)
    stress_poses.run(armature=rig.name, clear=True)
    sc.frame_set(1)
    if rig.animation_data: rig.animation_data.action = None

# 5. экспорт
if BLEND: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND))
for o in bpy.context.view_layer.objects: o.select_set(o in (rig, body))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_skins=True,
                          export_animations=False, export_image_format='AUTO', export_apply=False)
print('RESULT', json.dumps({'joints': {k: [round(c, 3) for c in v] for k, v in J.items()}, 'verts': len(body.data.vertices)}))
