# Уровень 1 для просмотра в Blender: коробки, цилиндры, плоскости — по buildL1/l1Walls/addPress/buildCarousel из story.js (править вместе с ними).
#   python blender/l1_scene.py → %TEMP%/ug_mob/l1_scene.json;  вид: VIBE_ID=l1 VIBE_SCENE=<json> blender ... -P blender/vibe_view.py
import json, math, os, sys
B, D, C, Q = [], [], [], []
def b(x, y, z, w, h, d, t, s=4): B.append([x, y, z, w, h, d, t, '', s])
def k(x, y, z, w, h, d, t, s=4): D.append([x, y, z, w, h, d, t, '', s])
def cyl(x, y, z, r0, r1, h, ax, t, ru, rv, tint=None, cap=0): C.append([x, y, z, r0, r1, h, ax, t, ru, rv, tint, cap])
def wx(z, x0, x1, H): b((x0 - 3) / 2, 0, z, -3 - x0, H, 1, 'ribs'); b(0, 5, z, 6, H - 5, 1, 'ribs'); b((x1 + 3) / 2, 0, z, x1 - 3, H, 1, 'ribs')
def room(x0, x1, z0, z1, H): cx, cz, W, L = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; b(cx, -1, cz, W + 2, 1, L + 2, 'conc'); b(cx, H, cz, W + 2, 1, L + 2, 'ceil', 6); wx(z1 + .5, x0 - 1, x1 + 1, H); wx(z0 - .5, x0 - 1, x1 + 1, H); b(x0 - .5, 0, cz, 1, H, L, 'ribs'); b(x1 + .5, 0, cz, 1, H, L, 'ribs')
def cor(z0, z1): L = z1 - z0; c = (z0 + z1) / 2; b(0, -1, c, 7, 1, L, 'conc'); b(0, 7, c, 9, 1, L, 'ceil', 6); b(-4, 0, c, 1, 8, L, 'ribs'); b(4, 0, c, 1, 8, L, 'ribs')
def win(x, y, z, ry):
    s, c = math.sin(ry), math.cos(ry); Q.append([x, y, z, 5, 3.6, ry, 'winf', 1, 0])
    for u, v, w, h, t in ((0, 1.88, 5.3, .2, .16), (-2.58, 0, .2, 3.6, .16), (2.58, 0, .2, 3.6, .16), (0, -1.92, 5.5, .24, .4)): k(x + c * u + s * t * .45, y + v - h / 2, z - s * u + c * t * .45, w if abs(c) > .5 else t, h, t if abs(c) > .5 else w, 'frm', 2)
room(-20, 20, -18, 22, 13); cor(23, 34); cor(-29, -19); room(-14, 14, -76, -30, 14); cor(-87, -77); room(-24, 24, -136, -88, 16); cor(-147, -137)
PZ = [-12, 10, 12, -8, -44, -62, -40, -104, -120, -124]
for x0, x1, z0, z1, H, st in ((-20, 20, -18, 22, 13, 6), (-14, 14, -76, -30, 14, 6), (-24, 24, -136, -88, 16, 8)):
    cz, L, W = (z0 + z1) / 2, z1 - z0, x1 - x0
    for s in (-1, 1):
        x, i = (x0, 1) if s < 0 else (x1, -1); k(x + i * .05, 0, cz, .1, 2, L, 'dado'); k(x + i * .12, 2.08, cz, .07, .07, L - 1, 'neon')
        z = z0 + 4
        while z < z1 - 1:
            if not any(abs(p - z) < 1.9 for p in PZ): k(x + i * .16, 0, z, .3, H, .5, 'frm', 2); k(x + i * .2, 0, z, .42, .5, .62, 'hz'); k(x + i * .2, H - .5, z, .5, .5, .9, 'frm', 2)
            z += 8
        z = z0 + 8
        while z < z1 - 3: win(x + i * .04, 9.3 if H > 15 else 7.4, z, i * math.pi / 2); z += 8
        cyl(x + i * .55, H - 2.4, cz, .2, .2, L, 'z', 'pipe1', 1, round(L / 4), '#d0202c'); cyl(x + i * .6, H - 3, cz, .13, .13, L, 'z', 'pipe1', 1, round(L / 4), '#b8c4cc')
    for z, i in ((z0, 1), (z1, -1)):
        for s in (-1, 1): w = W / 2 - 3; win(s * (W / 4 + 3.2), 9.3 if H > 15 else 7.4, z + i * .04, 0 if i > 0 else math.pi); k(s * (3 + w / 2), 0, z + i * .05, w, 2, .1, 'dado'); k(s * (3.2 + w / 2), 2.08, z + i * .12, w - .6, .07, .07, 'neon')
    z = z0 + st / 2
    while z < z1 - 1: k((x0 + x1) / 2, H - 1.15, z, W, .08, .55, 'frm'); k((x0 + x1) / 2, H - 1.1, z, W, .75, .12, 'lat'); k((x0 + x1) / 2, H - .4, z, W, .08, .55, 'frm'); z += st
    for f in (.3, .7): Q.append([x0 + W * f, H - .02, cz, W * .12, L - 4, 0, 'sky1', 1, -1, 1, round((L - 4) / 5)])
