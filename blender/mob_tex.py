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
