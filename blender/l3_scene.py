# Уровень 3 (яхта) для просмотра в Blender: карта dev/parts/l3_map.json + корпус, палуба и фальшборт (как в beer_world.js).
#   python blender/l3_scene.py → %TEMP%/ug_mob/l3_scene.json;  вид: VIBE_ID=l3 VIBE_SCENE=<json> blender -b <ug_mob>/l3kit.blend -P blender/sea_view.py -- <ug_mob> [виды]
import json, math, os
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts', 'l3_map.json'), encoding='utf8')); TX = dict(teakB='teak', parqB='parq', stw='teak', sup='sup1', door='doorp'); Q = []
def q(x, y, z, w, h, ry, t, full=0, flat=0, ru=1, rv=1, md='', u0=0, v0=0): Q.append([x, y, z, w, h, ry, t, full, flat, ru, rv, md, u0, v0])
cv = lambda b: [*b[:6], TX.get(b[6], b[6]), '', b[7]]
B, D, C = [cv(b) for b in S['boxes']], [cv(b) for b in S['deco']], []
hw = lambda z: -1 if z > 57.6 or z < -96 else 13 if z <= 30 else max(.04, 13 - (z - 30) * .42 - ((z - 30) / 28) ** 3 * 1.4)
def deck(x0, x1, z0, z1): q((x0 + x1) / 2, .005, (z0 + z1) / 2, x1 - x0, z1 - z0, 0, 'teak', 0, 1, (x1 - x0) / 6, (z1 - z0) / 6, '', x0 / 6, -z1 / 6)
deck(-13, 13, -96, -80); deck(-13, 13, -70, -40); deck(-13, 13, -40, -5); deck(-13, 13, -5, 30); deck(-13, -3.6, -80, -70); deck(3.6, 13, -80, -70)
z = 30
while z < 57: w = hw(z + .5); deck(-w, w, z, z + 1); z += 1
PT = [(13, z) for z in range(-96, 31, 6)] + [(hw(z), z) for z in range(32, 58, 2)]
for (x0, z0), (x1, z1) in zip(PT, PT[1:]):
    L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(x1 - x0, z1 - z0)
    for s in (-1, 1):
        ry = s * (math.pi / 2) + (a if s > 0 else -a); cx, cz = s * (x0 + x1) / 2, (z0 + z1) / 2; q(cx, -3, cz, L, 6, ry, 'hull1', 0, 0, L / 16, 1, '', -z0 / 16 if s > 0 else z0 / 16); q(cx - s * .12, .51, cz, L, 1.02, ry + math.pi, 'bulw', 0, 0, L / 6, 1); q(cx - s * .1, .51, cz, L, 1.02, ry, 'bulw', 0, 0, L / 6, 1)
        n = max(1, round(L / 1.0))
        for i in range(n): k = (i + .5) / n; D.append([s * (x0 + (x1 - x0) * k) - s * .12, 1.0, z0 + (z1 - z0) * k, .3 + abs(x1 - x0) / n, .06, (z1 - z0) / n, 'teak', '', 6])
for x in range(-12, 13, 6): q(x, .51, -95.9, 6, 1.02, 0, 'bulw'); q(x, -3, -96, 6, 6, math.pi, 'hull1', 0, 0, 6 / 16, 1)
for x, z, w, d, vx, vz, bt in S['belts']: B.append([x, 0, z, w, .5, d, 'frm', '', 2]); q(x, .505, z, w, d, 0, 'beltx' if vx else 'beltz', 0, 1, w / 2, d / 2); D += [[x + s * (w / 2 + .07), .44, z, .14, .16, d, 'machy', '', 2] for s in (-1, 1)]
for n, x, z, w, *h in S['marks']: q(x, .045 if n == 'RUG' else .03, z, w, h[0] if h else w, 0, 'rug1' if n == 'RUG' else n, 0, 1, 1, 1, '' if n == 'RUG' else 'alpha')
for t, x, y, z, w, h, ry, u, v in S['planes']:
    if t == 'GLASS': continue
    q(x, y, z, w, h, ry, t, 1 if t == 'winf' else 0, 0, u, v)
for x, y, z, ry in S['ports']: q(x, y, z, .9, .9, ry, 'd_port', 1, 0, 1, 1, 'alpha')
for s, x, y, z, w, h, o, k in []: pass
P = S['props'] + [['keg', x, 0, z, (x * 7 + z) % 6, 1] for x, z in S['kegs']] + [['lounger', x, 0, z, .08 * s, 1] for x, z, s in S['chairs']] + [['cap', x, y + .9, z, 1, 1] for x, y, z in S['secrets']] + [['ringbox', s * 12.7, 1.15, z, -s * math.pi / 2, .9] for z, s in S['rings']]
if S.get('beerpool'): x0, x1, z0, z1, y = S['beerpool']; q((x0 + x1) / 2, y, (z0 + z1) / 2, x1 - x0, z1 - z0, 0, 'beert', 1, 1, 2, 2)
for x, z, w, d in ((0, -80.25, 7.9, .5), (0, -69.75, 7.9, .5), (-3.85, -75, .5, 10), (3.85, -75, .5, 10)): D.append([x, 0.005, z, w, .05, d, 'hz', '', 4])
for s in (-1, 1): D.append([s * 1.8, -.12, -75, 3.56, .13, 10, 'frm', '', 2])
for p in S['pads']: C.append([p[0], p[1] + .08, p[2], 1.25, 1.35, .16, 'y', 'FLAT:#e8b040', 1, 1, None, 0]); q(p[0], p[1] + .17, p[2], 2.2, 2.2, 0, 'FLAT:#5fe0c8', 1, 1, 1, 1, 'disc')
V = dict(a1=((0, 2, 54), (0, 5, 20)), a2=((0, 1.7, 26), (0, 3.4, 6)), a3=((9, 6.1, 4.4), (-3, 2, 22)), a4=((0, 1.7, -.4), (0, 3, -26)), a5=((10.6, 5.3, -4), (-5, 1.5, -22)), a6=((0, 1.7, -28.6), (0, 3.4, -50)), a7=((-10.8, 6.1, -47.5), (3, 2, -34)), a8=((0, 1.7, -57.6), (0, 1.4, -90)), a9=((-11.6, 5.1, -92), (2, 1, -66)), b1=((-34, 4.5, 34), (0, 2, -4)), b2=((30, 2, -84), (0, 3, -40)), b3=((12.4, 3, 44), (30, -5, 20)), b4=((0, 3.4, -94.6), (0, -6, -125)), b5=((-24, -1.6, -20), (-50, -4, -70)), b6=((0, 6, 66), (0, 1, 44)))
E = dict(boxes=B, deco=D, cyl=C, quad=Q, props=P, signs=[], lights=S['lights'] + [[x, 3, z, 0xffc070, .25, 8] for x in (-12, 12) for z in (6, 12, 18, 24)], hang=[], pads=[], vents=[], valves=[], rafts=[], pools=[], secrets=[], falls=[], ports=[], tank=dict(x=0, z=-900, r=2, h=2, gaps=[]), mapB=[-17, 17, -100, 60], sun=[.32, .33, -.94], sky=[[-.1, '#ff8c6c'], [.02, '#ff8c5c'], [.2, '#c8508c'], [.7, '#341468']], views=V)
json.dump(E, open(os.path.join(os.environ['TEMP'], 'ug_mob', 'l3_scene.json'), 'w'))
