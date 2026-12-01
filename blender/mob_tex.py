# Рисованный атлас для моделей базовых врагов (обычный Python + PIL, без Blender).
#   python blender/mob_tex.py <папка>  → <модель>_c.png (цвет+альфа), <модель>_mr.png (металл/шероховатость), <модель>.json (раскладка)
# Атлас 2048: материалы — плитки 512×512 (440 — грань, 64 — полоска кромки), снизу декали. Всё с жёсткими краями, без размытия.
import sys, os, json, math, random
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
T, FACE, EDGE, SZ = 512, 440, 64, 2048
F = 'C:/Windows/Fonts/'


def font(n, s):
    for f in (n, 'impact.ttf', 'arialbd.ttf'):
        try: return ImageFont.truetype(F + f, s)
        except OSError: pass
    return ImageFont.load_default()


def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def mul(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def mix(a, b, k): return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def blob(r, x, y, s, n=7, sy=1.0):
    return [(x + math.cos(a) * s * r.uniform(.45, 1), y + math.sin(a) * s * sy * r.uniform(.45, 1)) for a in [i / n * math.tau for i in range(n)]]


def edge_strip(d, r, y0, hi, base, dark):
    """кромка: светлая полоса со сколами"""
    d.rectangle((0, y0, T, y0 + EDGE), fill=hi)
    for _ in range(26):
        x = r.uniform(0, T); d.polygon(blob(r, x, y0 + r.uniform(0, EDGE), r.uniform(5, 18), 6), fill=mix(hi, base, r.uniform(.4, .9)))
    for _ in range(5):
        x = r.uniform(0, T); y = y0 + r.uniform(0, EDGE); d.polygon(blob(r, x, y, r.uniform(4, 13), 6), fill=dark)
    for _ in range(14):
        x = r.uniform(0, T); y = y0 + r.uniform(0, EDGE); d.line((x, y, x + r.uniform(10, 50), y + r.uniform(-4, 4)), fill=mul(hi, 1.12), width=2)


def metal(im, d, r, base, hi, dark, chip, worn=1.0):
    for _ in range(26):                                    # крупные мазки
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(40, 130), 6, r.uniform(.4, 1)), fill=mul(base, r.uniform(.93, 1.06)))
    for _ in range(int(16 * worn)):                        # скользящие царапины
        x, y = r.uniform(0, T), r.uniform(0, FACE); a = r.uniform(-.5, .5) + (math.pi / 2 if r.random() < .25 else 0); L = r.uniform(20, 110)
        d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=mix(base, hi, r.uniform(.5, 1)), width=r.choice((1, 2, 2, 3)))
        d.line((x, y + 3, x + math.cos(a) * L * .8, y + 3 + math.sin(a) * L * .8), fill=mix(base, dark, .6), width=1)
    for _ in range(int(11 * worn)):                        # сколы краски: светлый кант + тёмное нутро
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(5, 17); p = blob(r, x, y, s, 7, r.uniform(.5, 1))
        d.polygon([(a - 2, b - 2) for a, b in p], fill=hi); d.polygon([(a + 2, b + 2) for a, b in p], fill=dark); d.polygon(p, fill=chip)
    for _ in range(int(7 * worn)):                         # потёки
        x, y = r.uniform(0, T), r.uniform(0, FACE * .7); w = r.uniform(3, 8); L = r.uniform(30, 120); d.polygon([(x, y), (x + w, y), (x + w * .6, y + L), (x + w * .3, y + L)], fill=mix(base, dark, .55))


def sugar(im, d, r, base, hi, dark, chip, worn=1.0):
    for y in range(0, FACE, 11):
        for x in range(0, T, 11):
            if r.random() < .55:
                w, h = r.uniform(4, 12), r.uniform(4, 12); d.rectangle((x, y, x + w, y + h), fill=mul(base, r.uniform(.95, 1.04)))
    for _ in range(170):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(2, 4); d.rectangle((x, y, x + s, y + s), fill=r.choice((hi, hi, mix(base, dark, .5))))
    for _ in range(9):                                     # трещины
        x, y = r.uniform(0, T), r.uniform(0, FACE); p = [(x, y)]; a = r.uniform(0, 6.28)
        for _k in range(r.randint(3, 6)): a += r.uniform(-.8, .8); x += math.cos(a) * r.uniform(12, 34); y += math.sin(a) * r.uniform(12, 34); p.append((x, y))
        d.line([(a + 2, b + 2) for a, b in p], fill=hi, width=2); d.line(p, fill=mix(base, dark, .8), width=2)
    for _ in range(12):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(8, 26); p = blob(r, x, y, s, 6); d.polygon([(a - 2, b - 2) for a, b in p], fill=hi); d.polygon(p, fill=mix(base, dark, r.uniform(.2, .4)))


def crystal(im, d, r, base, hi, dark, chip, worn=1.0):
    for _ in range(70):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(20, 80), r.choice((3, 4))), fill=r.choice((base, hi, mix(base, dark, .35), mix(base, dark, .18))))
    for _ in range(26):
        x, y = r.uniform(0, T), r.uniform(0, FACE); a = r.uniform(0, 3.1); L = r.uniform(20, 90); d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=hi, width=2)


def caramel(im, d, r, base, hi, dark, chip, worn=1.0):
    for _ in range(60):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(14, 60); d.polygon(blob(r, x, y, s, 8, 1.7), fill=mix(base, r.choice((hi, dark)), r.uniform(.08, .35)))
    for _ in range(26):
        x, y = r.uniform(0, T), r.uniform(0, FACE); w = r.uniform(4, 9); L = r.uniform(20, 70); d.rounded_rectangle((x, y, x + w, y + L), 4, fill=hi)
    for _ in range(26):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(3, 7); d.ellipse((x - s, y - s, x + s, y + s), fill=dark); d.ellipse((x - s + 1, y - s + 1, x + s - 3, y + s - 3), fill=mix(base, hi, .5))


def hazard(im, d, r, base, hi, dark, chip, worn=1.0):
    d.rectangle((0, 0, T, FACE), fill=base); w = 46
    for k in range(-12, 24):
        x = k * w * 2; d.polygon([(x, 0), (x + w, 0), (x + w - FACE, FACE), (x - FACE, FACE)], fill=dark)
    for _ in range(60):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(3, 12); p = blob(r, x, y, s, 6); d.polygon(p, fill=chip)
    for _ in range(26):
        x, y = r.uniform(0, T), r.uniform(0, FACE); L = r.uniform(20, 90); a = r.uniform(-.6, .6); d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=chip, width=2)


def paint(im, d, r, base, hi, dark, chip, worn=1.0):
    """кожа, краска: крупные мазки, штрихи света и тени, без металла"""
    for _ in range(46):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(26, 90), r.choice((4, 5, 6)), r.uniform(.5, 1.2)), fill=mix(base, r.choice((hi, dark)), r.uniform(.05, .22)))
    for _ in range(int(26 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); a = r.uniform(-.5, .5) + (1.57 if r.random() < .3 else 0); L = r.uniform(14, 60); d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=mix(base, r.choice((hi, dark, dark)), .5), width=r.choice((2, 3, 4)))
    for _ in range(int(8 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); p = blob(r, x, y, r.uniform(5, 13), 6); d.polygon(p, fill=chip)


def cloth(im, d, r, base, hi, dark, chip, worn=1.0):
    """ткань: мазки, складки, стежки"""
    for _ in range(40):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(26, 90), 6, r.uniform(.4, .9)), fill=mix(base, r.choice((hi, dark)), r.uniform(.04, .16)))
    for y in range(0, FACE, 9): d.line((0, y, T, y), fill=mix(base, dark, .10), width=1)
    for _ in range(int(12 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); L = r.uniform(40, 120); a = r.uniform(-.3, .3); d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=mix(base, dark, .5), width=3); d.line((x, y - 4, x + math.cos(a) * L, y - 4 + math.sin(a) * L), fill=mix(base, hi, .5), width=2)
    for _ in range(int(5 * worn)):
        x, y = r.uniform(0, T - 90), r.uniform(0, FACE)
        for k in range(6): d.line((x + k * 14, y, x + k * 14 + 8, y), fill=chip, width=3)


def fur(im, d, r, base, hi, dark, chip, worn=1.0):
    """борода: пряди сверху вниз"""
    for _ in range(150):
        x, y = r.uniform(-20, T), r.uniform(-60, FACE); L = r.uniform(60, 190); w = r.uniform(6, 20); q = r.uniform(-16, 16); d.polygon([(x, y), (x + w, y), (x + w * .6 + q, y + L), (x + w * .4 + q, y + L)], fill=mix(base, r.choice((hi, dark, dark)), r.uniform(.1, .6)))
    for _ in range(40):
        x, y = r.uniform(0, T), r.uniform(0, FACE); L = r.uniform(30, 110); d.line((x, y, x + r.uniform(-10, 10), y + L), fill=r.choice((hi, dark)), width=2)