def belt(x, z, w, d, ax): b(x, 0, z, w, .5, d, 'frm', 2); Q.append([x, .505, z, w, d, 0, 'beltx' if ax else 'beltz', 0, 1, w / 2, d / 2]); [k(x, .44, z + s * (d / 2 + .07), w, .16, .14, 'machy', 2) if ax else k(x + s * (w / 2 + .07), .44, z, .14, .16, d, 'machy', 2) for s in (-1, 1)]
belt(0, 9, 30, 3.4, 1); belt(0, -5, 30, 3.4, 1); belt(0, -53, 7.2, 42, 0)
for s in (-1, 1):
    b(s * 16.5, 4.1, 2, 5, .4, 32, 'grt', 2); [b(s * 14.4, 0, z, .5, 4.1, .5, 'frm', 2) for z in (-12, -4, 4, 12)]; k(s * 14.15, 5.5, 2, .08, .08, 32, 'machy', 2); b(s * 12, 4.1, -53, 4, .4, 40, 'grt', 2); [b(s * 10.2, 0, z, .5, 4.1, .5, 'frm', 2) for z in (-38, -48, -58, -68)]; k(s * 9.95, 5.5, -53, .08, .08, 40, 'machy', 2); b(s * 21.5, 5.6, -112, 5, .4, 30, 'grt', 2); k(s * 19.15, 7, -112, .08, .08, 30, 'machy', 2); k(s * 10, 12.4, -53, .5, .5, 44, 'frm', 2)
for x, y, z in ((-7, 0, 17.5), (-4.8, 0, 17.8), (-6, 2, 17.6), (8, 0, -14), (10.2, 0, -14.3), (9, 2, -14.1), (-9, 0, 1.6), (9, 0, 1.6), (9, 2, 1.6), (-8.5, 0, -15.6)): b(x, y, z, 2, 2, 2, 'crate1', 0)
for x, z in ((3.5, 16.5), (-12, -14)): b(x, 0, z, 2.4, 1, 1.6, 'case', 2)
k(0, 11, 2, 40, .7, .9, 'machy', 2)
for x, z in ((-8, -40), (8, -46), (-8, -52), (8, -58), (-8, -64), (8, -70)): b(x, 0, z, 1.6, 2.4, 1.2, 'cab1', 2.4)
for z in (-42, -54, -66): b(0, 5.4, z, 6.8, 1.6, 5.2, 'mach', 2); k(0, 5.35, z, 6.92, .4, 5.32, 'hz'); cyl(0, 8.8, z, .5, .5, 3.8, 'y', 'tank1', 1, 1); cyl(0, 12.2, z, 1.05, 1.05, 3, 'y', 'tank1', 2, .75); [b(s * 4.4, 0, z, 1, 13, 1.4, 'machy', 2) for s in (-1, 1)]; k(0, 12.6, z, 10, 1, 1.6, 'machy', 2)
cx, cz, R = 0, -112, 11; cyl(0, .25, cz, R, R, .5, 'y', 'frm', 8, .25); Q.append([0, .51, cz, 2 * R, 2 * R, 0, 'disc1', 0, 1, 1, 1, 'disc'])
for i in range(8): a = i / 8 * math.tau; x, z = math.sin(a) * 8.4, cz + math.cos(a) * 8.4; cyl(x, 2.5, z, .6, .7, 4, 'y', 'tank1', 1, 1); cyl(x, 4.8, z, .35, .6, .6, 'y', 'frm', 1, .3)
cyl(0, 5, cz, 2.7, 2.7, 8, 'y', 'COLA', 1, 1); [cyl(0, y, cz, 3.1, 3.1, 1, 'y', 'frm', 10, .5) for y in (.5, 9.3)]; cyl(0, 12.8, cz, 1.4, 2.2, 6, 'y', 'frm', 6, 3)
k(0, 9.8, cz, 28, .4, .5, 'machy', 2); k(0, 9.8, cz, .5, .4, 28, 'machy', 2)
for sx in (-1, 1):
    for sz in (-1, 1): cyl(sx * 20.5, 5, cz + sz * 20.5, 3, 3, 10, 'y', 'tank1', 5, 2.5)
