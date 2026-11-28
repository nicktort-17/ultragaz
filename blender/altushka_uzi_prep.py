# Узи «Сладкая пуля» (Tripo GLB) для игры: в руку Альтушки (models/alt_uzi.json).
#   blender -b --factory-startup -P blender/altushka_uzi_prep.py -- <in.glb> <out.glb>
# 1) мусорные куски (< 1% граней) прочь, 2) длина 0.28 м (рост Альтушки 1.75),
# 3) ствол → glTF +Z (вперёд), верх → +Y, текстуры 1024, 4) начало координат — на рукояти, где её обхватывает ладонь
#    (над магазином, на уровне спуска), 5) экспорт GLB.
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
LEN = 0.28
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
o = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]
for x in list(bpy.context.scene.objects):
    if x is not o: bpy.data.objects.remove(x)
o.parent = None; bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
o.name = o.data.name = 'Uzi'

bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
seen = set(); kill = []; tot = len(bm.faces)
for f in list(bm.faces):
    if f in seen: continue
    comp = []; st = [f]; seen.add(f)
    while st:
        c = st.pop(); comp.append(c)
        for e in c.edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); st.append(g)
    if len(comp) < tot * 0.01: kill += comp
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()

co = np.array([v.co[:] for v in o.data.vertices]); lo, hi = co.min(0), co.max(0); L = hi[0] - lo[0]; Hh = hi[2] - lo[2]
mag = co[co[:, 2] < lo[2] + 0.25 * Hh]                       # нижняя четверть — магазин
mx = float(mag[:, 0].mean()); muzzle = 1 if mx < (lo[0] + hi[0]) / 2 else -1   # магазин ближе к прикладу → ствол с другой стороны
gz = lo[2] + 0.55 * Hh                                        # рукоять: чуть ниже ствольной коробки
grip = co[(np.abs(co[:, 2] - gz) < 0.04 * Hh) & (np.abs(co[:, 0] - mx) < 0.12 * L)]
g = Vector((float(grip[:, 0].mean()), float(grip[:, 1].mean()), gz))
k = LEN / L
M = Matrix.Rotation(-muzzle * np.pi / 2, 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation(-g)  # ствол → -Y Blender = +Z glTF
o.data.transform(M); o.data.update()
for p in o.data.polygons: p.use_smooth = True
# текстуры 4K → 1024: узи в руке занимает на экране ~0.3 м, 1024 на 0.28 м — ~3600 px/м, чётко; GLB 7 → 3 МБ
for img in bpy.data.images:
    if img.size[0] > 1024: img.scale(1024, 1024); img.pack()
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=False, export_image_format='AUTO')
print('RESULT', json.dumps({'faces_removed': len(kill), 'tris': sum(len(p.vertices) - 2 for p in o.data.polygons), 'scale': round(k, 4), 'muzzle': muzzle, 'grip': [round(c, 3) for c in g]}))
