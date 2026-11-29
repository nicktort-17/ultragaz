# Ствол танка «Денежный мешок» (дизайн 2): процедурный восьмигранный low-poly по листу pipeline/money-tank/ref/approved.png.
#   blender -b --factory-startup -P blender/tank_cannon.py -- <out.glb> [--render sheet_dir]
# Ось ствола — +X Blender, начало у крепления (задняя пробка), дуло в +X; длина 2.5 м. Меш замкнутый (тело вращения),
# один материал, атлас 2048 с нарисованными фасками. Сборка: tank_prep.py ... --flat-gun (иначе грани сгладятся).
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
RDIR = argv[argv.index('--render') + 1] if '--render' in argv else None
N, PX, SIZE = 8, 700, 2048        # граней, пикселей текстуры на метр, размер атласа

DARK, SILVER, RED, BORE = (74, 63, 70), (164, 146, 152), (206, 18, 48), (22, 16, 20)
# профиль (x, радиус описанной окружности, цвет участка ОТ этой точки до следующей)
P = [(0.00, 0.000, DARK), (0.00, 0.075, DARK), (0.10, 0.075, SILVER), (0.10, 0.145, SILVER), (0.13, 0.170, SILVER),
     (0.27, 0.170, SILVER), (0.30, 0.145, DARK), (0.52, 0.145, SILVER), (0.54, 0.168, SILVER), (0.62, 0.168, SILVER),
     (0.64, 0.122, 'barrel'), (1.93, 0.122, SILVER), (1.94, 0.150, SILVER), (2.00, 0.150, SILVER), (2.01, 0.135, SILVER),
     (2.07, 0.135, SILVER), (2.14, 0.215, SILVER), (2.46, 0.215, SILVER), (2.50, 0.188, SILVER), (2.50, 0.128, DARK),
     (2.47, 0.112, BORE), (2.16, 0.100, BORE), (2.16, 0.000, BORE)]

rng = np.random.default_rng(7)
atlas = np.zeros((SIZE, SIZE, 3), np.float32) + np.array(DARK, np.float32)
cur = [0, 0, 0]                   # упаковка полками: x, y, высота полки

def alloc(w, h):
    if cur[0] + w > SIZE: cur[0], cur[1], cur[2] = 0, cur[1] + cur[2], 0
    assert cur[1] + h <= SIZE, 'атлас переполнен'
    r = (cur[0], cur[1]); cur[0] += w; cur[2] = max(cur[2], h); return r

def paint(w0, w1, L, col, stripe=False):
    """тайл грани-трапеции: ширина w0 у начала, w1 у конца, длина L (метры). Возвращает (x, y, w, h, поле) в пикселях."""
    pad = 4
    w = int(math.ceil(max(w0, w1) * PX)) + 2 * pad; h = max(int(math.ceil(L * PX)), 4) + 2 * pad
    x, y = alloc(w, h)
    xx, yy = np.meshgrid(np.arange(w) + .5 - w / 2, np.arange(h) + .5 - pad)
    t = np.clip(yy / (h - 2 * pad), 0, 1)
    half = (w0 + (w1 - w0) * t) * PX / 2
    edge = np.minimum.reduce([half - np.abs(xx), yy, (h - 2 * pad) - yy])      # расстояние до края грани
    base = np.array(col, np.float32)
    img = np.ones((h, w, 3), np.float32) * base
    img *= (1.06 - .12 * (xx / np.maximum(half, 1) * .5 + .5))[..., None]      # лёгкий рисованный градиент
    blk = rng.normal(0, 1, (h // 6 + 2, w // 6 + 2)).repeat(6, 0).repeat(6, 1)[:h, :w]
    img += (blk * 2.2)[..., None]                                              # крупное «зерно» краски
    if stripe:
        s = np.minimum.reduce([half * .55 - np.abs(xx), yy - .10 * PX, (h - 2 * pad) - .10 * PX - yy])
        img[s > -3] = np.array((30, 18, 22), np.float32)
        img[s > 0] = np.array(RED, np.float32)
        img[(s > 0) & (s <= 3)] = np.array((244, 66, 86), np.float32)
    if col != BORE:
        hi = np.clip(base * 1.38 + 18, 0, 255)
        img[edge < 3.0] = hi
        img[(edge >= 3.0) & (edge < 5.0)] *= .82
    atlas[y:y + h, x:x + w] = np.clip(img, 0, 255)
    return x, y, w, h, pad

bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
# самые высокие тайлы (ствол) — первыми, остальные ложатся на ту же полку
_c = 2 * math.sin(math.pi / N); _k = [p[2] for p in P].index('barrel'); _w = P[_k][1] * _c; _L = P[_k + 1][0] - P[_k][0]
BARREL_TILES = (paint(_w, _w, _L, DARK), paint(_w, _w, _L, DARK, True))
rings = []
for x, r, _ in P:
    if r == 0: rings.append([bm.verts.new((x, 0, 0))] * N)
    else:                          # плоская грань сверху, сбоку и снизу
        rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * (i - .5) / N), r * math.sin(2 * math.pi * (i - .5) / N))) for i in range(N)])
