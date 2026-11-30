# Виды, лица и позы Грязнульки без игры: blender -b <ug_mob>/beach.blend -P blender/beach_view.py -- <папка> [views|faces|poses|inner]
# Позы берутся из GPOSE в dev/parts/beer_chars.js (углы three.js). Руки в модели отведены, как на листе: чем выше подъём, тем меньше этот отвод.
import bpy, sys, os, re, math
from mathutils import Vector as V, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; WANT = A[1:] or ['views', 'faces', 'poses', 'inner']; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mob_lib as ML
sc = bpy.context.scene; O = bpy.data.objects; FN = ('scared', 'happy', 'wink', 'blink'); ML.preview(); B = {o.name: o.location.copy() for o in O}
for m in bpy.data.materials: m.use_backface_culling = True
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .17, .22, 1); bg.inputs[1].default_value = 1.6; sc.world = w
for e, en, c in (((46, 0, 14), 3.4, (1, .97, .92)), ((70, 0, -120), 1.6, (.8, .65, 1)), ((30, 0, 170), 1.2, (1, .8, .65))): l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; lo = bpy.data.objects.new('s', l); lo.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; cd.clip_end = 200
src = open(os.path.join(HERE, '..', 'dev', 'parts', 'beer_chars.js'), encoding='utf8').read(); GP = {}
for n, b in re.findall(r'^ (\w+):\{(lSh.*?|rSh.*?)\}[,}]', src[src.index('const GPOSE='):src.index('const FING')], re.M): GP[n] = {k: [float(x) for x in v.split(',')] for k, v in re.findall(r'(\w+):\[([^\]]+)\]', b)}; GP[n].update({k: v for k, v in re.findall(r"(f[lr]):'(\w+)'", b)})
FING = dict(relax=[0, 0, 0, 0, 0], fist=[1.9, 2, 2, 1.9, .9], rock=[0, 2.2, 2.2, 0, 1], point=[0, 2, 2, 1.9, .9], grip=[1.3, 1.4, 1.4, 1.3, .8], open=[-.2, -.2, -.2, -.2, 0]); R = lambda a, ax: Matrix.Rotation(a, 3, ax)
E3 = lambda r: R(r[0], 'X') @ R(-r[1], 'Y').transposed().transposed() @ R(0, 'Z') if 0 else R(r[0], 'X') @ R(r[1], 'Z') @ R(-r[2], 'Y')      # оси three.js → Blender


def pose(n, **over):
    P = dict(GP['stand']); P.update(GP.get(n, {})); P.update(over)
    for o in O:
        if o.type == 'MESH': o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0)
    for k in ('Sh', 'El', 'Hip', 'Kn'):
        L = P.get('l' + k) or GP['stand'].get('l' + k) or [0, 0, 0]; Rr = P.get('r' + k) or [L[0], -L[1], -L[2]]
        for s, q in ((1, L), (-1, Rr)):
            M = E3(q)
            if k in ('Sh', 'El'):
                z = abs(P.get('lSh' if s > 0 else 'rSh', (P.get('lSh') or [0, 0, 0]))[2]); t = min(1, max(0, (z - .5) / 1.2)) if k == 'Sh' else min(1, max(abs(q[0]) / 1.2, (z - .5) / 1.2, 0)); M = M @ R((.34 if k == 'Sh' else .37) * t * s, 'Y')
            O[('l' if s > 0 else 'r') + k].rotation_euler = M.to_euler()
    for k in ('spine', 'neck', 'head'): O[k].rotation_euler = E3(P.get(k) or [0, 0, 0]).to_euler()
    for s, p, fk in ((1, 'l', 'fl'), (-1, 'r', 'fr')):
        f = FING[P.get(fk, 'relax')]
        for i in range(4): O['%sF%d' % (p, i)].rotation_euler = (0, s * f[i] * .62, 0); O['%sF%db' % (p, i)].rotation_euler = (0, s * f[i] * .85, 0)
        O[p + 'F4'].rotation_euler = (-f[4] * .5, s * f[4] * .4, 0)


def face(n):
    for k in FN: O['face_' + k].hide_render = k != n


def shot(nm, c, az, el, R_, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h; cd.ortho_scale = R_; a, e = math.radians(az), math.radians(el); c = V(c); cam.location = c + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 30; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(OUT, 'bv_%s.png' % nm); bpy.ops.render.render(write_still=True)


ZERO = dict(lSh=[0, 0, 0], lEl=[0, 0, 0], lHip=[0, 0, 0], lKn=[0, 0, 0], fl='relax', fr='relax')
if 'views' in WANT:
    pose('stand', **ZERO); face('blink' if 'blink' in WANT else 'wink')
    for i, (az, el) in enumerate(((0, 0), (-32, 3), (-90, 0), (-145, 4), (180, 0))): shot('v%d' % i, (0, 0, 2.05), az, el, 4.3, 600, 1000)
if 'faces' in WANT:
    for i, n in enumerate(FN): pose('stand', **ZERO); face(n); shot('f%d' % i, (0, 0, 3.56), (-24, 18, -24, 0)[i], 3, 1.5, 640, 640)
if 'poses' in WANT:
    for i, (n, f, az) in enumerate((('tread', 'scared', 25), ('hold', 'scared', -25), ('climb', 'happy', 60), ('throw', 'happy', -40), ('cheer', 'happy', 15), ('stand', 'wink', 30))): pose(n); face(f); shot('p%d' % i, (0, 0, 2.45), az, 4, 5.6, 560, 760)
if 'inner' in WANT:
    pose('stand', **ZERO); face('wink')
    for i, (c, az, el, r) in enumerate((((0, 0, 2.5), 0, -38, 1.9), ((0, .1, 2.5), 30, 40, 1.9), ((0, 0, 2.5), -60, -25, 1.9), ((0, .1, 2.5), 180, -40, 1.9))): shot('i%d' % i, c, az, el, r, 640, 640)
print('RESULT views')
