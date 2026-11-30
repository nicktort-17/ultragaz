# Позы базовых врагов для согласования: blender -b <имя>.blend -P blender/mob_pose.py -- <имя> <папка>
import bpy, sys, math, os
from mathutils import Vector as V, Euler
N, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; O = bpy.data.objects; sc = bpy.context.scene
B0 = {o.name: (o.location.copy(), o.rotation_euler.copy()) for o in O}
root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
for o in O:
    if o.parent is None and o is not root: o.parent = root
for g, c in (('glow1', dict(vend=(1, .62, .05, 1), drone=(.05, 1, .85, 1), golem=(1, .10, .03, 1))[N]), ('glow2', (1, .03, .04, 1))):
    m = bpy.data.materials.get(g)
    if m: b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = 1.4; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
P = dict(
    vend=[('бег на кулаках', dict(root=(9, 0, 0), armL=(-28, 0, 0), foreL=(-22, 0, 0), armR=(34, 0, 0), foreR=(-30, 0, 0), head=(-8, 0, 4)), {}, 0),
          ('замах', dict(root=(-10, 0, 0), armL=(42, 0, -14), armR=(42, 0, 14), foreL=(-34, 0, 0), foreR=(-34, 0, 0), head=(20, 0, 0)), {}, 1),
          ('таран', dict(root=(62, 0, 0), armL=(58, 0, -8), armR=(58, 0, 8), foreL=(-12, 0, 0), foreR=(-12, 0, 0), head=(-26, 0, 0)), dict(root=(0, .3, 1.0)), 1),
          ('промах: лежит', dict(root=(84, 0, 0), armL=(-70, 0, 30), armR=(-60, 0, -36), foreL=(-30, 0, 0), foreR=(-20, 0, 0), head=(-6, 0, 6), panel=(-70, 0, 20)), dict(root=(0, .9, .86)), 0)],
    drone=[('патруль', dict(root=(0, 10, 0), ring=(16, 0, 0)), {}, 0), ('прицел', dict(brow=(14, 0, 0), root=(8, 0, 0)), dict(brow=(0, -.0, -.035)), 0),
           ('выстрел', dict(brow=(-16, 0, 0)), dict(barrel=(0, -.16, 0)), 0), ('падение', dict(root=(48, 30, 20), ring=(38, 14, 0), brow=(10, 0, 0)), {}, 0)],
    golem=[('шаг', dict(thighL=(-26, 0, 0), shinL=(20, 0, 0), thighR=(18, 0, 0), armL=(16, 0, 0), shR=(-10, 0, 0), torso=(8, 0, 5)), {}, 0),
           ('замах', dict(torso=(-14, 0, -8), armL=(-128, 0, 8), foreL=(-40, 0, 0), shR=(-40, 0, 0), armR=(-40, 0, 0), thighL=(-8, 0, 0), thighR=(8, 0, 0)), {}, 0),
           ('рывок плечом', dict(torso=(34, 0, 34), head=(-24, 0, -26), shR=(-18, 0, 0), armR=(-30, 0, 0), armL=(40, 0, 0), thighL=(34, 0, 0), thighR=(-40, 0, 0), shinR=(34, 0, 0), shinL=(20, 0, 0)), dict(hips=(0, 0, -.14)), 0),
           ('бросок', dict(torso=(-6, 0, 16), armL=(-100, 0, 26), foreL=(-60, 0, 0), shR=(6, 0, 0), head=(4, 0, -12)), dict(brick0=(0, 0, -50)), 0)])[N]
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 560; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.10, .10, .13, 1); bg.inputs[1].default_value = 1; sc.world = w
for e, en, c in (((50, 0, 30), 3.2, (1, .95, .88)), ((70, 0, -120), 2.0, (.55, .7, 1)), ((25, 0, 170), 1.0, (1, .8, .7))):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
R, cz = dict(vend=(3.9, 1.3), drone=(2.6, 0), golem=(6.6, 2.3))[N]
if N != 'drone':
    bpy.ops.mesh.primitive_plane_add(size=40); f = bpy.context.object; k = bpy.data.materials.new('f'); next(x for x in k.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.04, .04, .05, 1); f.data.materials.append(k)
cd = bpy.data.cameras.new('c'); cd.lens = 70; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; t = V((0, 0, cz)); a = math.radians(36); e = math.radians(10); cam.location = t + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R * 2.0; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
for i, (nm, rot, loc, white) in enumerate(P):
    for o in O:
        if o.name in B0: o.location, o.rotation_euler = B0[o.name][0].copy(), B0[o.name][1].copy()
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    for k, v in rot.items(): O[k].rotation_euler = [math.radians(x) for x in v]
    for k, v in loc.items(): O[k].location = O[k].location + V(v)
    b = next(x for x in bpy.data.materials['glow1'].node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    if N == 'vend': b.inputs['Emission Color'].default_value = (1, 1, 1, 1) if white else (1, .62, .05, 1)
    sc.render.filepath = os.path.join(OUT, '%s_pose%d.png' % (N, i)); bpy.ops.render.render(write_still=True)
