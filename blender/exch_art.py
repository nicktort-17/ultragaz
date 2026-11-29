# Картинка карточки уровня 5: Бык против Медведя среди столбов-свечей.
#   blender -b --factory-startup -P blender/exch_art.py -- <папка с bull.glb и bear.glb> <out.jpg>
import bpy, sys, os, math, random
from mathutils import Vector
D, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def imp(n, loc, rz, sc_):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(D, n + '.glb')); e = bpy.data.objects.new(n, None); sc.collection.objects.link(e)
    new = [o for o in bpy.data.objects if o not in old and o is not e]
    for o in new:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (sc_,) * 3; return {o.name.split('.')[0]: o for o in new}
def mat(n, c, e=0, m=.3, r=.3):
    k = bpy.data.materials.new(n); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r
    if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
    return k
bu = imp('bull', (-4.7, 0, 0), 68, 1.0); be = imp('bear', (4.4, .3, 0), -62, 1.0)
for m in bpy.data.materials:
    for g, c in (('glow1', (.05, 1, .3)), ('glow2', (1, .05, .04))):
        if m.name.startswith(g):
            b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 3
def rot(P, n, x=0, y=0, z=0):
    o = P.get(n)
    if o: o.rotation_mode = 'XYZ'; o.rotation_euler = [math.radians(a) for a in (x, y, z)]
rot(bu, 'neck', 26); rot(bu, 'head', 12); rot(bu, 'upFR', -38); rot(bu, 'loFR', 62); rot(be, 'armL', -150, 0, 24); rot(be, 'armR', -30, 0, -48); rot(be, 'chest', 8); rot(be, 'jaw', 32)
blk = mat('blk', (.02, .02, .028), 0, .4, .25); gold = mat('gold', (.8, .5, .12), 0, .9, .3); G = mat('G', (.03, 1, .25), 3); R = mat('R', (1, .03, .04), 3); A = mat('A', (1, .5, .08), 2)
def cube(c, s, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; o.data.materials.append(m)
rnd = random.Random(4)
for gx in range(-6, 7):
    for gy in range(-1, 4):
        t = 0 if abs(gx) < 4 and gy < 1 else rnd.choice((-1.6, 0, 1.6, 3.2)) if gy else 0
        cube((gx * 4, gy * 4, t - 8), (3.94, 3.94, 16), blk); k = G if t > 0 else R if t < 0 else A
        for s in (-1, 1): cube((gx * 4, gy * 4 + s * 1.9, t), (3.9, .07, .06), k); cube((gx * 4 + s * 1.9, gy * 4, t), (.07, 3.9, .06), k)
y = 3.0
for i in range(26):
    d = rnd.uniform(-1.6, 1.9) * (1 if i < 12 else -1) + (.5 if i < 12 else -.7); cube((-20 + i * 1.65, 19, y + d / 2 + 3), (.95, .2, max(.4, abs(d))), G if d > 0 else R); cube((-20 + i * 1.65, 19, y + d / 2 + 3), (.12, .2, abs(d) + 1.5), G if d > 0 else R); y = max(0, y + d)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .022, .04, 1); sc.world = w
for loc, e, c, s in (((-7, -8, 7), 900, (1, .8, .5), 4), ((8, -7, 7), 1000, (.8, .85, 1), 4), ((-3, 6, 5), 700, (.1, 1, .4), 3), ((5, 6, 5), 800, (1, .1, .1), 3)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.color = c; l.size = s; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector((0, 0, 2)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
cd = bpy.data.cameras.new('c'); cd.lens = 44; cam = bpy.data.objects.new('c', cd); cam.location = (0, -17.5, 2.6); cam.rotation_euler = (Vector((0, 0, 2.75)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = 720, 300; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