# грань i лежит между вершинами i и i+1, её середина — угол 2πi/N от оси +Y: 2 — верх, 0 и 4 — бока
STRIPE_FACES = (0, 2, 4)          # грани ствола с красной вставкой: бока и верх
for k in range(len(P) - 1):
    (x0, r0, col), (x1, r1, _) = P[k], P[k + 1]
    c = 2 * math.sin(math.pi / N); w0, w1 = r0 * c, r1 * c
    L = math.hypot(x1 - x0, (r1 - r0) * math.cos(math.pi / N))
    barrel = col == 'barrel'
    plain, striped = BARREL_TILES if barrel else (paint(w0, w1, L, col), None)
    for i in range(N):
        x, y, w, h, pad = striped if barrel and i in STRIPE_FACES else plain
        j = (i + 1) % N
        corners = [(rings[k][i], -w0, 0), (rings[k][j], w0, 0), (rings[k + 1][j], w1, 1), (rings[k + 1][i], -w1, 1)]
        if r0 == 0: corners = [(rings[k][i], 0, 0), (rings[k + 1][j], w1, 1), (rings[k + 1][i], -w1, 1)]
        if r1 == 0: corners = [(rings[k][i], -w0, 0), (rings[k][j], w0, 0), (rings[k + 1][i], 0, 1)]
        f = bm.faces.new([v for v, _, _ in corners])
        for loop, (_, du, v) in zip(f.loops, corners):
            px = x + w / 2 + du * PX / 2; py = y + pad + v * (h - 2 * pad)
            loop[uvl].uv = (px / SIZE, py / SIZE)          # пиксели Blender: строка 0 — низ, совпадает с v
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
holes = sum(1 for e in bm.edges if len(e.link_faces) != 2)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('TankGun'); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = False

img = bpy.data.images.new('cannon_color', SIZE, SIZE, alpha=True)
rgba = np.ones((SIZE, SIZE, 4), np.float32); rgba[..., :3] = atlas / 255
img.pixels.foreach_set(rgba.ravel()); img.pack()
m = bpy.data.materials.new('TankGunMat'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
b.inputs['Metallic'].default_value = .3; b.inputs['Roughness'].default_value = .5
me.materials.append(m)
o = bpy.data.objects.new('TankGun', me); bpy.context.scene.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='AUTO')
print('RESULT tris', sum(len(p.vertices) - 2 for p in me.polygons), 'open_edges', holes)

if RDIR:
    os.makedirs(RDIR, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
    sc.render.resolution_x, sc.render.resolution_y = 1200, 500
    w = bpy.data.worlds.new('bg'); w.color = (.55, .55, .55); sc.world = w
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    for name, d, scale in (('1_side', (0, -1, .08), 2.8), ('2_34_muzzle', (1, -.8, .45), 2.6), ('3_34_back', (-.8, -1, .5), 2.6)):
        d = Vector(d).normalized(); cd.ortho_scale = scale
        tgt = Vector((1.25, 0, 0)); cam.location = tgt + d * 10
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RDIR, name + '.png'); bpy.ops.render.render(write_still=True)
