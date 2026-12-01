# Виды Пепсштейна из %TEMP%/ug_mob/pep.blend:  python blender/pep_view.py [HOST P1 P2 P3] [--v 34,front,side,back]
import sys, os, math
R = os.path.dirname(os.path.abspath(__file__))
OFF = dict(HOST=0, P1=30, P2=60, P3=100); VW = {'34': (32, 8), 'front': (0, 3), 'side': (90, 3), 'back': (200, 10), 'top': (25, 48)}
if '--' in sys.argv:
    import bpy
    from mathutils import Vector as V
    sys.path.insert(0, R); import mob_lib
    Z, vs, OUT = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; mob_lib.preview(); O = bpy.data.objects
    def kids(o): return [o] + [x for c in o.children for x in kids(c)]
    root = O[{'HOST': 'HOST', 'P1': 'PH1', 'P2': 'PH2', 'P3': 'PH3'}[Z]]; S = [o for o in kids(root) if o.type == 'MESH' and len(o.data.vertices)]
    for o in O:
        if o.type == 'MESH': o.hide_render = o not in S
    if Z == 'P1' or Z == 'P3':      # старик на сиденье
        h = O['HOST']; seat = O['P1_seat' if Z == 'P1' else 'P3_seat']; h.parent = seat; h.matrix_parent_inverse.identity(); h.location = (0, 0, 0); k = 1 / (1.3 if Z == 'P1' else 1.12); h.scale = (k, k, k)
        for s in 'LR': O['H_leg' + s].rotation_euler = (math.radians(-80), 0, 0); O['H_shin' + s].rotation_euler = (math.radians(74), 0, 0); O['H_arm' + s].rotation_euler = (math.radians(-28), 0, 0); O['H_fore' + s].rotation_euler = (math.radians(-52), 0, 0); O['H_hand' + s].rotation_euler = (math.radians(40), 0, 0)
        for o in kids(h): o.hide_render = False
    if Z == 'P2':
        h = O['HOST']; h.parent = O['P2_seat']; h.matrix_parent_inverse.identity(); h.location = (0, 0, 0); h.scale = (1 / 1.3,) * 3
        for o in kids(h): o.hide_render = 'leg' in o.name or 'shin' in o.name
    bpy.context.view_layer.update(); pts = [o.matrix_world @ V(c) for o in S for c in o.bound_box]; lo, hi = [V([f(p[i] for p in pts) for i in range(3)]) for f in (min, max)]; c = (lo + hi) / 2; Rr = max(hi - lo) * 1.12
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = 1000; sc.view_settings.view_transform = 'Standard'
    try: sc.eevee.taa_render_samples = 16
    except AttributeError: pass
    w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .21, .25, 1); bg.inputs[1].default_value = .9; sc.world = w
    for e, en, col in (((50, 0, 30), 3.0, (1, .95, .88)), ((70, 0, -120), 1.8, (.6, .75, 1)), ((25, 0, 170), 1.0, (1, .85, .75))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = col; lo_ = bpy.data.objects.new('s', l); lo_.rotation_euler = [math.radians(a) for a in e]; sc.collection.objects.link(lo_)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 900
    for v in vs.split(','):
        z = 1; ctr = c
        if v.startswith('head'): ctr = O['H_head'].matrix_world.translation + V((0, 0, .06 * Rr / 1.9)); z = 4.2; az, el = {'head': (25, 4), 'headf': (0, 2), 'heads': (90, 0)}[v]
        else: az, el = VW[v]
        cd.ortho_scale = Rr / z; a, e = math.radians(az), math.radians(el); cam.location = ctr + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 200; cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, 'pv_%s_%s.png' % (Z, v)); bpy.ops.render.render(write_still=True)
else:
    import subprocess, tempfile
    sys.path.insert(0, os.path.join(R, '..', 'dev')); from ugenv import BLENDER
    from PIL import Image
    D = os.path.join(tempfile.gettempdir(), 'ug_mob'); A = sys.argv[1:]; vs = A[A.index('--v') + 1] if '--v' in A else '34,front,side,back'; Zs = [a for a in A if a in OFF] or list(OFF)
    for Z in Zs:
        p = subprocess.run([BLENDER, '-b', os.path.join(D, 'pep.blend'), '-P', os.path.abspath(__file__), '--', Z, vs, D], capture_output=True, text=True, encoding='utf-8', errors='replace')
        er = [l for l in (p.stdout + p.stderr).splitlines() if 'Error' in l or 'line ' in l]; print(Z, er[:6] or 'ok'); L = vs.split(','); im = Image.new('RGB', (1000 * len(L), 1000))
        for i, v in enumerate(L): im.paste(Image.open(os.path.join(D, 'pv_%s_%s.png' % (Z, v))).convert('RGB'), (i * 1000, 0))
        im.save(os.path.join(D, 'pv_%s.png' % Z))