def wood(im, d, r, base, hi, dark, chip, worn=1.0):
    """доска: волокна вдоль, трещины, сучки"""
    for _ in range(60):
        x = r.uniform(0, T); w = r.uniform(5, 26); d.polygon([(x, 0), (x + w, 0), (x + w + r.uniform(-12, 12), FACE), (x + r.uniform(-12, 12), FACE)], fill=mix(base, r.choice((hi, dark)), r.uniform(.06, .3)))
    for _ in range(46):
        x, y = r.uniform(0, T), r.uniform(0, FACE); L = r.uniform(30, 190); d.line((x, y, x + r.uniform(-8, 8), y + L), fill=mix(base, dark, r.uniform(.5, .9)), width=r.choice((1, 2, 3)))
    for _ in range(9):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(7, 16); d.ellipse((x - s * .6, y - s, x + s * .6, y + s), outline=dark, width=3, fill=mix(base, dark, .35))
    for _ in range(int(14 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(5, 16), 6, 1.8), fill=chip)


def rope(im, d, r, base, hi, dark, chip, worn=1.0):
    for k in range(-14, 34):
        x = k * 30; d.polygon([(x, 0), (x + 19, 0), (x + 19 + FACE * .55, FACE), (x + FACE * .55, FACE)], fill=mix(base, hi, r.uniform(.2, .6))); d.line((x - 4, 0, x - 4 + FACE * .55, FACE), fill=dark, width=5)


def peel(im, d, r, base, hi, dark, chip, worn=1.0):
    """кожура: продольные полосы и пятна спелости"""
    for _ in range(34):
        x = r.uniform(0, T); w = r.uniform(8, 44); d.polygon([(x, 0), (x + w, 0), (x + w + r.uniform(-10, 10), FACE), (x + r.uniform(-10, 10), FACE)], fill=mix(base, r.choice((hi, hi, dark)), r.uniform(.05, .28)))
    for _ in range(int(24 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); L = r.uniform(12, 60); d.line((x, y, x + r.uniform(-4, 4), y + L), fill=mix(base, chip, r.uniform(.4, .9)), width=r.choice((2, 3, 4)))
    for _ in range(int(16 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(3, 12), 6, 1.5), fill=mix(base, chip, r.uniform(.5, .95)))


def rubber(im, d, r, base, hi, dark, chip, worn=1.0):
    for _ in range(26):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(30, 100), 5, r.uniform(.5, 1.1)), fill=mix(base, r.choice((hi, dark)), r.uniform(.06, .22)))
    for _ in range(12):
        x, y = r.uniform(0, T), r.uniform(0, FACE); w, L = r.uniform(6, 16), r.uniform(30, 110); d.polygon([(x, y), (x + w, y + 6), (x + w, y + L), (x, y + L - 6)], fill=mix(base, hi, .8))
    for _ in range(int(18 * worn)):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(4, 18), 6, r.uniform(.5, 1)), fill=mix(base, chip, r.uniform(.4, .9)))


def syrup(im, d, r, base, hi, dark, chip, worn=1.0):
    """сироп: грани разной глубины, блики, пузырьки"""
    for _ in range(64):
        x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(30, 110), r.choice((3, 4, 5))), fill=mix(base, r.choice((hi, dark, dark)), r.uniform(.08, .42)))
    for _ in range(20):
        x, y = r.uniform(0, T), r.uniform(0, FACE); a = r.uniform(0, 3.1); L = r.uniform(26, 100); d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=mix(base, hi, .8), width=r.choice((2, 3, 4)))
    for _ in range(16):
        x, y, s = r.uniform(0, T), r.uniform(0, FACE), r.uniform(4, 11); d.ellipse((x - s, y - s, x + s, y + s), fill=mix(base, dark, .45)); d.ellipse((x - s + 2, y - s + 2, x + s - 4, y + s - 4), fill=mix(base, hi, .45)); d.rectangle((x - s * .4, y - s * .4, x - s * .1, y - s * .1), fill=hi)


