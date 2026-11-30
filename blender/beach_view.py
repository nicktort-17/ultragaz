# Виды, лица и позы Грязнульки без игры: blender -b <ug_mob>/beach.blend -P blender/beach_view.py -- <папка> [views|faces|poses …]
# Позы берутся из GPOSE в dev/parts/beer_chars.js (углы three.js, порядок XYZ).
import bpy, sys, os, re, math
from mathutils import Vector as V, Euler, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; WANT = A[1:] or ['views', 'faces', 'poses']; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mob_lib as ML
K = 4.0; sc = bpy.context.scene; rig = bpy.data.objects['rig']; FN = ('scared', 'happy', 'wink', 'blink'); ML.preview()
for m in bpy.data.materials: m.use_backface_culling = True
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.16, .13, .19, 1); bg.inputs[1].default_value = 1.2; sc.world = w
for e, en, c in (((55, 0, 25), 2.6, (1, .95, .88)), ((70, 0, -120), 1.8, (.75, .6, 1)), ((25, 0, 170), 1.0, (1, .7, .55))): l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; cd.clip_end = 200
src = open(os.path.join(HERE, '..', 'dev', 'parts', 'beer_chars.js'), encoding='utf8').read(); GP = {}
for n, b in re.findall(r'^ (\w+):\{(lSh.*?|rSh.*?)\}[,}]', src[src.index('const GPOSE='):src.index('const FING')], re.M): GP[n] = {k: [float(x) for x in v.split(',')] for k, v in re.findall(r'(\w+):\[([^\]]+)\]', b)}; GP[n].update({k: v for k, v in re.findall(r"(f[lr]):'(\w+)'", b)})
FING = dict(relax=[.5, .6, .7, .8, .3], fist=[1.9, 2, 2, 1.9, .9], rock=[0, 2.2, 2.2, 0, 1], point=[0, 2, 2, 1.9, .9], grip=[1.4, 1.5, 1.5, 1.4, .9], open=[.05, .05, .05, .1, .1]); FL = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def setb(n, r):
    b = rig.pose.bones[n]; M = FL @ Euler(r, 'ZYX').to_matrix() @ FL.inverted() if 0 else FL @ (Matrix.Rotation(r[0], 3, 'X') @ Matrix.Rotation(r[1], 3, 'Y') @ Matrix.Rotation(r[2], 3, 'Z')) @ FL.inverted(); R = b.bone.matrix_local.to_3x3(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (R.inverted() @ M @ R).to_quaternion()


def pose(n, **over):
    P = dict(GP['stand']); P.update(GP.get(n, {})); P.update(over)
    for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0)
    for k in ('Sh', 'El', 'Hip', 'Kn'): L = P.get('l' + k) or GP['stand'].get('l' + k) or [0, 0, 0]; R = P.get('r' + k) or [L[0], -L[1], -L[2]]; setb('l' + k, L); setb('r' + k, R)
    for k in ('spine', 'neck', 'head'): setb(k, P.get(k) or [0, 0, 0])
    for s, fk in (('l', 'fl'), ('r', 'fr')):
        f = FING[P.get(fk, 'relax')]
        for i in range(4): setb('%sF%d' % (s, i), [-f[i] * .75, 0, 0])
        setb(s + 'F4', [-f[4] * .4, 0, 0])


def face(n):
    for k in FN: bpy.data.objects['face_' + k].hide_render = k != n


def shot(nm, c, az, el, R, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h; cd.ortho_scale = R * max(1, h / w) if h > w else R; cd.ortho_scale = R; a, e = math.radians(az), math.radians(el); c = V(c) * K; cam.location = c + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 30; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(OUT, 'bv_%s.png' % nm); bpy.ops.render.render(write_still=True)


if 'views' in WANT:
    pose('stand', lSh=[0, 0, .34], lEl=[-.12, 0, 0], lHip=[0, 0, .10], fl='open', fr='open'); face('wink')
    for i, (az, el) in enumerate(((0, 2), (35, 4), (90, 2), (145, 4), (180, 2))): shot('v%d' % i, (0, 0, .92), az, el, 1.98 * K, 520, 900)
if 'faces' in WANT:
    for i, n in enumerate(FN): pose('stand', lSh=[0, 0, .3], head=[0, 0, 0]); face(n); shot('f%d' % i, (0, 0, 1.60), 22 if i % 2 else -22, 2, .62 * K, 640, 640)
if 'poses' in WANT:
    for i, (n, f, az) in enumerate((('tread', 'scared', 25), ('hold', 'scared', -25), ('climb', 'happy', 60), ('throw', 'happy', -40), ('cheer', 'happy', 15), ('stand', 'wink', 30))): pose(n); face(f); shot('p%d' % i, (0, 0, 1.08), az, 4, 2.5 * K, 560, 760)
print('RESULT views')
