# Тайловые текстуры уровня 2 (512 px = 4 м, чёткие пиксели, все края сходятся). Лист — pipeline/l2/ref/sheet-01.png, C и D.
#   python blender/l2_tex.py <папка>
import sys, os, math, random
from PIL import Image, ImageDraw
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); N = 512
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); mul = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in c); mix = lambda a, b, k: tuple(int(x + (y - x) * k) for x, y in zip(a, b))
def blob(r, x, y, s, n=7, sy=1.): return [(x + math.cos(i / n * 6.283) * s * r.uniform(.55, 1.1), y + math.sin(i / n * 6.283) * s * sy * r.uniform(.55, 1.1)) for i in range(n)]
class Tile:
    """рисование с переносом через края"""
    def __init__(s, base, seed): s.im = Image.new('RGB', (N, N), hx(base)); s.d = ImageDraw.Draw(s.im); s.r = random.Random(seed); s.base = hx(base)
    def poly(s, p, c):
        for dx in (-N, 0, N):
            for dy in (-N, 0, N):
                q = [(x + dx, y + dy) for x, y in p]
                if max(x for x, _ in q) >= 0 and min(x for x, _ in q) <= N and max(y for _, y in q) >= 0 and min(y for _, y in q) <= N: s.d.polygon(q, fill=c)
    def line(s, p, c, w):
        for dx in (-N, 0, N):
            for dy in (-N, 0, N): s.d.line([(x + dx, y + dy) for x, y in p], fill=c, width=w)
    def mottle(s, n, lo, hi, a, b, box=None):
        for _ in range(n): x, y = (s.r.uniform(0, N), s.r.uniform(0, N)) if not box else (s.r.uniform(box[0], box[2]), s.r.uniform(box[1], box[3])); s.poly(blob(s.r, x, y, s.r.uniform(lo, hi), s.r.choice((5, 6, 7)), s.r.uniform(.5, 1.1)), mul(s.base, s.r.uniform(a, b)))
    def scratch(s, n, hi, dark):
        for _ in range(n): x, y, a, L = s.r.uniform(0, N), s.r.uniform(0, N), s.r.uniform(-.6, .6) + (1.57 if s.r.random() < .3 else 0), s.r.uniform(12, 70); s.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], s.r.choice((hi, hi, dark)), s.r.choice((1, 2)))
    def rivet(s, x, y, rad, c):
        for dx in (-N, 0, N):
            for dy in (-N, 0, N): X, Y = x + dx, y + dy; s.d.ellipse((X - rad + 1, Y - rad + 2, X + rad + 2, Y + rad + 3), fill=mul(c, .42)); s.d.ellipse((X - rad, Y - rad, X + rad, Y + rad), fill=c); s.d.ellipse((X - rad * .7, Y - rad * .8, X + rad * .15, Y), fill=mix(c, (255, 235, 210), .45))
    def panel(s, x0, y0, x1, y1, hi, dark, w=5):
        s.d.rectangle((x0, y0, x1, y1), outline=mul(dark, .6), width=3); s.d.line((x0 + 4, y1 - 4, x0 + 4, y0 + 4, x1 - 4, y0 + 4), fill=hi, width=w); s.d.line((x0 + 4, y1 - 5, x1 - 4, y1 - 5, x1 - 5, y0 + 4), fill=dark, width=w)
    def drip(s, x, y, L, w, c, hi):
        s.poly([(x - w, y), (x + w, y), (x + w * .6, y + L * .5), (x + w * .75, y + L * .9), (x, y + L), (x - w * .75, y + L * .9), (x - w * .55, y + L * .5)], c); s.line([(x - w * .4, y + 3), (x - w * .3, y + L * .8)], hi, max(1, int(w * .35)))
    def save(s, n): s.im.quantize(160, dither=Image.Dither.NONE).save(os.path.join(OUT, n + '.png'), optimize=True); print(n, os.path.getsize(os.path.join(OUT, n + '.png')) // 1024, 'КБ')
def copper(n, base, hi, dark, riv, seed, kind=0):
    t = Tile(base, seed); t.mottle(150, 10, 60, .84, 1.14); t.scratch(70, mix(hx(base), hx(hi), .55), mul(hx(base), .6))
    P = [(0, 0, 255, 255), (256, 0, 511, 127), (256, 128, 511, 255), (0, 256, 127, 511), (128, 256, 511, 511)] if not kind else [(0, 0, 255, 169), (256, 0, 511, 169), (-128, 170, 127, 340), (128, 170, 383, 340), (384, 170, 639, 340), (0, 341, 255, 511), (256, 341, 511, 511)]
    for x0, y0, x1, y1 in P:
        k = t.r.uniform(.90, 1.08); t.mottle(10, 14, 44, .82 * k, 1.12 * k, (max(0, x0) + 10, y0 + 10, min(511, x1) - 10, y1 - 10)); t.panel(x0, y0, x1, y1, hx(hi), hx(dark), 4)
        for x in range(int(x0 + 20), int(x1 - 8), 36 if (x1 - x0) > 150 else 44): t.rivet(x, y0 + 17, 5, hx(riv)); t.rivet(x, y1 - 17, 5, hx(riv))
        for y in range(int(y0 + 50), int(y1 - 34), 42): t.rivet(x0 + 17, y, 5, hx(riv)); t.rivet(x1 - 17, y, 5, hx(riv))
        for _ in range(3): x = t.r.uniform(x0 + 24, x1 - 24); t.drip(x, y0 + 24, t.r.uniform(30, 90), t.r.uniform(3, 7), mul(hx(base), .66), mul(hx(base), .8))
        for _ in range(3): p = blob(t.r, t.r.uniform(x0 + 20, x1 - 20), t.r.uniform(y0 + 20, y1 - 20), t.r.uniform(6, 15), 7); t.poly([(a + 2, b + 2) for a, b in p], hx(dark)); t.poly(p, mix(hx(base), hx('#3c5a50'), .5))
    t.save(n)
copper('cop', '#7a2f25', '#b4573e', '#3e130f', '#a0553c', 1); copper('tnk', '#8a3d22', '#cc7440', '#431a0c', '#b8703c', 2, 1)
# плитка с карамельными потёками
t = Tile('#6b5844', 3)
for j in range(8):
    for i in range(8):
        x, y = i * 64, j * 64; c = mix(hx('#d8c6a0'), hx('#b9a27a'), t.r.random() * .8); c = mul(c, t.r.uniform(.86, 1.02)); t.d.rectangle((x + 3, y + 3, x + 60, y + 60), fill=c); t.d.line((x + 4, y + 58, x + 4, y + 4, x + 58, y + 4), fill=mul(c, 1.14), width=3); t.d.line((x + 6, y + 59, x + 59, y + 59, x + 59, y + 6), fill=mul(c, .72), width=3)
        for _ in range(3): t.d.polygon(blob(t.r, x + t.r.uniform(14, 50), y + t.r.uniform(14, 50), t.r.uniform(4, 12), 6), fill=mul(c, t.r.uniform(.9, 1.07)))
        if t.r.random() < .16: a, b = x + t.r.uniform(8, 56), y + 6; p = [(a, b)] + [(a + t.r.uniform(-16, 16), b + k * 13) for k in range(1, 5)]; t.d.line(p, fill=mul(c, .5), width=2)
        if t.r.random() < .10: t.d.polygon([(x + 3, y + 3), (x + t.r.uniform(16, 30), y + 3), (x + 3, y + t.r.uniform(16, 30))], fill=hx('#7a5f44'))
for _ in range(4): x = t.r.uniform(0, N); y = t.r.choice(range(8)) * 64 + 2; w = t.r.uniform(6, 15); L = t.r.uniform(60, 210); t.poly(blob(t.r, x, y, w * 2.4, 8, .5), hx('#a35a14')); t.drip(x, y, L, w, hx('#b56a18'), hx('#eaa848')); t.drip(x + w * 2, y, L * .45, w * .6, hx('#a35a14'), hx('#d8943a'))
t.save('tile')
# светлая сталь пола
t = Tile('#8d867f', 4); t.mottle(170, 8, 46, .90, 1.10); t.scratch(130, hx('#b8b0a6'), hx('#625c56'))
for x0, y0, x1, y1 in ((0, 0, 255, 255), (256, 0, 511, 255), (0, 256, 511, 383), (0, 384, 255, 511), (256, 384, 511, 511)):
    t.panel(x0, y0, x1, y1, hx('#aaa298'), hx('#5c554f'), 3)
    for x in (x0 + 18, x1 - 18):
        for y in (y0 + 18, y1 - 18): t.rivet(x, y, 5, hx('#a39b91'))
    t.mottle(5, 10, 34, .84, 1.06, (x0 + 24, y0 + 24, x1 - 24, y1 - 24))
for _ in range(7): t.poly(blob(t.r, t.r.uniform(0, N), t.r.uniform(0, N), t.r.uniform(8, 26), 8, .7), hx('#7c5a3a'))
t.save('stl')
# решётка
t = Tile('#14161a', 5)
for k in range(-N, N, 32): t.line([(k, 0), (k + N, N)], hx('#5a636a'), 6); t.line([(k, N), (k + N, 0)], hx('#5a636a'), 6); t.line([(k - 1, -2), (k + N - 1, N - 2)], hx('#8e989f'), 2); t.line([(k - 1, N - 2), (k + N - 1, -2)], hx('#828c93'), 2)
for k in range(0, N, 128): t.d.rectangle((k - 4, 0, k + 5, N), fill=hx('#474f56')); t.d.rectangle((0, k - 4, N, k + 5), fill=hx('#474f56')); t.d.line((k - 4, 0, k - 4, N), fill=hx('#98a2a8'), width=2); t.d.line((0, k - 4, N, k - 4), fill=hx('#98a2a8'), width=2); t.d.line((k + 5, 0, k + 5, N), fill=hx('#23272b'), width=2)
for x in range(0, N, 128):
    for y in range(0, N, 128): t.rivet(x, y, 8, hx('#7c868d'))
t.save('grt')
# топочный кирпич
t = Tile('#1c1110', 6)
for j in range(16):
    for i in range(-1, 9):
        x, y = i * 64 + (32 if j % 2 else 0), j * 32; c = mix(hx('#5a2c22'), hx('#3a1d1a'), random.Random(j * 31 + (i % 8) * 7).random()); c = mul(c, random.Random(j * 17 + (i % 8) * 5 + 3).uniform(.8, 1.2)); t.d.rectangle((x + 2, y + 2, x + 61, y + 29), fill=c); t.d.line((x + 2, y + 28, x + 2, y + 2, x + 60, y + 2), fill=mul(c, 1.5), width=2); t.d.line((x + 4, y + 29, x + 61, y + 29, x + 61, y + 4), fill=mul(c, .55), width=2)
        q = random.Random(j * 13 + (i % 8) * 29)
        for _ in range(2): t.d.polygon(blob(q, x + q.uniform(12, 52), y + q.uniform(8, 24), q.uniform(3, 8), 6), fill=mul(c, q.uniform(.8, 1.25)))
for _ in range(9): t.poly(blob(t.r, t.r.uniform(0, N), t.r.uniform(0, N), t.r.uniform(14, 40), 9, .6), hx('#1a100f'))
t.save('brk')
# потолок: кессоны
t = Tile('#2a1714', 7); t.mottle(90, 10, 50, .8, 1.25)
for x0, y0 in ((0, 0), (256, 0), (0, 256), (256, 256)): t.d.rectangle((x0 + 26, y0 + 26, x0 + 229, y0 + 229), fill=hx('#1c0f0e')); t.d.line((x0 + 26, y0 + 229, x0 + 26, y0 + 26, x0 + 229, y0 + 26), fill=hx('#100808'), width=6); t.d.line((x0 + 30, y0 + 229, x0 + 229, y0 + 229, x0 + 229, y0 + 30), fill=hx('#573026'), width=5)
for x0, y0 in ((0, 0), (256, 0), (0, 256), (256, 256)):
    t.mottle(10, 10, 40, .5, .95, (x0 + 50, y0 + 50, x0 + 200, y0 + 200)); t.d.polygon([(x0 + 128, y0 + 60), (x0 + 196, y0 + 128), (x0 + 128, y0 + 196), (x0 + 60, y0 + 128)], outline=hx('#6e3c2a'))
    for x in (x0, x0 + 13): t.rivet(x0, y0, 9, hx('#7a4630'))
    for k in range(1, 4): t.rivet(x0 + k * 64, y0 + 1, 5, hx('#6a3c2a')); t.rivet(x0 + 1, y0 + k * 64, 5, hx('#6a3c2a'))
t.save('cei')
# дно: тёмный бетон в сиропе
t = Tile('#2c1a10', 8); t.mottle(160, 10, 60, .7, 1.35); t.scratch(50, hx('#4a2e1c'), hx('#180c06'))
for k in (0, 256): t.d.rectangle((0, k - 2, N, k + 2), fill=hx('#140a05')); t.d.rectangle((k - 2, 0, k + 2, N), fill=hx('#140a05'))
for _ in range(16): x, y, s = t.r.uniform(0, N), t.r.uniform(0, N), t.r.uniform(8, 34); t.poly(blob(t.r, x, y, s, 9, .7), hx('#6a3208')); t.poly(blob(t.r, x - s * .15, y - s * .15, s * .55, 8, .6), hx('#94500e'))
t.save('pit')
# карамельная корка
t = Tile('#b8640f', 9)
for _ in range(190): t.poly(blob(t.r, t.r.uniform(0, N), t.r.uniform(0, N), t.r.uniform(18, 70), t.r.choice((3, 4, 5))), mix(hx('#b8640f'), t.r.choice((hx('#f0a43a'), hx('#7a3606'), hx('#7a3606'))), t.r.uniform(.1, .5)))
t.scratch(60, hx('#ffc870'), hx('#6a2e06'))
for _ in range(40): x, y, s = t.r.uniform(0, N), t.r.uniform(0, N), t.r.uniform(3, 9); t.poly(blob(t.r, x, y, s, 8), hx('#8a420a')); t.poly(blob(t.r, x - s * .2, y - s * .2, s * .5, 6), hx('#ffcf80'))
t.save('crt')
# ступени: светлая сталь с бронзовым краем каждые 0,8 м
t = Tile('#9a938b', 10); t.mottle(120, 8, 40, .88, 1.1); t.scratch(120, hx('#c0b8ae'), hx('#6e6760'))
for k in range(0, N, 64):
    for q in range(0, N, 32): t.line([(q + 4, k + 12), (q + 22, k + 30)], hx('#7c766f'), 4); t.line([(q + 3, k + 11), (q + 21, k + 29)], hx('#b8b1a8'), 2)
for k in range(0, N, 128): t.d.rectangle((0, k - 5, N, k + 5), fill=hx('#b98a30')); t.d.line((0, k - 5, N, k - 5), fill=hx('#f0cc70'), width=2); t.d.line((0, k + 5, N, k + 5), fill=hx('#6a4a14'), width=2)
t.save('stp')
im = Image.new('RGB', (5 * 400, 800))
for i, n in enumerate(('cop', 'tnk', 'tile', 'stl', 'grt', 'brk', 'cei', 'pit', 'crt', 'stp')): q = Image.open(os.path.join(OUT, n + '.png')).convert('RGB'); w = Image.new('RGB', (1024, 1024)); [w.paste(q, (a * 512, b * 512)) for a in (0, 1) for b in (0, 1)]; im.paste(w.crop((100, 100, 900, 900)).resize((396, 396), Image.NEAREST), (i % 5 * 400, i // 5 * 400))
im.save(os.path.join(OUT, 'sheet.jpg'), quality=88)
