# Раскадровка финала Царицы без игры: сцена l2_view.py + модели, камеры и позы из dev/parts/gz.js (кадры A–E).
#   blender -b <ug_mob>/l2kit.blend -P blender/l2_final.py -- <ug_mob>
import sys, os, math
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [sys.argv[sys.argv.index('--') + 1], 'нет']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'l2_view.py'), encoding='utf8').read())
def load(f):
    with bpy.data.libraries.load(os.path.join(OUT, f + '.blend'), link=False) as (a, b): b.objects = list(a.objects)
    L = [o for o in b.objects if o and o.type == 'MESH']; r = bpy.data.objects.new(f, None); col.objects.link(r)
    for o in L: col.objects.link(o); o.hide_render = False
    for o in L:
        if o.parent is None: o.parent = r
    return r, {o.name.split('.')[0]: o for o in L}
Q, QN = load('queen'); HR, HN = load('hero'); HR.scale = (.5, .5, .5)
for n in ('eyeB', 'mouB', 'rage', 'rcr'): QN[n].hide_render = True
for m in bpy.data.materials:
    if m.name.startswith('syr.') or m.name == 'syr':
        pass
for o in HN.values():
    for i, m in enumerate(o.data.materials):
        if m and m.name.startswith('syr') and 'tint' not in m: m['tint'] = 1; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); l = b.inputs['Base Color'].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.72, .012, .02, 1); nt.links.new(l, mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
S_ = dict(land=V((10, 2.82, -165)), stand=V((7.5, 2.82, -165)), n=(0, -1), t=(1, 0), s=-1)
at = lambda a, b, y: V((S_['land'].x + S_['t'][0] * S_['s'] * a + S_['n'][0] * b, S_['land'].y + y, S_['land'].z + S_['t'][1] * S_['s'] * a + S_['n'][1] * b))
def queen(p, yaw, sc_, rx=0, rz=0, sy=1): Q.matrix_world = Matrix.Translation(G(*p)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Y') @ Matrix.Diagonal((sc_, sc_, sc_ * sy, 1))
def qarm(x, z, el, hx=0):
    for n, s in (('L', 1), ('R', -1)): v = (x if not isinstance(x, tuple) else x[0 if s > 0 else 1]); QN['arm' + n].rotation_euler = (v, -s * z, 0); QN['fore' + n].rotation_euler = (el, 0, 0); QN['hand' + n].rotation_euler = (hx, 0, 0)
def hero(p, yaw, aim=True, hide=False):
    HR.matrix_world = Matrix.Translation(G(*p)) @ Matrix.Rotation(yaw + math.pi, 4, 'Z') @ Matrix.Scale(.5, 4); R = lambda n, x, y=0, z=0: setattr(HN[n], 'rotation_euler', (-x, -y, z))
    for n in 'LR': q = 1 if n == 'L' else -1; R('leg' + n, .5, 0, q * .07); R('shin' + n, -1.2); R('foot' + n, .9); R('toe' + n, -.2)
    R('armL', .10, 0, .2); R('foreL', .45); R('armR', 1.1, 0, -.1); R('foreR', .4)
    for o in HN.values(): o.hide_render = hide
def shot(n, p, l, fov, roll=0):
    cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov); cam.location = G(*p); cam.rotation_euler = (G(*l) - G(*p)).to_track_quat('-Z', 'Y').to_euler(); cam.rotation_euler.rotate_axis('Z', roll); sc.render.filepath = os.path.join(OUT, 'fin_%s.jpg' % n); sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
face = math.atan2(S_['stand'].x - S_['land'].x, S_['stand'].z - S_['land'].z); hy = math.atan2(-(S_['land'].x - S_['stand'].x), -(S_['land'].z - S_['stand'].z))
qp = V((-2, 2.4, -190)); hero(S_['stand'], hy, hide=True); queen(qp, math.atan2(S_['land'].x - qp.x, S_['land'].z - qp.z), .42, -.1); qarm(-1.5, -.35, -1.5); QN['head'].rotation_euler = (-.5, 0, 0)
for n, v in (('eyeA', True), ('mouA', True), ('eyeB', False), ('mouB', False)): QN[n].hide_render = v
d = V((S_['land'].x - qp.x, 0, S_['land'].z - qp.z)).normalized(); shot('A', (qp.x + d.x * 10.5, 4.3, qp.z + d.z * 10.5), (qp.x, qp.y + 7.2 * .42 + .5, qp.z), 53)
m = qp.lerp(S_['land'], .5); m.y = 2.6 + 9.5; queen(m, 1.0, .33, .6, .2); qarm(.5, 2.0, -.3); b = at(-7.5, .8, 3.3); shot('B', b, (m.x, m.y + 2.1, m.z), 63, -.04)
for n, v in (('eyeA', False), ('mouA', False), ('eyeB', True), ('mouB', True)): QN[n].hide_render = v
queen(S_['land'], face, .27, .24, 0, .84); qarm(-.55, .42, -.7, .5); QN['head'].rotation_euler = (.55, -.2, 0); QN['crown'].matrix_world = Matrix.Translation(G(*(S_['land'] + V((-1.3, .35, -1.7))))) @ Matrix.Rotation(1.2, 4, 'X') @ Matrix.Scale(.27, 4); shot('C', at(3.7, 1.9, .7), at(.2, 0, 1.35), 60, .03)
hero(S_['stand'], hy); qarm((-1.4, -.55), .3, -.4, 0); QN['head'].rotation_euler = (.1, -.2, 0); shot('D', at(5.2, 1.95, 2.08), at(.5, -.1, 1.25), 56)
for o in HN.values(): o.hide_render = True
shot('F', (S_['stand'].x, S_['stand'].y + 1.6, S_['stand'].z), (S_['land'].x, S_['land'].y + 1.45, S_['land'].z), 70)
for o in HN.values(): o.hide_render = False
w = mat('sugar', (.82, .78, .76));
for o in QN.values():
    for i, mm in enumerate(o.data.materials):
        if mm and not mm.name.startswith('glowv'): o.data.materials[i] = w
shot('E', at(1.55, 4.7, 1.75), at(1.15, 0, 1.2), 55)