MK = [l.split(',') for l in 'd_1,0,2,5.5|d_arr,0,14.6,2.4|d_arr,0,-11.6,2.4|d_arr,0,27,2.4|d_drain,-11.5,6,1.5|d_drain,11.5,-2,1.5|d_haz,-10.5,16.5,3.4|d_haz,10.5,16.5,3.4|d_haz,-10.5,-12.5,3.4|d_haz,10.5,-12.5,3.4|d_2,-8.5,-46,3.6|d_2,8.5,-64,3.6|d_haz,-8.5,-34.5,3.4|d_haz,8.5,-34.5,3.4|d_arr,6,-40,1.9|d_arr,-6,-58,1.9|d_drain,6.2,-52,1.3|d_3,0,-93.5,5.5|d_drain,-16.5,-121,1.8|d_drain,16.5,-103,1.8|d_haz,-15,-112,3.4|d_haz,15,-112,3.4|d_arr,0,-131,2.4'.split('|')]
for n, x, z, w in MK: Q.append([float(x), .014, float(z), float(w), float(w), 0, n, 0, 1, 1, 1, 'alpha'])
Q.append([0, 2.5, -18.1, 6, 5, 0, 'doorp', 0, 0]); Q.append([0, 2.5, -76.1, 6, 5, 0, 'doorp', 0, 0]); Q.append([0, 2.5, -136.1, 6, 5, 0, 'doorp', 0, 0])
O = 0xffd6a0; L = [[-16, 8, 2, 0xffb070, .35, 22], [16, 8, 2, 0xffb070, .35, 22], [-14, 9, -124, 0xff9a60, .35, 26], [14, 9, -100, 0xff9a60, .35, 26], [0, 6.2, 28.5, O, .5, 17], [0, 6.2, -24, O, .5, 16], [0, 6.2, -82, O, .5, 16], [0, 6.2, -142, O, .5, 16]]
for x, z, H in [(a, c, 13) for a, c in ((-8, 14), (8, 14), (-8, -10), (8, -10), (0, 2))] + [(-6 if z % 24 else 6, z, 14) for z in (-36, -48, -60, -72)] + [(a, c, 16) for a, c in ((-13, -98), (13, -98), (-13, -126), (13, -126), (0, -112))]: L.append([x, H - 2.8, z, O, .42, max(16, (H - 2.4) * 2.2)]); cyl(x, H - 2.08, z, .62, .05, .42, 'y', 'frm', 1, .2); cyl(x, H - 1, z, .03, .03, 2, 'y', 'frm', 1, 1)
E = dict(boxes=B, deco=D, cyl=C, quad=Q, props=[], signs=[], lights=L, hang=[], pads=[], vents=[], valves=[], rafts=[], pools=[], secrets=[], falls=[], ports=[], tank=dict(x=0, z=-900, r=2, h=2, gaps=[]), mapB=[-24, 24, -148, 34], views=dict(a1=((0, 1.7, 21), (0, 4, -18)), a2=((-17, 6.2, -12), (8, 2, 16)), a3=((-3, 1.7, -31.5), (1.5, 4.5, -76)), a4=((10, 6.2, -36), (-8, 2, -70)), a5=((0, 1.7, -89), (0, 5, -136)), a6=((21, 7.8, -100), (-10, 2, -126)), a7=((4, 1.7, 8), (9, 1.6, -2)), a8=((4.5, 2.2, -46), (9, 1.5, -52))))
json.dump(E, open(os.path.join(os.environ['TEMP'], 'ug_mob', 'l1_scene.json'), 'w'))
