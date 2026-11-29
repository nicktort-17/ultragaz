# Башня танка (Tripo) вышла без красных косых полос на нижнем поясе — дорисовываем их в цветовую текстуру,
# проецируя ортогонально с одобренных видов pipeline/money-tank/views2/turret/*.png.
#   blender -b --factory-startup -P blender/tank_turret_paint.py -- <in.glb> <views_dir> <out.glb>
import bpy, sys, os
import numpy as np

SRC, VIEWS, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
o = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]
me = o.data; me.transform(o.matrix_world); o.parent = None; o.matrix_world.identity(); me.calc_loop_triangles()

def pixels(im):                       # H×W×4, строка 0 — низ
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)

nt = me.materials[0].node_tree
tex = [l.from_node for l in nt.links if l.to_socket.name == 'Base Color' and l.from_node.type == 'TEX_IMAGE'][0].image
T = pixels(tex); TH, TW = T.shape[:2]
co = np.array([v.co[:] for v in me.vertices]); lo, hi = co.min(0), co.max(0)

# виды: ось камеры и то, какая координата модели идёт вправо по картинке (нос модели — -Y)
CAM = {'front': ((0, -1), 0, 1), 'back': ((0, 1), 0, -1), 'left': ((1, 0), 1, 1), 'right': ((-1, 0), 1, -1)}
ROWS = (790, 975)                     # строки картинок (сверху), где лежат полосы нижнего пояса
V = {}
for n in CAM:
    a = pixels(bpy.data.images.load(os.path.join(VIEWS, n + '.png')))[::-1, :, :3] * 255
    bg = a[5, 5]; fg = np.abs(a - bg).max(2) > 25
    ys, xs = np.nonzero(fg); box = (np.percentile(xs, .02), np.percentile(ys, .02), np.percentile(xs, 99.98), np.percentile(ys, 99.98))
    red = ((a[..., 0] > 100) & (a[..., 1] < 60) & (a[..., 2] < 80) & (a[..., 0] > a[..., 1] * 2.6)).astype(np.float32)
    red[:ROWS[0]] = 0; red[ROWS[1]:] = 0
    if n == 'front': red[:, 360:900] = 0          # у маски пушки свои красные клинья уже есть на модели
    if n == 'left': red[:, :340] = 0
    if n == 'right': red[:, 914:] = 0
    V[n] = (red, box)
zmin, zmax = [lo[2] + (V['front'][1][3] - r) / (V['front'][1][3] - V['front'][1][1]) * (hi[2] - lo[2]) for r in ROWS[::-1]]

# цвет краски — тот же красный, что уже на модели
c = T[..., :3]; m = (c[..., 0] > .3) & (c[..., 1] < c[..., 0] * .25) & (c[..., 2] < c[..., 0] * .35)
RED = np.median(c[m], axis=0) if m.sum() > 500 else np.array((.62, .04, .1), np.float32)

uv = me.uv_layers.active.data
painted = np.zeros((TH, TW), np.float32)
for t in me.loop_triangles:
    P = co[list(t.vertices)]; n = np.array(t.normal)
    if abs(n[2]) > .8 or P[:, 2].min() > zmax or P[:, 2].max() < zmin: continue
    # косые панели (под ~45°) нарисованы на видах спереди/сзади — им приоритет; чистые борта — боковым видам
    if abs(n[1]) >= .45 * np.hypot(n[0], n[1]): name = 'front' if n[1] < 0 else 'back'
    else: name = 'left' if n[0] > 0 else 'right'
    if n[0] * CAM[name][0][0] + n[1] * CAM[name][0][1] <= .3: continue
    _, ax, sgn = CAM[name]; red, (x0, y0, x1, y1) = V[name]
    U = np.array([uv[i].uv[:] for i in t.loops]) * (TW, TH)
    d = (U[1, 1] - U[2, 1]) * (U[0, 0] - U[2, 0]) + (U[2, 0] - U[1, 0]) * (U[0, 1] - U[2, 1])
    if abs(d) < 1e-9: continue
    bx0, by0 = np.floor(U.min(0)).astype(int) - 2; bx1, by1 = np.ceil(U.max(0)).astype(int) + 2
    bx0, by0 = max(bx0, 0), max(by0, 0); bx1, by1 = min(bx1, TW), min(by1, TH)
    if bx1 <= bx0 or by1 <= by0: continue
    gx, gy = np.meshgrid(np.arange(bx0, bx1) + .5, np.arange(by0, by1) + .5)
    a = ((U[1, 1] - U[2, 1]) * (gx - U[2, 0]) + (U[2, 0] - U[1, 0]) * (gy - U[2, 1])) / d
    b = ((U[2, 1] - U[0, 1]) * (gx - U[2, 0]) + (U[0, 0] - U[2, 0]) * (gy - U[2, 1])) / d
    w = np.stack((a, b, 1 - a - b), -1)
    # внутри треугольника или не дальше ~1.5 текселя от него (поля против швов)
    heights = np.array([abs(d) / max(np.linalg.norm(U[(i + 2) % 3] - U[(i + 1) % 3]), 1e-6) for i in range(3)])
    inside = (w * heights >= -1.5).all(-1)
    p = w @ P
    z = p[..., 2]
    s = (p[..., ax] - lo[ax]) / (hi[ax] - lo[ax])
    if sgn < 0: s = 1 - s
    px = x0 + s * (x1 - x0); py = y1 - (z - lo[2]) / (hi[2] - lo[2]) * (y1 - y0)
    H, W = red.shape
    px = np.clip(px - .5, 0, W - 1.001); py = np.clip(py - .5, 0, H - 1.001)
    ix, iy = px.astype(int), py.astype(int); fx, fy = px - ix, py - iy
    v = (red[iy, ix] * (1 - fx) * (1 - fy) + red[iy, ix + 1] * fx * (1 - fy) +
         red[iy + 1, ix] * (1 - fx) * fy + red[iy + 1, ix + 1] * fx * fy)
    v = np.clip((v - .5) * 3 + .5, 0, 1) * inside * ((z >= zmin) & (z <= zmax))
    sub = painted[by0:by1, bx0:bx1]; np.maximum(sub, v, out=sub)

# рисованная штриховка: сохраняем крупные перепады яркости исходной текстуры
lum = c.mean(2); base = np.median(lum[painted > .5]) if (painted > .5).any() else 1
shade = np.clip(1 + (lum - base) * 1.2, .8, 1.2)[..., None]
k = painted[..., None]
T[..., :3] = c * (1 - k) + np.clip(RED * shade, 0, 1) * k
tex.pixels.foreach_set(T.ravel()); tex.pack()
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='AUTO')
print('RESULT painted_px', int((painted > .5).sum()), 'red', [round(float(x), 3) for x in RED], 'z', round(float(zmin), 3), round(float(zmax), 3))
