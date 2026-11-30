# Уровень 5 (биржа) для просмотра в Blender: карта dev/parts/l5_map.json в полях vibe_view.py (столбы, табло, бегущие строки, трубы — упрощённо).
#   python blender/l5_scene.py → %TEMP%/ug_mob/l5_scene.json;  вид: VIBE_ID=l5 VIBE_SCENE=<json> blender -b <ug_mob>/l5kit.blend -P blender/vibe_view.py -- <ug_mob> [виды]
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts')); from l5_gen import spline
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dev', 'parts', 'l5_map.json'), encoding='utf8')); F = 6; RD = os.path.join(os.environ['TEMP'], 'ug_mob', 'retro'); Q = []
TX = dict(flo='exflo', mar='exmar', cei='exceil', pan='expan', carp='excarp', mal='exmal', safe='exsafe', gold='FLAT:#d89c38', blk='FLAT:#14141c', neonG='FLAT:#2bff84')
for k, up in (('xscg', 1), ('xscr', 0)):      # картинки табло и строк для просмотра
    r = random.Random(5 + up); im = Image.new('RGB', (256, 160), (4, 8, 12)); d = ImageDraw.Draw(im); [d.line((x, 0, x, 160), fill=(20, 40, 40)) for x in range(0, 256, 32)]; [d.line((0, y, 256, y), fill=(20, 40, 40)) for y in range(0, 160, 32)]; y = 125 if up else 38
    for x in range(12, 248, 16): y2 = min(142, max(18, y + (r.uniform(-18, 8) if up else r.uniform(-8, 18)))); c = (43, 255, 132) if y2 < y else (255, 42, 58); d.rectangle((x, min(y, y2), x + 10, max(y, y2) + 3), fill=c); d.line((x + 5, min(y, y2) - 8, x + 5, max(y, y2) + 8), fill=c, width=2); y = y2
    im.save(os.path.join(RD, k + '.png'))
im = Image.new('RGB', (512, 32), (5, 5, 8)); d = ImageDraw.Draw(im); ft = ImageFont.truetype('impact.ttf', 26); x = 6
for t, c in (('ГАЗ −38%', (224, 66, 76)), ('СИРОП +4%', (42, 216, 120)), ('КОЛА −99%', (224, 66, 76)), ('ПОКУПАЙ', (42, 216, 120)), ('ПИВО −66%', (224, 66, 76))): d.text((x, 1), t, font=ft, fill=c); x += d.textlength(t, font=ft) + 16
im.save(os.path.join(RD, 'xled.png'))
def q(x, y, z, w, h, ry, t, full=0, flat=0, ru=1, rv=1, md='', u0=0, v0=0): Q.append([x, y, z, w, h, ry, t, full, flat, ru, rv, md, u0, v0])
cv = lambda b: [*b[:6], TX.get(b[6], b[6]), '', b[7]]
B, D, C = [cv(b) for b in S['boxes']], [cv(b) for b in S['deco']], []
for rm, x, z, w, d, tier, *_ in S['cols']:
    y = F + (tier - 2) * 1.8; B.append([x, y - 16, z, w - .08, 16, d - .08, 'exside', '', 16]); q(x, y + .01, z, w - .1, d - .1, 0, 'extop', 0, 1, w / 4, d / 4); c = 'FLAT:#2bff84' if tier > 2 else 'FLAT:#ff2a3a' if tier < 2 else 'FLAT:#ffb52a'
    for s in (-1, 1): q(x, y + .03, z + s * (d / 2 - .13), w - .1, .14, 0, c, 1, 1); q(x + s * (w / 2 - .13), y + .03, z, .14, d - .1, 0, c, 1, 1); q(x, y - .06, z + s * (d / 2 + .0), w - .1, .14, 0 if s > 0 else math.pi, c, 1); q(x + s * (w / 2), y - .06, z, d - .1, .14, s * math.pi / 2, c, 1)
for t, x, y, z, w, h, ry, u, v in S['planes']:
    if t != 'GLASS': q(x + math.sin(ry) * .03, y, z + math.cos(ry) * .03, w, h, ry, t, 1 if t == 'exwin' else 0, 0, u, v)
