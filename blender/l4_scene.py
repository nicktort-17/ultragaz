# Уровень 4 (остров) для просмотра в Blender: карта dev/parts/l4_map.json в полях vibe_view.py. Рельеф и воду добавляет isle_view.py.
#   python blender/l4_scene.py → %TEMP%/ug_mob/l4_scene.json;  вид: VIBE_ID=l4 VIBE_SCENE=<json> blender -b <ug_mob>/l4kit.blend -P blender/isle_view.py -- <ug_mob> [виды]
import json, math, os
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts', 'l4_map.json'), encoding='utf8')); TX = dict(conc2='conc'); Q = []
def q(x, y, z, w, h, ry, t, full=0, flat=0, ru=1, rv=1, md='', u0=0, v0=0): Q.append([x, y, z, w, h, ry, t, full, flat, ru, rv, md, u0, v0])
cv = lambda b: [*b[:6], TX.get(b[6], b[6]), '', b[7]]
B = [cv(b) for b in S['boxes'] if b[6] or b[1] + b[4] < 20]; D = [cv(b) for b in S['deco']]; C = []
B.append([0, -.05, 63.5, 5.2, .25, 73, 'plank', '', 2])      # причал
for t, x, y, z, w, h, ry, u, v in S['planes']:
    if t != 'GLASS': q(x + math.sin(ry) * .03, y, z + math.cos(ry) * .03, w, h, ry, t, 0, 0, u, v)
for n, x, z, w, y in S.get('marks', []): q(x, y + .03, z, w, w, 0, n, 0, 1, 1, 1, 'alpha')
P = S['props'] + [p for p in S['veg'] if abs(p[1]) < 60] + [['coco', x, y, z, 0, 1] for x, y, z in S['coco']] + [['cap', x, y + .9, z, 1, 1] for x, y, z in S['secrets']]
for x, y, z, r, h in S['flames']: P.append(['flame', x, y, z, 0, [r * 2, h, r * 2]])
for p in S['pads']:
    if p[6] == 'pad': C.append([p[0], p[1] + .08, p[2], 1.25, 1.35, .16, 'y', 'FLAT:#e8b040', 1, 1, None, 0]); q(p[0], p[1] + .17, p[2], 2.2, 2.2, 0, 'FLAT:#5fe0c8', 1, 1, 1, 1, 'disc')
    else: P.append([p[6], p[0], p[1], p[2], .4, 1])
for a, b in S['zips']:
    L = math.dist(a, b); n = int(L / 1.5)
    for i in range(n): t = (i + .5) / n; D.append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, .07, .07, max(.07, abs(b[2] - a[2]) / n), 'FLAT:#f0c040', '', 2])
for x, y, z, w, h in ((0, .2, 38, 6, 3.3), (0, 1.25, -1, 6, 3.4), (0, 4, -50.9, 6, 2.6), (0, 9, -103.4, 6, 3.2), (0, 9.5, -138.7, 6, 4.2)): D.append([x, y, z, w, h, .3, 'dwood', '', 2])
for x, y, z, w, h, pw, pd, m in ((0, 4, -50.9, 6, 2.6, .8, .9, 'stucco'), (0, 9, -103.4, 6, 3.2, 3.65, 1.2, 'stone'), (0, 9.5, -138.7, 6, 4.2, .9, 1.2, 'stone')):
    for s in (-1, 1): D.append([s * (w / 2 + pw / 2), y, z, pw, h + .8, pd, m, '', 2])
    D.append([0, y + h, z, w + 2 * pw, .8, pd, m, '', 2])
V = dict(p1=((0, 3.2, 62), (0, 3.6, 10)), p2=((0, 1.9, 34), (0, 4.5, 0)), p3=((25.8, 8.7, 6.2), (-6, 1, 24)), p4=((-25, 5.1, 4), (4, 2, 14)), p5=((12, 2.6, 24), (-14, 3.5, 4)), p6=((-6, 2.2, 15), (22, 4.5, 3)), p7=((34, 10, 52), (-4, 2, 6)),
    j1=((0, 3, -4.4), (0, 3.4, -30)), j2=((-10.2, 7.7, -12), (6, 3.6, -32)), j3=((6.5, 2.8, -14), (-12, 3, -26)), j4=((0, 2.7, -46), (0, 5, -16)), j5=((-5, 2.4, -20.6), (-19, 1.6, -21)), j6=((10.2, 7.7, -39), (-8, 3, -24)),
    v1=((0, 5.7, -53.6), (-4, 6, -90)), v2=((-24.6, 14, -86), (10, 3, -74)), v3=((18.8, 6.7, -69.6), (-14, 7, -82)), v4=((-16.6, 5.9, -68), (-25, 5.4, -86)), v5=((22, 9.5, -62), (-6, 5.5, -90)), v6=((4, 5.8, -96), (24, 7, -90)), v7=((-30, 6, -56), (-8, 7, -86)), v8=((14.6, 5.7, -55), (4, 6, -80)),
    t1=((0, 10.7, -106), (0, 12, -145)), t2=((-18, 11.4, -134), (6, 10, -114)), t3=((20, 12, -110), (-6, 12, -146)), a1=((-52, 34, 62), (2, 2, -30)), a2=((60, 40, -40), (-6, 4, -100)))
E = dict(boxes=B, deco=D, cyl=C, quad=Q, props=P, signs=[], lights=S['lights'], hang=[], pads=[], vents=[], valves=[], rafts=[], pools=[], secrets=[], falls=[], ports=[], tank=dict(x=0, z=-900, r=2, h=2, gaps=[]), mapB=[-62, 62, -175, 104], sun=[-.42, .78, .46], sky=[[-.1, '#8cdcff'], [.03, '#8cdcff'], [.3, '#3c9cf0'], [.8, '#1460e0']], views=V, ponds=S['ponds'])
json.dump(E, open(os.path.join(os.environ['TEMP'], 'ug_mob', 'l4_scene.json'), 'w'))