def burst(txt, star, fill='#f6ead0', rot=10):
    """эмблема: звезда-взрыв и надпись"""
    def go(d, w, h, r, im):
        P = []
        for i in range(22):
            a = i / 22 * math.tau; k = r.uniform(.40, .50) if i % 2 == 0 else r.uniform(.22, .30); P.append((w / 2 + math.cos(a) * w * k, h / 2 + math.sin(a) * h * k))
        d.polygon(P, fill=hx(star) + (255,)); t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s = int(h * .42); q = ImageDraw.Draw(t)
        while q.textlength(txt, font=font('impact.ttf', s)) > w * .88: s -= 2
        q.text((w / 2, h / 2), txt, font=font('impact.ttf', s), fill=hx(fill) + (255,), anchor='mm', stroke_width=max(3, s // 16), stroke_fill=(40, 14, 14, 255)); im.alpha_composite(t.rotate(rot, resample=Image.NEAREST))
        for _ in range(16): d.polygon(blob(r, r.uniform(0, w), r.uniform(0, h), r.uniform(2, h * .03), 6), fill=(0, 0, 0, 0))
    return go


def shapes(items):
    """фигуры из многоугольников в долях листа: [(цвет, [(x,y)…])]"""
    def go(d, w, h, r, im):
        for c, P in items: d.polygon([(x * w, y * h) for x, y in P], fill=hx(c) + (255,))
    return go


def barcode(txt):
    def go(d, w, h, r, im):
        d.rectangle((0, 0, w, h), fill=(243, 227, 182, 255)); d.rectangle((4, 4, w - 5, h - 5), outline=(60, 34, 20, 255), width=3); d.text((w / 2, h * .27), txt, font=font('impact.ttf', int(h * .42)), fill=(50, 26, 16, 255), anchor='mm'); x = 14
        while x < w - 18: b = r.choice((3, 4, 6, 9)); d.rectangle((x, h * .52, x + b, h * .9), fill=(50, 26, 16, 255)); x += b + r.choice((3, 5, 7))
    return go


def bottle(body, dark, txt):
    def go(d, w, h, r, im):
        d.rectangle((0, 0, w, h), fill=hx(body) + (255,)); d.rectangle((0, h * .22, w, h * .78), fill=(246, 248, 240, 255)); s = int(h * .42)
        while d.textlength(txt, font=font('impact.ttf', s)) > w * .9: s -= 2
        d.text((w / 2, h * .5), txt, font=font('impact.ttf', s), fill=(20, 26, 24, 255), anchor='mm'); d.rectangle((w * .05, 0, w * .13, h), fill=mix(hx(body), (255, 255, 255), .6) + (255,)); d.rectangle((w * .9, 0, w, h), fill=hx(dark) + (255,))
    return go


def atlas(name, mats, decals):
    """mats: имя → (стиль, база, кромка, тень, скол, металл, шероховатость, износ)"""
    im = Image.new('RGBA', (SZ, SZ), (0, 0, 0, 0)); mr = Image.new('RGB', (SZ // 8, SZ // 8), (0, 160, 0)); J = {'size': SZ, 'mat': {}, 'dec': {}}
    for i, (k, (st, base, hi, dark, chip, me, ro, worn)) in enumerate(mats.items()):
        ox, oy = (i % 4) * T, (i // 4) * T; r = random.Random(name + k); t = Image.new('RGBA', (T, T), hx(base) + (255,)); d = ImageDraw.Draw(t)
        st(t, d, r, hx(base), hx(hi), hx(dark), hx(chip), worn); edge_strip(d, r, FACE + 8, hx(hi), hx(base), hx(dark) if st is not sugar else mix(hx(base), hx(dark), .4))
        d.rectangle((0, FACE, T, FACE + 7), fill=hx(base)); im.paste(t, (ox, oy))
        mr.paste((0, int(ro * 255), int(me * 255)), (ox // 8, oy // 8, (ox + T) // 8, (oy + T) // 8)); J['mat'][k] = [ox, oy]
    rows = (len(mats) + 3) // 4; x, y, h = 8, rows * T + 8, 0; dm = ImageDraw.Draw(mr)
    for k, (w, hh, fn) in decals.items():
        if x + w + 8 > SZ: x = 8; y += h + 12; h = 0
        assert y + hh < SZ, 'декали не влезли: ' + name
        t = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); fn(ImageDraw.Draw(t), w, hh, random.Random(k), t); im.paste(t, (x, y)); J['dec'][k] = [x, y, w, hh]; x += w + 12; h = max(h, hh)
    dm.rectangle((0, rows * T // 8, SZ, SZ), fill=(0, 150, 0))
    im.save(os.path.join(OUT, name + '_c.png'), optimize=True); mr.save(os.path.join(OUT, name + '_mr.png')); json.dump(J, open(os.path.join(OUT, name + '.json'), 'w'))
    print(name, len(mats), 'материалов', os.path.getsize(os.path.join(OUT, name + '_c.png')) // 1024, 'КБ')


def gauge0(d, w, h, r, im):
    """шкала без стрелки: стрелка — отдельный узел"""
    gauge(d, w, h, r, im); d.ellipse((w * .22, h * .22, w * .78, h * .78), fill=(232, 226, 208, 255)); d.line((w / 2, h / 2, w * .82, h * .56), fill=(232, 226, 208, 255), width=14)


def worn_text(lines, fill, f='impact.ttf', gap=.92, chips=40):
    def go(d, w, h, r, im):
        n = len(lines); s = int(h / n * gap)
        while max(d.textlength(t, font=font(f, s)) for t in lines) > w * .96: s -= 2
        for i, t in enumerate(lines):
            d.text((w / 2, h * (i + .5) / n), t, font=font(f, s), fill=hx(fill) + (255,), anchor='mm')
        for _ in range(chips):
            p = blob(r, r.uniform(0, w), r.uniform(0, h), r.uniform(2, max(4, h * .035)), 6); d.polygon(p, fill=(0, 0, 0, 0))
    return go


def plate(bg, fg, lines, rim=None):
    def go(d, w, h, r, im):
        d.rectangle((0, 0, w, h), fill=hx(bg) + (255,)); d.rectangle((5, 5, w - 6, h - 6), outline=hx(rim or fg) + (255,), width=4)
        n = len(lines); s = int((h - 24) / n * .95)
        while max(d.textlength(t, font=font('impact.ttf', s)) for t in lines) > w - 34: s -= 2
        for i, t in enumerate(lines): d.text((w / 2, 12 + (h - 24) * (i + .5) / n), t, font=font('impact.ttf', s), fill=hx(fg) + (255,), anchor='mm')
        for _ in range(26): d.polygon(blob(r, r.uniform(0, w), r.uniform(0, h), r.uniform(2, 7), 6), fill=mul(hx(bg), .7) + (255,))
    return go


def can(body, stripe, txt):
    def go(d, w, h, r, im):
        d.rectangle((0, 0, w, h), fill=hx(body) + (255,)); d.rectangle((0, 0, w, h * .13), fill=hx(stripe) + (255,)); d.rectangle((0, h * .87, w, h), fill=hx(stripe) + (255,))
        d.polygon([(w * .58, h * .14), (w * .12, h * .58), (w * .46, h * .56), (w * .3, h * .86), (w * .88, h * .42), (w * .54, h * .44)], fill=hx('#1b1b1e') + (255,))
        t = Image.new('RGBA', (w * 2, 90), (0, 0, 0, 0)); ImageDraw.Draw(t).text((w, 45), txt, font=font('impact.ttf', 62), fill=(255, 250, 235, 255), anchor='mm', stroke_width=5, stroke_fill=hx(stripe) + (255,)); t = t.rotate(16, expand=True, resample=Image.NEAREST); im.alpha_composite(t.crop(((t.width - w) // 2, 0, (t.width + w) // 2, t.height)), (0, int(h * .5 - t.height / 2)))
        d.rectangle((w * .06, 0, w * .15, h), fill=mix(hx(body), (255, 255, 255), .55) + (255,)); d.rectangle((w * .88, 0, w, h), fill=mul(hx(body), .6) + (255,))
    return go


def leaf(c):
    def go(d, w, h, r, im):
        d.polygon([(w * .5, h * .02), (w * .85, h * .3), (w * .8, h * .62), (w * .5, h * .8), (w * .2, h * .62), (w * .15, h * .3)], fill=hx(c) + (255,)); d.line((w * .5, h * .18, w * .5, h), fill=(0, 0, 0, 0), width=int(w * .05))
        for k in (.36, .52, .66): d.line((w * .5, h * (k + .08), w * .74, h * (k - .04)), fill=(0, 0, 0, 0), width=int(w * .035)); d.line((w * .5, h * (k + .08), w * .26, h * (k - .04)), fill=(0, 0, 0, 0), width=int(w * .035))
        d.rectangle((w * .46, h * .8, w * .54, h), fill=hx(c) + (255,))
    return go


def stripes(c, n=3):
    def go(d, w, h, r, im):
        for i in range(n): x = w * i / n; b = w / n * .55; d.polygon([(x + h * .35, 0), (x + h * .35 + b, 0), (x + b, h), (x, h)], fill=hx(c) + (255,))
    return go


def glass(d, w, h, r, im):
    for x, b, a in ((.06, .10, 255), (.22, .04, 255), (.80, .07, 255)): d.polygon([(w * x + h * .4, 0), (w * (x + b) + h * .4, 0), (w * (x + b), h), (w * x, h)], fill=(150, 190, 200, a))


def gauge(d, w, h, r, im):
    d.ellipse((0, 0, w - 1, h - 1), fill=(38, 34, 32, 255)); d.ellipse((8, 8, w - 9, h - 9), fill=(232, 226, 208, 255)); d.pieslice((14, 14, w - 15, h - 15), -60, 45, fill=(200, 24, 24, 255)); d.ellipse((30, 30, w - 31, h - 31), fill=(232, 226, 208, 255))
    for i in range(9): a = math.radians(135 + i * 33); d.line((w / 2 + math.cos(a) * w * .31, h / 2 + math.sin(a) * h * .31, w / 2 + math.cos(a) * w * .41, h / 2 + math.sin(a) * h * .41), fill=(20, 20, 20, 255), width=4)
    d.line((w / 2, h / 2, w * .82, h * .56), fill=(20, 20, 20, 255), width=8); d.ellipse((w * .44, h * .44, w * .56, h * .56), fill=(20, 20, 20, 255))


STEEL = (metal, '#666d74', '#a7aeb4', '#34383c', '#42474c', .55, .42, 1)
DARK = (metal, '#383c43', '#6a7078', '#1c1d21', '#26282d', .5, .48, .8)
HAZ = (hazard, '#ffc21f', '#ffdf7a', '#1f2023', '#4a4034', .1, .55, 1)
atlas('vend', dict(
    red=(metal, '#b02427', '#e8584a', '#6a1a1c', '#54383a', .15, .42, 1.1), dred=(metal, '#7c1c1f', '#b02427', '#47100f', '#3a2325', .15, .5, 1), steel=STEEL, dark=DARK,
    light=(metal, '#c4bca2', '#efe8d2', '#857e6a', '#726c5c', .6, .35, .8), yel=(metal, '#f0b41c', '#ffe07a', '#a8720c', '#6b4a12', .1, .45, .9), haz=HAZ, blk=(metal, '#15151a', '#33343c', '#0a0a0d', '#1d1d22', .1, .6, .4)),
    dict(free=(680, 320, worn_text(['FREE', 'SAMPLE'], '#f4ead2')), push=(420, 260, plate('#c3262a', '#f4ead2', ['PUSH', 'TO SERVE'])), co2=(260, 160, worn_text(['CO2'], '#f4ead2')), can=(190, 300, can('#f5b51e', '#c3262a', 'FIZZ-O!')), shake=(420, 150, plate('#f0b41c', '#1d1d22', ['DO NOT SHAKE'])),
         vm=(300, 110, worn_text(['VM-01'], '#f4ead2')), glass=(620, 330, glass), sat=(520, 120, plate('#efe6cc', '#7c1c1f', ['100% CUSTOMER SATISFACTION'])), gauge=(200, 200, gauge)))
atlas('drone', dict(
    white=(metal, '#e9e6da', '#ffffff', '#b9b8ae', '#8d918e', .05, .38, .75), gray=(metal, '#b9c1c0', '#e4e9e8', '#7e8786', '#6c7473', .25, .42, 1), turq=(metal, '#16c9bd', '#7bf5ea', '#087e82', '#0a5f63', .1, .35, 1), teal=(metal, '#087e82', '#16c9bd', '#04484b', '#063c3e', .2, .45, .8),
    steel=STEEL, dark=DARK, red=(metal, '#c81d33', '#ff5a66', '#780f1d', '#5a1119', .1, .4, .8), haz=HAZ),
    dict(frost=(420, 120, worn_text(['FROST-01'], '#23292d', chips=24)), mintex=(420, 120, worn_text(['MINTEX'], '#23292d', chips=14)), leaf=(220, 260, leaf('#0fa39b')), str=(300, 150, stripes('#0fa39b')), fall=(240, 130, plate('#e9e6da', '#c81d33', ['FALL', 'SAFE'])), shake=(420, 110, worn_text(['DO NOT SHAKE'], '#23292d', chips=14)),
         qc=(420, 150, plate('#16c9bd', '#12292b', ['REJECT / RECYCLE']))))
atlas('golem', dict(
    sugar=(sugar, '#eae4d4', '#fffef8', '#988f7b', '#c4baa4', 0, .82, 1), sug2=(sugar, '#d2c9b4', '#f6f0e0', '#857b67', '#afa48c', 0, .85, 1), cry=(crystal, '#f8f9fb', '#ffffff', '#b9bbd2', '#d8d8e8', .0, .25, 1), steel=(metal, '#6a6763', '#a39e96', '#34312e', '#6e523c', .5, .48, 1.2),
    dark=(metal, '#423e3a', '#716a62', '#201e1c', '#5a4230', .45, .52, .9), car=(caramel, '#a2541a', '#f2a945', '#5c2a08', '#7a3d10', .1, .14, 1), haz=HAZ, rust=(metal, '#77766b', '#a7a598', '#3f3d36', '#6b4630', .5, .6, 1.3)),
    dict(n09=(420, 330, worn_text(['09'], '#3a3836', gap=1.05, chips=90)), press=(420, 120, plate('#3a3836', '#d9d3c2', ['PRESS-09'])), load=(420, 150, plate('#ffc21f', '#1d1d22', ['MAX LOAD 9 T'])), gauge=(200, 200, gauge), ref=(420, 150, worn_text(['REFINED'], '#5a5348', chips=60))))
# ---------- вторая пачка
ALU = (metal, '#9ba2a2', '#d3d9d9', '#555c5e', '#5c5450', .6, .36, 1)
BLK = (metal, '#17161a', '#37353d', '#0b0a0d', '#232026', .1, .6, .4)
_petal = lambda c: shapes([(c, [(.05, .1), (.95, 0), (.9, .3), (.05, .42)]), (c, [(.1, .55), (.7, .5), (.66, .72), (.12, .8)])])
atlas('can', dict(
    red=(metal, '#b82024', '#ea5a48', '#70191d', '#4c2a2a', .15, .42, 1.2), dred=(metal, '#8a1b20', '#c23a34', '#4a1012', '#3a2022', .15, .5, 1.1), alu=ALU, dark=(metal, '#4c5355', '#868e90', '#272b2d', '#5a4636', .5, .46, 1.2),
    haz=(hazard, '#f08a1c', '#ffc068', '#241a18', '#5a3a22', .1, .55, 1), blk=BLK, lite=(metal, '#c9cecd', '#f2f5f4', '#8a9090', '#777069', .65, .3, .8), tooth=(paint, '#ff9a2e', '#ffd27a', '#d9621a', '#c2500f', 0, .4, .6)),
    dict(fizz=(460, 230, burst('FIZZ-O!', '#e2571c', rot=8)), lip=(420, 150, worn_text(['FIZZ-O!'], '#f3dcc0', chips=26)), warn=(240, 150, _petal('#f2821c')), can3=(260, 110, worn_text(['CAN-03'], '#c9cecd', chips=20))))
atlas('jelly', dict(
    honey=(syrup, '#ffb326', '#ffe07a', '#f08a0c', '#c86f10', 0, .34, 1), amber=(syrup, '#f58a08', '#ffc040', '#c85a04', '#a64a17', 0, .34, 1), burnt=(syrup, '#c2560e', '#f5901e', '#7a2c06', '#4b1f0d', 0, .36, 1), dark=(syrup, '#57240f', '#93461c', '#2a0f06', '#1c0a04', 0, .25, 1),
    foam=(paint, '#f6e4bf', '#fffaf0', '#cfa86a', '#e0c08a', 0, .6, .4), cap=(metal, '#a89484', '#e0d2c2', '#5c4a40', '#6b5040', .6, .38, 1), sug=(sugar, '#f0dcb4', '#fff6e0', '#b08a58', '#d0ac78', 0, .8, 1), spike=(crystal, '#5a2310', '#a8541f', '#2b0f07', '#3a160a', 0, .22, 1)), {})
_run = shapes([('#c5ff76', P) for P in ([(.56, 0), (.70, 0), (.74, .12), (.62, .18), (.54, .12)], [(.40, .20), (.66, .18), (.64, .52), (.40, .54)], [(.62, .22), (.84, .34), (1, .26), (1, .36), (.82, .46), (.60, .34)], [(.42, .24), (.24, .40), (.06, .38), (.06, .48), (.28, .52), (.44, .38)], [(.50, .52), (.64, .50), (.86, .70), (.80, 1), (.70, 1), (.72, .74)], [(.40, .52), (.54, .54), (.36, .78), (.08, .86), (.06, .76), (.28, .68)])])
_chev = shapes([('#c5ff76', [(0 + k, 1), (.18 + k, 1), (.46 + k, 0), (.28 + k, 0)]) for k in (0, .27, .54)])
atlas('keto', dict(
    red=(metal, '#b92d32', '#f06a5c', '#6e191d', '#4a2a2c', .15, .4, 1.1), dred=(metal, '#821f24', '#b92d32', '#48100f', '#3a2023', .15, .5, 1), lime=(rubber, '#b4ee5c', '#e4ffb4', '#6fa426', '#5a8a20', 0, .4, .7), grn=(rubber, '#6fd67c', '#c4ffc8', '#2f8a42', '#277a3a', 0, .4, .7),
    steel=(metal, '#707f83', '#b4c2c4', '#3a4548', '#46423f', .6, .38, 1), dark=(metal, '#2b3233', '#5a6668', '#161a1b', '#1e2223', .4, .5, .8), white=(paint, '#f0f2ea', '#ffffff', '#b6bcb0', '#c8ccc0', 0, .5, .6), blk=BLK),
    dict(keto=(460, 190, plate('#141a16', '#c5ff76', ['KETO'])), force=(300, 260, plate('#141a16', '#7ee08a', ['KETO', 'FORCE'])), sugar0=(460, 110, plate('#c5ff76', '#141a16', ['0% САХАРА'])), zero=(220, 240, bottle('#4fcf68', '#1f7a36', 'НОЛЬ')), run=(260, 360, _run), chev=(340, 240, _chev), glass=(420, 330, glass), k13=(240, 110, worn_text(['K-13'], '#f0f2ea', chips=20))))
_ban = shapes([('#f4c928', [(.10, .34), (.18, .28), (.30, .52), (.52, .64), (.76, .56), (.90, .34), (.96, .38), (.88, .66), (.66, .84), (.38, .82), (.18, .62)]), ('#a8780f', [(.18, .62), (.38, .82), (.66, .84), (.88, .66), (.66, .76), (.40, .74)]), ('#704020', [(.10, .34), (.18, .28), (.16, .18), (.08, .22)])])
atlas('banan', dict(
    yel=(peel, '#f2c426', '#ffe88a', '#c48a0e', '#704020', 0, .45, 1), lyel=(peel, '#ffe07a', '#fff6c8', '#d8a83a', '#a8782a', 0, .5, .7), cream=(paint, '#f1dfb0', '#fff6dc', '#c4a468', '#b08a50', 0, .6, .7), brown=(wood, '#704020', '#a8683a', '#3c1e0c', '#4a2812', 0, .6, .8),
    mag=(paint, '#cf1c84', '#ff6ab8', '#7a0a4c', '#8a1058', 0, .4, .6), brass=(metal, '#a8803e', '#e8c078', '#5a4018', '#5c4020', .65, .36, 1), white=(paint, '#efe9dc', '#ffffff', '#b8ae98', '#c8beaa', 0, .6, .5), blk=BLK),
    dict(maestro=(420, 130, plate('#b58a45', '#2a160a', ['MAESTRO'])), bar=(260, 180, barcode('BAN-09')), ban=(380, 300, _ban), grin=(300, 150, shapes([('#2a0a14', [(0, .2), (1, 0), (.86, .7), (.4, 1), (.12, .8)]), ('#f6ecd4', [(.04, .2), (.22, .16), (.2, .5), (.08, .52)]), ('#f6ecd4', [(.26, .15), (.46, .11), (.45, .48), (.28, .52)]), ('#f6ecd4', [(.5, .1), (.72, .06), (.70, .44), (.52, .48)]), ('#f6ecd4', [(.76, .05), (.97, .02), (.90, .38), (.77, .42)])]))))
_anch = shapes([('#39506a', P) for P in ([(.44, .18), (.56, .18), (.56, .86), (.44, .86)], [(.26, .26), (.74, .26), (.74, .35), (.26, .35)], [(.06, .56), (.16, .60), (.28, .80), (.50, .88), (.72, .80), (.84, .60), (.94, .56), (.86, .84), (.5, 1), (.14, .84)], [(0, .64), (.06, .48), (.22, .62)], [(1, .64), (.94, .48), (.78, .62)], [(.5, 0), (.62, .05), (.64, .14), (.5, .2), (.36, .14), (.38, .05)])])
_patch = shapes([('#3a2a28', [(.08, .14), (.30, .02), (.55, .10), (.90, .04), (.98, .40), (.90, .62), (1, .92), (.62, .98), (.40, .90), (.10, 1), (0, .66), (.10, .42)]), ('#241a1a', [(.2, .24), (.5, .2), (.8, .26), (.82, .7), (.5, .8), (.2, .74)])] + [('#e6d3b0', [(x, y), (x + .06, y - .03), (x + .07, y + .02), (x + .01, y + .05)]) for x, y in ((.02, .3), (.0, .75), (.3, .02), (.7, .02), (.92, .3), (.92, .8), (.3, .94), (.66, .94))])
atlas('bambun', dict(
    skin=(paint, '#d59c7c', '#f2c4a4', '#a05c44', '#b86a52', 0, .6, 1), beard=(fur, '#cf541c', '#f58a3c', '#7e2a0a', '#9a3a10', 0, .75, 1), cap=(cloth, '#8e1f2c', '#c84a50', '#50101a', '#5e1520', 0, .8, 1), cream=(cloth, '#e2cfaa', '#fbefd2', '#a88c62', '#8a6c46', 0, .85, 1),
    navy=(cloth, '#2c3f5c', '#4e6688', '#161f30', '#8a7a5a', 0, .85, 1), wood=(wood, '#74492c', '#a87648', '#3c2210', '#4a2c18', 0, .7, 1), boot=(rubber, '#d9a01c', '#ffd668', '#94660c', '#7a5412', 0, .4, 1), trou=(cloth, '#4a3026', '#70503e', '#281814', '#8a6a4a', 0, .85, 1),
    iron=(metal, '#565c64', '#8e969e', '#2c3034', '#5c4630', .55, .45, 1.2), brass=(metal, '#c28a2c', '#f2cc70', '#6e4a10', '#6a4a1c', .7, .32, 1), rope=(rope, '#b08e58', '#dcc08a', '#66492a', '#5c4426', 0, .85, 1), blk=(metal, '#2c2a2e', '#57545a', '#141316', '#1e1c20', .1, .6, .6)),
    dict(anchor=(260, 300, _anch), patch=(320, 300, _patch), gauge=(200, 200, gauge)))
_flake = lambda c: shapes([(c, [(.5 + math.cos(a) * r0 - math.sin(a) * w, .5 + math.sin(a) * r0 + math.cos(a) * w) for r0, w in ((0, .035), (.46, .035), (.46, -.035), (0, -.035))]) for a in [i * math.pi / 3 for i in range(6)]] + [(c, [(.5 + math.cos(a) * .26, .5 + math.sin(a) * .26), (.5 + math.cos(a + q) * .40, .5 + math.sin(a + q) * .40), (.5 + math.cos(a + q * .8) * .44, .5 + math.sin(a + q * .8) * .44), (.5 + math.cos(a) * .34, .5 + math.sin(a) * .34)]) for a in [i * math.pi / 3 for i in range(6)] for q in (.42, -.42)])
_crown = shapes([('#b9bcbc', [(.1, .85), (.04, .25), (.28, .5), (.5, .1), (.72, .5), (.96, .25), (.9, .85)])])
_mark = lambda t, c: worn_text([t], c, gap=1.1, chips=10)
atlas('shots', dict(
    mint=(rubber, '#4fd08a', '#a8ffcc', '#1f7a50', '#2a9a68', 0, .35, .5), ice=(crystal, '#a8e8ff', '#f0fcff', '#3a94d8', '#7cc8f0', 0, .2, 1), blue=(metal, '#1f5fc4', '#6aa8ff', '#0b2f7a', '#0a2a66', .2, .4, .9), sug=(sugar, '#e6cfa8', '#fff0d4', '#a88254', '#c8a878', 0, .8, 1),
    car=(caramel, '#8a4312', '#d98a30', '#3e1a06', '#5c2a0a', .05, .18, 1), amber=(syrup, '#ea8410', '#ffc84e', '#b4560a', '#8a3c0a', 0, .3, 1), yel=(peel, '#f0c024', '#ffe88a', '#b8860e', '#5c3a14', 0, .45, 1.6), foam=(paint, '#f8e8c8', '#fffaf0', '#cfa870', '#e4c898', 0, .6, .4),
    wax=(rubber, '#9c1a22', '#e0525a', '#560a10', '#6e1016', 0, .35, .9), gold=(metal, '#dca22c', '#fff0a0', '#8a5a0c', '#8a5c14', .6, .3, .8), alu=ALU, dark=(metal, '#34302f', '#6c6460', '#191615', '#28221f', .3, .5, .8)),
    dict(leaf=(200, 240, leaf('#1c7a4e')), flake=(240, 240, _flake('#dff6ff')), n09=(260, 200, worn_text(['09'], '#5a3a1c', gap=1.05, chips=40)), can=(250, 300, can('#1c58c0', '#0b2f7a', 'FIZZ-O!')), crown=(220, 200, _crown), usd=(200, 220, _mark('$', '#8a5a0c')), pct=(220, 200, _mark('%', '#8a5a0c')),
         star=(160, 160, shapes([('#fff0a0', [(.5 + math.cos(i * math.pi / 5 - 1.57) * (.48 if i % 2 == 0 else .2), .5 + math.sin(i * math.pi / 5 - 1.57) * (.48 if i % 2 == 0 else .2)) for i in range(10)])]))))

# ---------- враги биржи
BLKM = (metal, '#2a2c36', '#656a7c', '#14151b', '#1c1d24', .45, .42, .8)
GOLD = (metal, '#c8982e', '#ffe08a', '#74500f', '#6a4a14', .7, .3, 1)
_swb = shapes([('#14161c', [(0, 0), (1, 0), (1, 1), (0, 1)])] + [(c, [(x, y), (x + .07, y), (x + .07, y + .13), (x, y + .13)]) for k, (x, y) in enumerate([(.06 + i * .115, .08 + j * .24) for j in range(4) for i in range(8)]) for c in [('#ffb52a', '#2bff84', '#e8343a', '#3a3f4c', '#f2e8c6')[(k * 7 + k // 8) % 5]]])
_lvl = shapes([('#1a1e24', [(0, 0), (1, 0), (1, 1), (0, 1)])] + [(('#e8343a', '#f07a1a', '#f4c928', '#f4c928', '#2bff84', '#2bff84')[k], [(.18, .04 + k * .155), (.62, .04 + k * .155), (.62, .16 + k * .155), (.18, .16 + k * .155)]) for k in range(6)] + [('#f2e8c6', [(.68, .05 + k * .077), (.92, .05 + k * .077), (.92, .075 + k * .077), (.68, .075 + k * .077)]) for k in range(12)])
atlas('broker', dict(blk=BLKM, gold=GOLD, dark=(metal, '#1c1d24', '#4a4d5a', '#0c0d11', '#15161b', .4, .5, .6), cream=(paint, '#e8dcb8', '#fff6dc', '#a89468', '#b8a478', 0, .6, .5), liq=(syrup, '#1fc850', '#8affa0', '#0a7a34', '#0e7f5a', 0, .25, 1), glass=(syrup, '#4fe888', '#d8ffe8', '#1c9a58', '#2ab070', 0, .12, .4), rub=(rubber, '#17181d', '#3c404c', '#0a0a0d', '#101116', 0, .6, .5), red=(metal, '#b8242a', '#ff6a5a', '#6a1014', '#4a1a1c', .15, .4, .8)),
      dict(swb=(420, 260, _swb), lvl=(120, 420, _lvl), pct=(160, 150, worn_text(['%'], '#c8982e', chips=8))))
atlas('ticker', dict(blk=BLKM, gold=GOLD, dark=(metal, '#1c1d24', '#4a4d5a', '#0c0d11', '#15161b', .4, .5, .6), red=(paint, '#c8202a', '#ff6a5a', '#7a0c14', '#f0a08a', 0, .5, 1), steel=STEEL, cream=(paint, '#efdcb8', '#fffaf0', '#b09868', '#c0a878', 0, .6, .6), glass=(syrup, '#b8a8d8', '#f0e8ff', '#7a6aa8', '#8a7ab8', 0, .1, .3), blade=(metal, '#a8aeb4', '#eef2f4', '#5c6268', '#7a6a5c', .7, .25, 1)),
      dict([('n%d' % k, (120, 160, worn_text([str(k)], '#efdcb8', chips=10))) for k in (1, 7, 0, 9)] + [('paper', (300, 200, plate('#efdcb8', '#3a2a20', ['−38%', 'ПРОДАВАЙ'])))]))
_rcp = lambda d, w, h, r, im: (d.rectangle((0, 0, w, h), fill=(240, 225, 196, 255)), [d.rectangle((w * .12, h * (.06 + k * .075), w * r.uniform(.5, .88), h * (.06 + k * .075) + 9), fill=(70, 60, 54, 255)) for k in range(11)], d.text((w / 2, h * .93), 'ДОЛГ', font=font('impact.ttf', int(w * .3)), fill=(200, 30, 36, 255), anchor='mm'))
atlas('collector', dict(body=(metal, '#4c4e62', '#8e92ac', '#26273a', '#33304a', .5, .42, 1.2), blk=BLKM, gold=GOLD, red=(rubber, '#c42a30', '#ff7a68', '#6e1014', '#7a1418', 0, .45, 1), steel=(metal, '#8a8f98', '#d0d6dc', '#484c54', '#6a5a4c', .6, .36, 1.2), cream=(paint, '#eddcbc', '#fff8e8', '#a89070', '#b8a080', 0, .7, .6), haz=(hazard, '#d8a42c', '#ffe08a', '#22201c', '#6a4e1c', .3, .5, 1), dark=(metal, '#1c1d24', '#4a4d5a', '#0c0d11', '#15161b', .4, .5, .6)),
      dict(debt=(420, 190, worn_text(['ДОЛГ'], '#7a1016', gap=1.05, chips=40)), rcp=(200, 420, _rcp), rcp2=(200, 300, _rcp), cnt=(260, 160, plate('#1a0606', '#ff3a3a', ['00'])), keys=(320, 200, shapes([('#2a2420', [(0, 0), (1, 0), (1, 1), (0, 1)])] + [(('#f0e1c4', '#f0e1c4', '#c8982e', '#d62b2b')[(i + j) % 4], [(.05 + i * .19, .08 + j * .32), (.2 + i * .19, .08 + j * .32), (.2 + i * .19, .32 + j * .32), (.05 + i * .19, .32 + j * .32)]) for i in range(5) for j in range(3)]))))

# ---------- оружие: чистое кустарное
_sc3 = lambda d, w, h, r, im: (d.text((w / 2, h * .46), '3', font=font('impact.ttf', int(h * .8)), fill=(90, 255, 224, 255), anchor='mm'), d.arc((6, 6, w - 7, h - 7), 120, 420, fill=(90, 255, 224, 255), width=7))
atlas('guns', dict(red=(metal, '#c4141f', '#ff6a5c', '#7a0a12', '#a8a8a8', .25, .3, .35), white=(rubber, '#f0ece2', '#ffffff', '#bdb6a8', '#cfc8ba', 0, .35, .25), alu=(metal, '#b4b9be', '#eef2f5', '#6a7076', '#8a9096', .75, .28, .45), dark=(metal, '#24262b', '#5a5f68', '#101216', '#191b1f', .4, .5, .3),
    cola=(syrup, '#4a1408', '#a84a1a', '#1e0602', '#2c0a04', 0, .15, 1), glass=(syrup, '#c8dcd4', '#ffffff', '#88a89c', '#a8c4b8', 0, .08, .3), wood=(wood, '#a8703c', '#dca868', '#6a3c18', '#7a4a20', 0, .6, .4), rub=(rubber, '#1d1c20', '#48464e', '#0c0b0e', '#141317', 0, .65, .3), mint=(rubber, '#4fd0b8', '#b0fff0', '#1f8a78', '#2aa08c', 0, .35, .25), mintw=(paint, '#eefaf4', '#ffffff', '#b8d8cc', '#c8e4d8', 0, .5, .2), foam=(paint, '#ffe8c8', '#fffaf0', '#d8a870', '#e0b888', 0, .5, .2), brass=GOLD),
      dict(tag2=(420, 120, worn_text(['ШЕЙКЕР'], '#f4ece0', chips=10)), tag3=(520, 120, worn_text(['МЯТНАЯ БАТАРЕЯ'], '#f4ece0', chips=10)), tag4=(440, 100, worn_text(['НЕ ВСТРЯХИВАТЬ'], '#f4ece0', chips=10)), n02=(220, 110, worn_text(['№2'], '#f4ece0', chips=6)), n03=(220, 110, worn_text(['№3'], '#f4ece0', chips=6)), n04=(220, 110, worn_text(['№4'], '#f4ece0', chips=6)), gauge0=(260, 260, gauge0), sc3=(200, 200, _sc3)))

# ---------- герой и королева
atlas('hero', dict(arm=(metal, '#e6e6e6', '#ffffff', '#8e8e8e', '#5a5a5a', .2, .34, 1.0), armd=(metal, '#8e8e8e', '#c4c4c4', '#5c5c5c', '#4a4a4a', .3, .4, .6), blk=(metal, '#24262b', '#565b64', '#101216', '#1a1c20', .5, .46, .5), chr=(metal, '#b8bec6', '#f4f7fa', '#6a727c', '#8a9098', .85, .24, .4),
    crm=(paint, '#f6eee0', '#ffffff', '#cfc4b0', '#dcd2c0', 0, .4, .35), gold=GOLD, gls=(syrup, '#4a1608', '#a84c18', '#220802', '#2c0a04', .1, .1, 1), gls2=(syrup, '#6a240a', '#c8641c', '#340e04', '#3c1206', .1, .08, 1), gle=(syrup, '#8a3a12', '#e08a3a', '#4a1a08', '#5c200a', .1, .1, .5),
    alu=(metal, '#c4c8cc', '#f4f6f8', '#82888e', '#9a9ea4', .8, .25, .5), blu=(metal, '#1646c8', '#5a8cff', '#0a1f6a', '#0e2a80', .35, .32, .5), blud=(metal, '#0e2f94', '#3a68e0', '#071848', '#0a1f5c', .4, .36, .5), ice=(metal, '#6cb4f4', '#d0ecff', '#2f74c0', '#4a8cd0', .3, .3, .35), red=(metal, '#c4141f', '#ff6a5c', '#7a0a12', '#8a3036', .25, .32, .4)), {})
atlas('queen', dict(honey=(syrup, '#ff9d1c', '#ffd468', '#e07808', '#c86f10', 0, .40, 1), amber=(syrup, '#ee7a0a', '#ffb03c', '#b85004', '#a64a17', 0, .40, 1), deep=(syrup, '#a03e0a', '#e07a1c', '#7a2c06', '#4b1f0d', 0, .40, 1), burnt=(syrup, '#84300a', '#c8601a', '#521a04', '#3a1206', 0, .42, 1),
    dark=(syrup, '#4a1c0c', '#86401a', '#260d05', '#1c0a04', 0, .25, 1), sug=(sugar, '#f4e6cc', '#fffaf0', '#b89a70', '#d8bc90', 0, .8, 1), spike=(crystal, '#4a1c0e', '#a0501f', '#240a05', '#3a160a', 0, .2, 1), gold=(metal, '#f2b430', '#fff0a0', '#b0740e', '#a86c10', .35, .34, .6)), {})
# ---------- Грязнулька: кожа без шума, леопард
def leo(im, d, r, base, hi, dark, chip, worn=1.0):
    d.rectangle((0, 0, T, FACE), fill=base)
    for _ in range(10): x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(40, 80), 7), fill=mix(base, hi, .25))
    for j in range(8):
        for i in range(8):
            x, y = (i + .5 * (j % 2)) * 66 + r.uniform(-9, 9), j * 60 + r.uniform(-9, 9); k = r.random(); s = r.uniform(23, 31)
            if k < .30: a0 = r.uniform(0, 6.28); [d.polygon(blob(r, x + math.cos(a0 + q * 1.25) * s * .85, y + math.sin(a0 + q * 1.25) * s * .85, s * .62, 7), fill=dark) for q in range(4)]
            elif k < .85: d.polygon(blob(r, x, y, s * 1.12, 8), fill=dark)
            else: d.polygon(blob(r, x, y, s * .55, 7), fill=dark)


def clean(im, d, r, base, hi, dark, chip, worn=1.0):
    d.rectangle((0, 0, T, FACE), fill=base)
    for _ in range(9): x, y = r.uniform(0, T), r.uniform(0, FACE); d.polygon(blob(r, x, y, r.uniform(40, 90), 7), fill=mix(base, hi if r.random() < .5 else dark, .10 * worn))


def _sw(im, d, r, base, hi, dark, chip, worn=1.0):
    """мелкие заливки лица: клетки 128 px, порядок — SW в mob_beach.py"""
    for i, c in enumerate(('#e8287c', '#d42858', '#8c1438', '#181018', '#fff6ee', '#4c2c1c', '#e8855c', '#3c1830', '#744060', '#6c9c90', '#ff946c')): d.rectangle((i % 4 * 110, i // 4 * 110, i % 4 * 110 + 109, i // 4 * 110 + 109), fill=c)


_c = lambda b, h, k, ro=.6, m=0, w=1: (clean, b, h, k, k, m, ro, w)
atlas('beach', dict(skn=_c('#f8a870', '#ffbe8c', '#f09860', .6, 0, .4), sknd=_c('#c8744c', '#dc8c60', '#b0643c', .6), blsh=_c('#d87858', '#e88c6c', '#c86848', .6), hr=_c('#f8d484', '#fff0bc', '#ecc068', .55, 0, .5), hrd=_c('#dcb05c', '#f4d488', '#cc9c48', .55, 0, .5), hrk=_c('#64441c', '#80582c', '#4c3014', .7),
    pink=_c('#ec2c84', '#ff6cac', '#d82074', .45), pnkd=_c('#b41c64', '#d83c88', '#981050', .55), den=(cloth, '#48608c', '#6c8cb4', '#34486c', '#3c5478', 0, .85, .3), dend=(cloth, '#34486c', '#4c6890', '#24344c', '#2c4060', 0, .85, .25), denl=_c('#c4ccd8', '#e4e8ec', '#a4acbc', .85),
    leo=(leo, '#e09430', '#f4b050', '#40241c', '#4c2c1c', 0, .75, .5), gold=_c('#fcbc30', '#ffe890', '#e09c18', .28, .12), foam=_c('#fff4ec', '#ffffff', '#f4e0dc', .7), plas=_c('#ec70ac', '#fcb4d8', '#d8589c', .22), misc=(_sw, '#ffffff', '#ffffff', '#ffffff', '#ffffff', 0, .75, 0)), {})
# ---------- набор деталей уровня 4 (остров)
def _sw4(im, d, r, base, hi, dark, chip, worn=1.0):
    for i, c in enumerate(('#ff5c9c', '#ff8a2c', '#38c8d8', '#1c2028', '#e83490', '#ffd234', '#1c9c98', '#7c4c28', '#6c9c3c', '#e03434', '#b8e4f4', '#ecd094', '#20344c', '#a87428', '#f0e4d0', '#b8c4d0')): d.rectangle((i % 4 * 110, i // 4 * 110, i % 4 * 110 + 109, i // 4 * 110 + 109), fill=c)


atlas('l4kit', dict(grn=(paint, '#3c9c3c', '#8cd84c', '#14603c', '#2c7c38', 0, .7, .3), grn2=(paint, '#1c6c44', '#48a854', '#0c3c38', '#145038', 0, .75, .3), lime=(paint, '#8ccc3c', '#d0f068', '#4c9434', '#68ac34', 0, .7, .3), brk=(wood, '#b4804c', '#e4b878', '#6c4428', '#84582c', 0, .8, .4), brk2=(wood, '#845430', '#b88454', '#4c2c20', '#5c3820', 0, .85, .4),
    dwd=(wood, '#6c4428', '#a47444', '#38201c', '#482c1c', 0, .75, .4), plk=(wood, '#c8904c', '#f0c484', '#804c28', '#a0682c', 0, .7, .35), bam=(wood, '#e0bc58', '#fff0a0', '#987830', '#b89440', 0, .6, .3), thc=(fur, '#d8a848', '#ffe090', '#8c6424', '#a87c30', 0, .9, .5), sto=(paint, '#b4a894', '#e8dcc4', '#706860', '#94887c', 0, .8, .5), stn=(paint, '#787478', '#a8a4a4', '#44444c', '#585860', 0, .8, .5),
    wht=(paint, '#f4ece0', '#ffffff', '#b8b0b4', '#d8ccc4', 0, .5, .2), blu=(paint, '#2858c4', '#6c9cf0', '#142c7c', '#1c4094', 0, .45, .3), gold=(metal, '#f4b428', '#fff0a0', '#a46c10', '#c88c18', .35, .28, .3), marb=(paint, '#ece8ec', '#ffffff', '#a8a8c4', '#c8c4d4', 0, .35, .2), misc=(_sw4, '#ffffff', '#ffffff', '#ffffff', '#ffffff', 0, .6, 0)), {})
# ---------- набор деталей уровня 5 (биржа)
def _sw5(im, d, r, base, hi, dark, chip, worn=1.0):
    for i, c in enumerate(('#f0e4c4', '#fff8e8', '#c01c30', '#c82038', '#3c8c5c', '#1c5c4c', '#ecd49c', '#c85040', '#4c8c3c', '#38b0c8', '#1c1828', '#f4ecd8', '#ff7c5c', '#d04c9c', '#8ce8c0', '#f8f0e4')): d.rectangle((i % 4 * 110, i // 4 * 110, i % 4 * 110 + 109, i // 4 * 110 + 109), fill=c)


def chart(up):
    def go(d, w, h, r, im):
        d.rectangle((0, 0, w, h), fill=(6, 12, 16, 255)); [d.line((x, 0, x, h), fill=(24, 52, 52, 255), width=2) for x in range(0, w, 24)]; [d.line((0, y, w, y), fill=(24, 52, 52, 255), width=2) for y in range(0, h, 24)]; y = h * (.78 if up else .2); d.rectangle((0, 0, w, 5), fill=(60, 64, 76, 255))
        for x in range(8, w - 12, 14): y2 = min(h - 18, max(16, y + (r.uniform(-16, 8) if up else r.uniform(-8, 16)))); c = (43, 255, 132, 255) if y2 < y else (255, 48, 64, 255); d.rectangle((x, min(y, y2), x + 9, max(y, y2) + 4), fill=c); d.line((x + 4, min(y, y2) - 8, x + 4, max(y, y2) + 10), fill=c, width=2); y = y2
        d.text((8, 12), '+412%' if up else '-99%', font=font('impact.ttf', 26), fill=(43, 255, 132, 255) if up else (255, 48, 64, 255))
    return go


atlas('l5kit', dict(blk=(paint, '#2c2a3c', '#6c6884', '#100e1c', '#1c1a2c', 0, .28, .3), gold=(metal, '#ffc43c', '#fff8c0', '#b87c1c', '#dca02c', .4, .26, .2), brs=(metal, '#cc9034', '#fcdc90', '#7c4c18', '#a06c24', .4, .34, .3), mal=(crystal, '#148458', '#58d898', '#08442c', '#0c6444', 0, .3, .5), wal=(wood, '#8c5430', '#c88c58', '#4c2818', '#643c20', 0, .45, .35), mah=(wood, '#682c24', '#a8583c', '#341014', '#4c1c18', 0, .45, .35),
    stl=(metal, '#7c8894', '#d0d8dc', '#3c4454', '#5c6874', .5, .36, .35), drk=(metal, '#2c3440', '#68788c', '#10141c', '#1c222c', .4, .42, .35), fab=(cloth, '#b01c34', '#e8505c', '#640c20', '#881428', 0, .85, .3), grn=(cloth, '#148c50', '#48d084', '#08482c', '#0c683c', 0, .85, .3), sto=(paint, '#38607c', '#78a8b8', '#183048', '#284c64', 0, .8, .5), misc=(_sw5, '#ffffff', '#ffffff', '#ffffff', '#ffffff', 0, .6, 0)), dict(ch0=(200, 136, chart(1)), ch1=(200, 136, chart(0))))
# ---------- набор деталей уровня 2
atlas('l2kit', dict(cop=(metal, '#b4562c', '#ec9c5c', '#5c2020', '#8c4028', .45, .42, .5), cop2=(metal, '#d86c24', '#ffb868', '#74202c', '#a84820', .55, .38, .4), drk=(metal, '#2c3444', '#6c7c90', '#121824', '#1c2230', .45, .48, .4), stl=(metal, '#78828c', '#c4ccd0', '#3c4454', '#545c68', .5, .42, .5), brs=(metal, '#e8a41c', '#fff090', '#8c480c', '#b87010', .6, .32, .4), red=(metal, '#d81c34', '#ff7c64', '#700a2c', '#98102c', .2, .4, .5),
    tan=(paint, '#f0d090', '#fff4cc', '#b07840', '#d0a060', 0, .6, .5), hzp=(hazard, '#ecb024', '#ffe488', '#1c1a20', '#8c5010', .2, .5, .5), wd=(wood, '#9c6030', '#d49c5c', '#4c2c20', '#643c1c', 0, .7, .6), wd2=(wood, '#744820', '#ac783c', '#38201c', '#4c2c18', 0, .7, .6), crt=(syrup, '#f08a0c', '#ffd04c', '#b04404', '#d06804', 0, .4, 1), crl=(syrup, '#ffae1c', '#fff08c', '#d87008', '#f09010', 0, .35, 1),
    crd=(syrup, '#a44c08', '#f09c20', '#5c1c14', '#7c300c', 0, .45, 1), sug=(sugar, '#fff0d4', '#ffffff', '#e0a8a0', '#f0c8a8', 0, .8, 1), brk=(wood, '#6c3828', '#a8684c', '#341818', '#482018', 0, .8, .8)), {})
# ---------- набор деталей уровня 3 (яхта)
atlas('l3kit', dict(wht=(paint, '#d8d0cc', '#fff6e8', '#8884a8', '#a8a0b0', 0, .5, .3), nav=(paint, '#1c3468', '#4c78b8', '#0a1430', '#142850', 0, .5, .4), red=(paint, '#c01828', '#ff6c58', '#680a24', '#901020', 0, .5, .4), org=(paint, '#e86420', '#ffa860', '#94300c', '#b84814', 0, .6, .4), grn=(paint, '#2c8438', '#78c84c', '#0c4030', '#1c5c30', 0, .7, .5), grn2=(paint, '#1c6048', '#4ca880', '#0a3028', '#144838', 0, .6, .4),
    brs=(metal, '#d89c28', '#fff0a0', '#7c480c', '#a87418', .6, .3, .3), chr=(metal, '#a8b4c0', '#f4fafc', '#54607c', '#78869c', .5, .3, .2), stl=(metal, '#78828c', '#c4ccd0', '#3c4454', '#545c68', .5, .42, .4), drk=(metal, '#2c3444', '#6c7c90', '#121824', '#1c2230', .4, .5, .4), cop=(metal, '#bc5c2c', '#f4a45c', '#602020', '#944028', .45, .4, .4), 
    wd=(wood, '#b08450', '#e8c48c', '#5c3c2c', '#80582c', 0, .7, .4), mah=(wood, '#7c3424', '#c87048', '#341014', '#542018', 0, .5, .3), lth=(paint, '#a8583c', '#e8a070', '#5c2420', '#7c3c2c', 0, .6, .5), tan=(paint, '#f0dcb0', '#fff8e0', '#b08c5c', '#d0b080', 0, .6, .2), rope=(wood, '#c8a468', '#f0d8a0', '#7c5c34', '#a08050', 0, .9, .4)), {})


# ---------- Пепсштейн (лист pipeline/pep/ref/sheet-03.png): рецепты тех же мобов — краска автомата, кожа Бамбуна, сталь, золото биржи
PEP_SW = ('#17161a', '#0f2470', '#15338f', '#8f8a98', '#cfcad2', '#efe2c2', '#b09a74', '#7c1c1f', '#9c5c48', '#f0b428', '#c02430', '#3c070c', '#34343c', '#f6f0e4', '#5c2c14', '#c86a34')


def _swp(im, d, r, base, hi, dark, chip, worn=1.0):
    for i, c in enumerate(PEP_SW): d.rectangle((i % 4 * 110, i // 4 * 110, i % 4 * 110 + 109, i // 4 * 110 + 109), fill=c)


def _pinstripe(im, d, r, base, hi, dark, chip, worn=1.0):
    cloth(im, d, r, base, hi, dark, chip, worn)
    for x in range(18, T, 58): d.line((x, 0, x, FACE), fill=mix(base, hi, .55), width=4)


def _pbar(d, w, h, r, im):
    d.rectangle((0, 0, w, h), fill=hx('#b02427') + (255,)); d.rectangle((0, 0, 9, h), fill=hx('#e8b040') + (255,)); d.rectangle((w - 10, 0, w, h), fill=hx('#e8b040') + (255,)); d.rectangle((18, 12, w - 19, h), outline=hx('#6a1a1c') + (255,), width=5)
    for i, k in enumerate((.20, .34, .52, .78)): x = w * (.20 + i * .165); d.rectangle((x, h * (.66 - k * .62), x + w * .115, h * .66), fill=hx('#ffc04a') + (255,))
    d.rectangle((w * .16, h * .70, w * .86, h * .73), fill=hx('#ffc04a') + (255,)); d.text((w / 2, h * .86), 'МОЁ', font=font('impact.ttf', int(h * .18)), fill=hx('#ffc04a') + (255,), anchor='mm')
    for _ in range(26): d.polygon(blob(r, r.uniform(0, w), r.uniform(0, h), r.uniform(2, 8), 6), fill=hx('#7c1c1f') + (255,))


def _pscr(txt, up):
    def go(d, w, h, r, im):
        c = (255, 176, 32, 255) if up else (255, 48, 32, 255); d.rectangle((0, 0, w, h), fill=(28, 7, 9, 255))
        for x in range(0, w, 24): d.rectangle((x, 0, x + 1, h), fill=(58, 14, 14, 255))
        if txt: t = h * .17; d.text((w * .60, h * .5), txt, font=font('impact.ttf', int(h * .52)), fill=c, anchor='mm'); d.polygon([(w * .16 - t, h * .5 + (t if up else -t)), (w * .16 + t, h * .5 + (t if up else -t)), (w * .16, h * .5 + (-t if up else t))], fill=c)
        else:
            y = h * (.75 if up else .25)
            for x in range(10, w - 16, 18): y2 = min(h - 20, max(20, y + (r.uniform(-18, 8) if up else r.uniform(-8, 18)))); d.rectangle((x, min(y, y2), x + 11, max(y, y2) + 6), fill=c); d.rectangle((x + 4, min(y, y2) - 10, x + 6, max(y, y2) + 14), fill=c); y = y2
    return go


_pap = lambda d, w, h, r, im: (d.rectangle((0, 0, w, h), fill=(240, 228, 200, 255)), d.rectangle((6, 6, w - 7, h - 7), outline=(168, 126, 60, 255), width=5), d.text((w / 2, h * .22), 'АКЦИЯ', font=font('impact.ttf', int(h * .24)), fill=(40, 30, 40, 255), anchor='mm'), [d.rectangle((w * .14, h * (.42 + k * .11), w * r.uniform(.5, .86), h * (.42 + k * .11) + 7), fill=(90, 74, 64, 255)) for k in range(5)])
_pcr = shapes([('#1d1d22', [(0, 0), (1, 0), (1, 1), (0, 1)])] + [('#f0b41c', [(.06 + k, .92), (.22 + k, .92), (.46 + k, .08), (.30 + k, .08)]) for k in (0, .26, .5)])
atlas('pep', dict(
    blue=(metal, '#1c48b8', '#6c9cff', '#0c2468', '#16306e', .2, .42, 1.0), ivo=(metal, '#e6d9ba', '#fff8e4', '#a8946c', '#8c7858', .1, .42, .9), red=(metal, '#b82228', '#f0604c', '#6a1a1c', '#54383a', .15, .42, 1.0), stl=STEEL,
    drk=DARK, gold=(metal, '#c8982e', '#ffe08a', '#74500f', '#6a4a14', .6, .32, .8), haz=HAZ, skin=(paint, '#d8a684', '#f6ccaa', '#9c644c', '#b4765c', 0, .6, 1),
    clo=(_pinstripe, '#2448ac', '#5c84e8', '#122a6c', '#1c3888', 0, .85, 1), lea=(rubber, '#ae1a26', '#f05a56', '#5c0c14', '#6c1016', 0, .38, .6), hair=(fur, '#b9b4c0', '#eeeaf2', '#716c7c', '#8a8494', 0, .8, 1), misc=(_swp, '#ffffff', '#ffffff', '#ffffff', '#ffffff', 0, .55, 0)),
    dict(banner=(240, 320, _pbar), paper=(170, 200, _pap), gauge=(200, 200, gauge), crate=(150, 150, _pcr), tup=(360, 140, _pscr('+4.27%', 1)), tdn=(360, 140, _pscr('-6.83%', 0)), cup=(360, 140, _pscr('', 1)), cdn=(360, 140, _pscr('', 0)), n1=(240, 100, worn_text(['№ 1'], '#f4ead2', chips=14)), deal=(420, 100, worn_text(['НЕ ПРОДАЁТСЯ'], '#f4ead2', chips=18)), pct=(330, 100, plate('#1d1d22', '#f0b41c', ['100% АКЦИЙ']))))