for x, y, z, ry, w, h, k in S['screens']: q(x, y, z, w, h, ry, 'xscr' if k % 2 else 'xscg', 1)
for x, y, z, ry, w, h, t, sp in S['leds']: q(x, y, z, w, h, ry, 'xled', 1, 0, w / (h * 16), 1)
for x, z, w, d, vx, vz, y in S['belts']: q(x, y + .03, z, w, d, 0, 'xled', 0, 1, max(1, w / 16), max(1, d / 4)); [D.append([x + sx * (w / 2 + .07) * (1 if vz else 0), y - .02, z + sx * (d / 2 + .07) * (1 if vx else 0), .14 if vz else w, .12, d if vz else .14, TX['gold'], '', 2]) for sx in (-1, 1)]
P = S['props'] + [['bond', x, y + 1.2, z, .4, 1] for x, y, z in S['secrets']]
for x, y, z, top in S['ingots']: P.append(['ingot', x, y, z, .2, 1]); P += [['ilink', x, y + .7 + k, z, 0, 1] for k in range(int(top - y - 1.4))]
for t in S['tubes']:
    pt = spline(t['p'], 30)
    for i in range(1, 30, 2): d = pt[i + 1] - pt[i - 1]; P.append(['tring', *map(float, pt[i]), 0, 1, list(map(float, d))])
    d = pt[-1] - pt[-2]; P.append(['texit', *map(float, pt[-1]), 0, 1, list(map(float, d))])
for n in ('gong',): pass
for x, y, z, ry, rm, ls in S['gongs']: q(x + math.sin(ry) * .2, y, z + math.cos(ry) * .2, 2.8, 2.8, ry, 'FLAT:#ffb52a', 1) if 0 else C.append([x, y, z, 1.45, 1.45, .2, 'z' if abs(math.cos(ry)) > .5 else 'x', 'FLAT:#e8b040', 1, 1, None, 0])
q(0, F - .03, -156, 40, 40, 0, 'FLAT:#145c3c', 1, 1); q(0, -28, 10, 44, 48, 0, 'exgrid', 1, 1, 11, 12); q(0, -28, -62, 52, 36, 0, 'exgrid', 1, 1, 13, 9); C.append([-44, 0, -24, 9, 9, 60, 'y', 'FLAT:#1c7c4c', 1, 1, None, 0])
for x, y, z, w, h in ((0, F + 3.6, 34.5, 6, 4.4), (0, F, -14.5, 6, 5), (0, F, -92.5, 6, 5)): D.append([x, y, z, w, h, .3, 'exmal', '', 4])
E = dict(boxes=B, deco=D, cyl=C, quad=Q, props=P, signs=[], lights=S['lights'], hang=[], pads=[], vents=[], valves=[], rafts=[], pools=[], secrets=[], falls=[], ports=[], tank=dict(x=0, z=-900, r=2, h=2, gaps=[]), mapB=[-48, 48, -202, 70],
    views=dict(t1=((0, 37.7, 65), (0, 41, 34)), t2=((-11, 38, 37), (8, 40, 60)), e1=((0, 7.7, 48), (0, 10, 34)), h1=((0, 11.3, 32), (0, 12, 0)), h2=((-14, 7.7, 26), (12, 12, -6)), h3=((19.4, 16.7, 14), (-10, 8, 4)), h4=((0, 7.7, -8), (0, 14, 34)), h5=((-19, 11.3, -2), (4, 8, 20)), q1=((0, 10.8, -17), (-6, 8, -28)), q2=((2, 7.7, -30), (-12, 6, -22)),
        p1=((0, 7.7, -33.5), (0, 12, -80)), p2=((-24, 17.4, -58), (12, 8, -74)), p3=((22, 11.3, -50), (-14, 10, -76)), p4=((-18, 7.7, -90), (10, 14, -50)), l1=((0, 7.7, -94), (0, 9, -112)), v1=((0, 7.7, -114), (0, 14, -170)), v2=((-38, 7.7, -192), (20, 12, -130)), v3=((24, 22, -148), (-20, 8, -170)), v4=((36, 7.7, -126), (40, 10, -118))))
json.dump(E, open(os.path.join(os.environ['TEMP'], 'ug_mob', 'l5_scene.json'), 'w'))
